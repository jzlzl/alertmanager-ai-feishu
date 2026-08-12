import os
import sys

from loguru import logger as _logger


def init_logger(config: dict | None = None):
    _logger.remove()
    config = config or {}
    log_config = config.get("log", {})
    level = log_config.get("level", "INFO").upper()
    _logger.add(sys.stderr, level=level, enqueue=True)

    log_file = log_config.get("file")
    if log_file:
        log_dir = os.path.dirname(log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
        _logger.add(
            log_file,
            level=level,
            rotation=log_config.get("max_size_mb", 10) * 1024 * 1024,
            retention=log_config.get("backup_count", 5),
            encoding="utf-8",
        )
    return _logger


logger = init_logger()


def setup_logger(config: dict | None = None):
    global logger
    logger = init_logger(config)
    return logger
