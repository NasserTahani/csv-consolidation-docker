import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


class AppLogger:
    _logger = None

    @staticmethod
    def get_logger(
        name: str = "app",
        log_file: str = "logs/app.log",
        level: int = logging.INFO,
        console: bool = True
    ) -> logging.Logger:
        """
        Returns a configured logger instance.
        Ensures handlers are added only once.
        """

        if AppLogger._logger:
            return AppLogger._logger

        # Ensure log directory exists
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)

        logger = logging.getLogger(name)
        logger.setLevel(level)
        logger.propagate = False  # prevent duplicate logs

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )

        # File handler (rotates at 5MB)
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=5 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Optional console handler
        if console:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        AppLogger._logger = logger
        return logger