import logging
import sys


def set_up_logging() -> None:
    """Send every log line to stdout, which is where Render reads it."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stdout,
        force=True,
    )
