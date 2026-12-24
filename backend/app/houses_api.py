from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Path, Request
from sqlalchemy import Engine

from app.errors import ApiError
from app.house_reports import HouseList, HouseReport, list_houses, read_house
from app.imports_api import LARGEST_ID

router = APIRouter(prefix="/api/houses")


@router.get("")
def show_houses(request: Request) -> HouseList:
    engine: Engine = request.app.state.engine
    with engine.connect() as connection:
        return list_houses(connection)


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
