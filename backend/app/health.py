from typing import Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.errors import database_unavailable

router = APIRouter(prefix="/api")


class Health(BaseModel):
    status: Literal["ok"]
    database: Literal["connected"]


@router.get("/health")
def read_health(request: Request) -> Health:
    engine: Engine = request.app.state.engine
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise database_unavailable() from error
    return Health(status="ok", database="connected")
