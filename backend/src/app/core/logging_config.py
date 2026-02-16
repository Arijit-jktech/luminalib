import logging
import logging.config
from logging import Logger
from typing import Optional
from contextvars import ContextVar

request_id_var: ContextVar[Optional[str]] = ContextVar("request_id", default=None)


class RequestIDFilter(logging.Filter):
    """Logging filter that injects a request id from a ContextVar into log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get() or "-"
        return True


DEFAULT_LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "request_id": {
            "()": RequestIDFilter
        }
    },
    "formatters": {
        "standard": {
            "format": "%(asctime)s %(levelname)s %(name)s [%(request_id)s] %(message)s",
            "datefmt": "%Y-%m-%dT%H:%M:%S%z",
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
            "filters": ["request_id"],
            "level": "INFO",
        }
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "uvicorn": {"level": "INFO", "handlers": ["console"], "propagate": False},
        "uvicorn.error": {"level": "INFO", "handlers": ["console"], "propagate": False},
        "sqlalchemy.engine": {"level": "WARN", "handlers": ["console"], "propagate": False},
    },
}


def setup_logging(config: dict = None) -> None:
    """Configure logging for the application.

    Call this early (module import / startup) so other modules get configured loggers.
    """
    cfg = config or DEFAULT_LOGGING
    logging.config.dictConfig(cfg)


def get_logger(name: str) -> Logger:
    return logging.getLogger(name)
