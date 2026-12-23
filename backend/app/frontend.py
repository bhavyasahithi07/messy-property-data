from http import HTTPStatus
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

# The same place on a laptop and in the container.
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


def serve_frontend(app: FastAPI, dist: Path) -> None:
    """Add this after every API route, because it answers all other addresses."""
    index = dist / "index.html"
    app.mount("/assets", StaticFiles(directory=dist / "assets"))

    @app.get("/{path:path}", include_in_schema=False)
    def read_page(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(HTTPStatus.NOT_FOUND)
        # React decides what /review shows, so every page gets the same file.
        # no-cache makes browsers pick up a new version after each deploy.
        return FileResponse(index, headers={"Cache-Control": "no-cache"})
