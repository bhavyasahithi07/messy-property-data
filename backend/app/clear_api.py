import logging
from http import HTTPStatus

from fastapi import APIRouter, Request
from pydantic import BaseModel
from sqlalchemy import Engine, func, select, text

from app.errors import ApiError
from app.importing import wait_for_turn
from app.tables import Property

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/clear")

CONFIRMATION = "CLEAR"


class ClearIn(BaseModel):
    confirm: str = ""


class ClearOut(BaseModel):
    houses_deleted: int


@router.post("")
def clear_data(request: Request, body: ClearIn) -> ClearOut:
    """Delete everything. The numbers of old imports are never used again, so an
    old page can't show or answer something new."""
    if body.confirm != CONFIRMATION:
        raise ApiError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "not_confirmed",
            "Nothing was deleted. Type CLEAR in capitals to delete everything.",
        )
    engine: Engine = request.app.state.engine
    with engine.begin() as connection:
        wait_for_turn(connection)
        houses = connection.scalar(select(func.count()).select_from(Property)) or 0
        connection.execute(
            text("TRUNCATE imports, raw_rows, properties, reviews, changes")
        )
    logger.info(
        "All data cleared: houses=%d request_id=%s", houses, request.state.request_id
    )
    return ClearOut(houses_deleted=houses)
