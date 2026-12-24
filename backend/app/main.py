from pathlib import Path

from fastapi import FastAPI
from sqlalchemy import Engine

from app.clear_api import router as clear_router
from app.errors import add_error_handling
from app.frontend import serve_frontend
from app.health import router as health_router
from app.houses_api import router as houses_router
from app.imports_api import router as imports_router
from app.reviews_api import router as reviews_router
from app.upload_limit import UploadLimit


def create_app(engine: Engine, frontend_dist: Path | None = None) -> FastAPI:
    app = FastAPI(title="Messy property data")
    app.state.engine = engine
    # Added first, so the error handling is around it.
    app.add_middleware(UploadLimit)
    add_error_handling(app)
    app.include_router(health_router)
    app.include_router(imports_router)
    app.include_router(reviews_router)
    app.include_router(houses_router)
    app.include_router(clear_router)
    if frontend_dist:
        serve_frontend(app, frontend_dist)
    return app
