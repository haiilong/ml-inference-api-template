import logging
import sys
import time

from config import settings

LOG_LEVELS = {
    "CRITICAL": logging.CRITICAL,
    "ERROR": logging.ERROR,
    "WARNING": logging.WARNING,
    "INFO": logging.INFO,
    "DEBUG": logging.DEBUG,
}


def setup_logger():
    log_level_str = settings.LOG_LEVEL.upper()
    log_level = LOG_LEVELS.get(log_level_str, logging.INFO)

    tz = time.strftime("%z")
    formatter_str = (
        f"[%(levelname)s] %(asctime)s.%(msecs)03d{tz} [%(name)s] - "
        f"%(module)s::%(funcName)s:L%(lineno)d: %(message)s"
    )
    formatter = logging.Formatter(formatter_str, datefmt="%Y-%m-%dT%H:%M:%S")

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    logger = logging.getLogger()
    logger.setLevel(log_level)

    if not logger.handlers:
        logger.addHandler(handler)

    logging.getLogger("uvicorn.error").propagate = True
    logging.getLogger("uvicorn.error").setLevel(log_level)

    logging.getLogger("uvicorn.access").handlers = []
    logging.getLogger("uvicorn.access").propagate = False

    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    return logging.getLogger(name)


setup_logger()
