from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Path, Query, Request, Response
from sqlalchemy import Engine

from app.errors import ApiError
from app.export import ExportCounts, count_export, write_export
from app.house_reports import (
    HouseList,
    HouseReport,
    StatusFilter,
    list_houses,
    read_house,
)
from app.imports_api import LARGEST_ID
from app.typed_text import tidy_typed

router = APIRouter(prefix="/api/houses")


class HousesOut(HouseList):
    export: ExportCounts


@router.get("")
def show_houses(
    request: Request,
    search: Annotated[str, Query(max_length=200)] = "",
    status: StatusFilter | None = None,
) -> HousesOut:
    engine: Engine = request.app.state.engine
    with engine.connect() as connection:
        found = list_houses(connection, tidy_typed(search), status)
        export = count_export(connection)
    return HousesOut(total=found.total, houses=found.houses, export=export)


# Before "/{house_id}", which would take "export.csv" for a number.
@router.get("/export.csv")
def export_houses(request: Request) -> Response:
    engine: Engine = request.app.state.engine
    with engine.connect() as connection:
        content = write_export(connection)
    return Response(
        content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="clean-houses.csv"'},
    )


@router.get("/{house_id}")
def show_house(
    request: Request, house_id: Annotated[int, Path(le=LARGEST_ID)]
) -> HouseReport:
    engine: Engine = request.app.state.engine
    with engine.connect() as connection:
        house = read_house(connection, house_id)
    if house is None:
        raise ApiError(
            HTTPStatus.NOT_FOUND,
            "house_not_found",
            "This house doesn't exist. It may have been cleared. Go back to the list.",
        )
    return house
