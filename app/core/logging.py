import logging
import sys
from typing import Optional

LOG_FORMAT = (
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)


def configure_logging(level: str = "INFO", json_output: bool = False) -> None:
    handlers = [logging.StreamHandler(sys.stdout)]
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format=None if json_output else LOG_FORMAT,
        handlers=handlers,
        force=True,
    )
    if json_output:
        try:
            import pythonjsonlogger  # type: ignore
            from pythonjsonlogger import jsonlogger

            formatter = jsonlogger.JsonFormatter()
            for handler in handlers:
                handler.setFormatter(formatter)
        except ModuleNotFoundError:
            logging.warning("python-json-logger not installed; falling back to plain text logs")


def get_logger(name: Optional[str] = None) -> logging.Logger:
    return logging.getLogger(name if name else __name__)
