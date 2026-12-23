import sys

import uvicorn

from app.main import create_app
from app.settings import SettingsError, load_settings


def main() -> None:
    try:
        settings = load_settings()
    except SettingsError as error:
        sys.exit(f"The app can't start. {error}")
    # 0.0.0.0 because Render reaches the app from outside the container.
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.port)


if __name__ == "__main__":
    main()
