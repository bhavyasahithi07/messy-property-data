import logging
import sys
from pathlib import Path

import uvicorn
from alembic.util import CommandError
from sqlalchemy.exc import SQLAlchemyError

from app.database import create_database_engine
from app.frontend import FRONTEND_DIST
from app.logs import set_up_logging
from app.main import create_app
from app.migrate import migrate
from app.settings import SettingsError, load_settings

logger = logging.getLogger(__name__)


def find_frontend() -> Path | None:
    if FRONTEND_DIST.is_dir():
        return FRONTEND_DIST
    logger.warning("No built frontend found, so only the API is served.")
    return None


def main() -> None:
    set_up_logging()
    try:
        settings = load_settings()
    except SettingsError as error:
        logger.error("The app can't start. %s", error)
        sys.exit(1)
    engine = create_database_engine(settings.database_url)
    try:
        migrate(engine)
    except (SQLAlchemyError, CommandError):
        logger.exception("The app can't start. Its tables could not be prepared.")
        sys.exit(1)
    app = create_app(engine, find_frontend())
    # 0.0.0.0 because Render reaches the app from outside the container.
    # log_config=None keeps uvicorn on our logging instead of its own.
    uvicorn.run(app, host="0.0.0.0", port=settings.port, log_config=None)


if __name__ == "__main__":
    main()
