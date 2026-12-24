import logging
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager

import httpx
import pytest
import uvicorn
from fastapi.testclient import TestClient
from helpers import DATA, GOOD_ROW, IMPORT_DATE, read_file, to_csv
from pydantic import SecretStr
from sqlalchemy import Connection, Engine, func, insert, select, update

from app import importing, imports_api
from app.database import create_database_engine
from app.main import create_app
from app.tables import Import, RawRow, Review

# A constant, because a stack trace shows the code that failed.
UPLOADED_TEXT = "text from the uploaded file"
MESSY = (DATA / "messy-properties.csv").read_bytes()
# Nothing listens on port 1, so connecting is refused.
UNREACHABLE = SecretStr("postgresql+psycopg://someone:hunter2@127.0.0.1:1/homes")


@pytest.fixture
def client(database: Engine, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    # The number of future dates changes from day to day.
    monkeypatch.setattr(imports_api, "today", lambda: IMPORT_DATE)
    return TestClient(create_app(database))


def upload(
    client: TestClient, content: bytes = MESSY, name: str = "messy-properties.csv"
) -> httpx.Response:
    response: httpx.Response = client.post(
        "/api/imports", files={"file": (name, content, "text/csv")}
    )
    return response


def assert_error(response: httpx.Response, status: int, code: str) -> str:
    body = response.json()
    assert set(body) == {"code", "message", "request_id"}
    assert (response.status_code, body["code"]) == (status, code)
    message: str = body["message"]
    return message


def count_imports(database: Engine) -> int:
    with database.connect() as connection:
        return connection.scalar(select(func.count()).select_from(Import)) or 0


# The report


def test_the_messy_file(client: TestClient) -> None:
    response = upload(client)
    assert response.status_code == 201
    report = response.json()
    assert report["file_name"] == "messy-properties.csv"
    assert report["rows"] == {
        "arrived": 187,
        "new": 187,
        "known": 0,
        "merged": 67,
        "waiting": 0,
        "rejected": 0,
        "blank": 0,
    }
    assert report["houses"] == {
        "added": 120,
        "complete": 68,
        "has_gaps": 37,
        "waiting_for_review": 15,
    }
    assert report["need_you"] == {"total": 15, "from_this_file": 15}
    assert report["fixed_total"] == 440
    assert report["clean_on_arrival"] == {"clean": 106, "rows": 187, "percent": 57}
    percents = {item["source"]: item["percent"] for item in report["clean_by_source"]}
    assert percents == {
        "Partner Feed": 68,
        "Agent Spreadsheet": 62,
        "County Records": 55,
        "Manual Entry": 55,
        "Legacy": 46,
    }
    assert report["problems"] == [
        {"field": "list_price", "before": 10, "after": 5, "conflicts": 3},
        {"field": "sqft", "before": 16, "after": 7, "conflicts": 0},
        {"field": "beds", "before": 20, "after": 12, "conflicts": 0},
        {"field": "baths", "before": 21, "after": 12, "conflicts": 0},
        {"field": "zip", "before": 27, "after": 20, "conflicts": 0},
    ]
    assert report["future_dates"] == 4
    assert (report["rejected_rows"], report["skipped_columns"]) == ([], [])


def test_the_same_file_again(client: TestClient) -> None:
    upload(client)
    response = upload(client)
    assert response.status_code == 201
    report = response.json()
    assert (report["rows"]["arrived"], report["rows"]["known"]) == (187, 187)
    assert (report["rows"]["new"], report["houses"]["added"]) == (0, 0)
    assert report["fixed_total"] == 0
    # Not 0%, because no new row arrived to judge.
    assert report["clean_on_arrival"] == {"clean": 0, "rows": 0, "percent": None}
    assert report["need_you"] == {"total": 15, "from_this_file": 0}


def test_a_report_reads_the_same_after_a_refresh(client: TestClient) -> None:
    report = upload(client).json()
    response = client.get(f"/api/imports/{report['id']}")
    assert response.status_code == 200
    assert response.json() == report


def test_need_you_is_counted_live(client: TestClient, database: Engine) -> None:
    report = upload(client).json()
    with database.begin() as connection:
        connection.execute(
            update(Review)
            .where(Review.id == select(func.min(Review.id)).scalar_subquery())
            .values(decision="approved", decided_at=func.now())
        )
    later = client.get(f"/api/imports/{report['id']}").json()
    assert later["need_you"] == {"total": 14, "from_this_file": 14}
    # What happened on the day stays as it was.
    assert later["houses"] == report["houses"]


def test_a_house_with_two_questions_needs_you_once(client: TestClient) -> None:
    content = to_csv([{**GOOD_ROW, "list_price": "12", "sqft": "9"}])
    assert upload(client, content).json()["need_you"]["total"] == 1


def test_rejected_rows_are_listed_with_their_reason(client: TestClient) -> None:
    report = upload(client, (DATA / "unseen.csv").read_bytes()).json()
    assert report["rejected_rows"] == [
        {"row_number": 8, "name": "U06", "reason": "The street is missing: blank"},
        {
            "row_number": 9,
            "name": "U07",
            "reason": "The street is missing: no house number",
        },
    ]
    assert report["rows"]["waiting"] == 1


# The list


def test_no_imports_yet(client: TestClient) -> None:
    response = client.get("/api/imports")
    assert response.status_code == 200
    assert response.json() == {"total": 0, "imports": []}


def test_past_imports_are_newest_first(client: TestClient) -> None:
    first, second = upload(client).json(), upload(client, name="again.csv").json()
    body = client.get("/api/imports").json()
    assert body["total"] == 2
    assert [item["id"] for item in body["imports"]] == [second["id"], first["id"]]
    assert body["imports"][0] == {
        "id": second["id"],
        "file_name": "again.csv",
        "imported_at": second["imported_at"],
        "rows_arrived": 187,
        "rows_new": 0,
        "rows_known": 187,
        "rows_rejected": 0,
        "houses_added": 0,
    }


def test_only_the_latest_imports_are_listed(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("app.reports.IMPORTS_SHOWN", 2)
    for _ in range(3):
        upload(client, to_csv([GOOD_ROW]))
    body = client.get("/api/imports").json()
    assert (body["total"], len(body["imports"])) == (3, 2)


# Errors


def test_no_file(client: TestClient, database: Engine) -> None:
    for response in (
        client.post("/api/imports"),
        client.post("/api/imports", data={"file": ""}),
        client.post("/api/imports", files={"other": ("a.csv", MESSY)}),
    ):
        assert assert_error(response, 422, "file_missing") == (
            "No file was sent. Choose a CSV file and upload it."
        )
    assert count_imports(database) == 0


def test_a_refused_file_passes_on_its_message(
    client: TestClient, database: Engine
) -> None:
    response = upload(client, name="houses.xlsx")
    message = assert_error(response, 415, "not_csv")
    assert message.startswith("houses.xlsx is not a CSV file.")
    assert count_imports(database) == 0


@pytest.mark.parametrize("says_its_size", [True, False])
def test_a_huge_upload_is_stopped_before_it_is_read(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, says_its_size: bool
) -> None:
    def read_too_early(*_: object) -> None:
        raise AssertionError("the file was read")

    monkeypatch.setattr(imports_api, "import_csv", read_too_early)
    sent = 0

    def chunks() -> Iterator[bytes]:
        nonlocal sent
        yield b'--x\r\nContent-Disposition: form-data; name="file"; '
        yield b'filename="a.csv"\r\n\r\n'
        while sent < 60:
            sent += 1
            yield b"x" * 1024 * 1024
        yield b"\r\n--x--\r\n"

    headers = {"Content-Type": "multipart/form-data; boundary=x"}
    if says_its_size:
        headers["Content-Length"] = str(60 * 1024 * 1024)
    response = client.post("/api/imports", content=chunks(), headers=headers)
    assert assert_error(response, 413, "file_too_large") == (
        "The file is over the 5 MB limit. Split it into smaller files and upload "
        "each one."
    )


@pytest.mark.parametrize(
    ("name", "safe"),
    [
        ("Cañon homes.csv", "Cañon homes.csv"),
        ("a\r\nERROR fake log line\x00.csv", "aERROR fake log line.csv"),
        ("x" * 500 + ".csv", "x" * 196 + ".csv"),
    ],
)
def test_a_file_name_is_made_safe(name: str, safe: str) -> None:
    assert imports_api.tidy_file_name(name) == safe


@pytest.mark.parametrize("number", [0, -1, 999, 2**63 - 1])
def test_an_import_that_does_not_exist(client: TestClient, number: int) -> None:
    response = client.get(f"/api/imports/{number}")
    assert assert_error(response, 404, "import_not_found") == (
        "This import doesn't exist. It may have been cleared. Go back to the latest "
        "report."
    )


@pytest.mark.parametrize("number", ["abc", "1.5", str(2**63)])
def test_an_import_number_that_is_not_valid(client: TestClient, number: str) -> None:
    response = client.get(f"/api/imports/{number}")
    assert "import_id" in assert_error(response, 422, "invalid_input")


@pytest.mark.parametrize("path", ["upload", "/api/imports", "/api/imports/1"])
def test_the_database_is_down(path: str, caplog: pytest.LogCaptureFixture) -> None:
    client = TestClient(create_app(create_database_engine(UNREACHABLE)))
    response = upload(client) if path == "upload" else client.get(path)
    assert assert_error(response, 503, "database_unavailable") == (
        "The app can't reach its database. Wait a minute and try again."
    )
    errors = [r for r in caplog.records if r.levelno >= logging.ERROR]
    assert len(errors) == 1
    assert "hunter2" not in caplog.text


def test_an_unexpected_error_saves_nothing_and_logs_no_rows(
    database: Engine, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def break_a_rule(connection: Connection, *_: object) -> None:
        connection.execute(
            insert(RawRow),
            {"original": {"address": "7562 Magnolia Blvd"}, "name": UPLOADED_TEXT},
        )

    monkeypatch.setattr(importing, "save_changes", break_a_rule)
    response = upload(TestClient(create_app(database)))
    assert_error(response, 500, "unexpected_error")
    assert "INSERT" not in response.text
    assert count_imports(database) == 0
    errors = [r for r in caplog.records if r.levelno >= logging.ERROR]
    assert len(errors) == 1
    # The database error must not copy uploaded rows into the log.
    assert "null value in column" in caplog.text
    assert UPLOADED_TEXT not in caplog.text


# Logs


def test_an_import_logs_its_start_and_finish(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO, logger="app")
    response = upload(client)
    started, finished = [
        r.getMessage() for r in caplog.records if r.name == "app.imports_api"
    ]
    request_id = response.headers["X-Request-ID"]
    assert "started" in started and request_id in started
    assert "finished" in finished and request_id in finished
    assert f"import_id={response.json()['id']}" in finished
    assert "arrived=187 added=120 merged=67" in finished


# Never freezing


def test_extra_imports_are_told_to_wait(client: TestClient, database: Engine) -> None:
    slots = imports_api.IMPORT_SLOTS
    taken = 0
    while slots.acquire(blocking=False):
        taken += 1
    try:
        response = upload(client)
        assert_error(response, 503, "import_busy")
        assert client.get("/api/health").status_code == 200
    finally:
        slots.release(taken)
    assert count_imports(database) == 0
    assert upload(client).status_code == 201


@contextmanager
def running_server(engine: Engine) -> Iterator[str]:
    """A real server, because the test client can't show a freeze."""
    config = uvicorn.Config(create_app(engine), port=0, log_config=None)
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run)
    thread.start()
    try:
        while not server.started:
            time.sleep(0.01)
        port = server.servers[0].sockets[0].getsockname()[1]
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join()


def test_health_answers_while_a_large_import_runs(database: Engine) -> None:
    rows = read_file("messy-properties.csv")
    large = [
        {**row, "address": f"{copy}{row['address']}"}
        for copy in range(1, 14)
        for row in rows
    ]
    statuses: list[int] = []
    with running_server(database) as url:

        def send() -> None:
            files = {"file": ("large.csv", to_csv(large))}
            response = httpx.post(f"{url}/api/imports", files=files, timeout=60)
            statuses.append(response.status_code)

        importer = threading.Thread(target=send)
        importer.start()
        waits: list[float] = []
        while importer.is_alive():
            start = time.perf_counter()
            assert httpx.get(f"{url}/api/health", timeout=5).status_code == 200
            waits.append(time.perf_counter() - start)
        importer.join()
    assert statuses == [201]
    # A frozen app would answer once, after the import.
    assert len(waits) >= 5
    assert max(waits) < 1
