from fastapi import FastAPI
from sqlalchemy import Engine

from app.errors import add_error_handling
from app.health import router as health_router


def create_app(engine: Engine) -> FastAPI:
    app = FastAPI(title="Messy property data")
    app.state.engine = engine
    add_error_handling(app)
    app.include_router(health_router)
    return app
