import logging
import time
from datetime import UTC, date, datetime
from http import HTTPStatus
from threading import BoundedSemaphore
from typing import Annotated

from fastapi import APIRouter, Path, Request, UploadFile
from sqlalchemy import Engine

from app.csv_file import refuse
from app.errors import ApiError
from app.importing import import_busy, import_csv
from app.reports import ImportList, ImportReport, read_imports, read_report

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/imports")

# Waiting imports hold a thread and a connection each. Without this limit they
# could use up all of them, and then even the health check couldn't answer.
IMPORT_SLOTS = BoundedSemaphore(3)
LARGEST_ID = 2**63 - 1
LONGEST_FILE_NAME = 200


@router.post("", status_code=HTTPStatus.CREATED)
def create_import(request: Request, file: UploadFile | None = None) -> ImportReport:
    if file is None or not file.filename:
        raise refuse(
            "file_missing", "No file was sent. Choose a CSV file and upload it."
        )
    if not IMPORT_SLOTS.acquire(blocking=False):
        raise import_busy()
    try:
        return run_import(request, tidy_file_name(file.filename), file.file.read())
    finally:
        IMPORT_SLOTS.release()


def run_import(request: Request, file_name: str, content: bytes) -> ImportReport:
    engine: Engine = request.app.state.engine
    request_id: str = request.state.request_id
    logger.info(
        "Import started: %s, %d bytes request_id=%s",
        file_name,
        len(content),
        request_id,
    )
    start = time.perf_counter()
    import_id = import_csv(engine, file_name, content, today())
    report = find_report(engine, import_id)
    rows = report.rows
    logger.info(
        "Import finished: arrived=%d added=%d merged=%d waiting=%d rejected=%d "
        "known=%d in %.1f s import_id=%d request_id=%s",
        rows.arrived,
        report.houses.added,
        rows.merged,
        rows.waiting,
        rows.rejected,
        rows.known,
        time.perf_counter() - start,
        import_id,
        request_id,
    )
    return report


@router.get("")
def list_imports(request: Request) -> ImportList:
    engine: Engine = request.app.state.engine
    with engine.connect() as connection:
        return read_imports(connection)


@router.get("/{import_id}")
def show_import(
    request: Request, import_id: Annotated[int, Path(le=LARGEST_ID)]
) -> ImportReport:
    return find_report(request.app.state.engine, import_id)


def find_report(engine: Engine, import_id: int) -> ImportReport:
    with engine.connect() as connection:
        report = read_report(connection, import_id)
    if report is None:
        raise ApiError(
            HTTPStatus.NOT_FOUND,
            "import_not_found",
            "This import doesn't exist. It may have been cleared. Go back to the "
            "latest report.",
        )
    return report


def today() -> date:
    return datetime.now(UTC).date()


def tidy_file_name(name: str) -> str:
    """Safe to log, store and show. The end is kept, because it has the .csv."""
    printable = "".join(letter for letter in name if letter.isprintable())
    return printable[-LONGEST_FILE_NAME:]
