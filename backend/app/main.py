from fastapi import FastAPI

from app.errors import add_error_handling


def create_app() -> FastAPI:
    app = FastAPI(title="Messy property data")
    add_error_handling(app)
    return app
