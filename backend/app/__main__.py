import logging
import sys

import uvicorn

from app.logs import set_up_logging
from app.main import create_app
from app.settings import SettingsError, load_settings

logger = logging.getLogger(__name__)


def main() -> None:
    set_up_logging()
    try:
        settings = load_settings()
    except SettingsError as error:
        logger.error("The app can't start. %s", error)
        sys.exit(1)
    # 0.0.0.0 because Render reaches the app from outside the container.
    # log_config=None keeps uvicorn on our logging instead of its own.
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.port, log_config=None)


if __name__ == "__main__":
    main()
