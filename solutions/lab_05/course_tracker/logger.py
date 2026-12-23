import logging
from functools import wraps


def setup_logging() -> None:
    """Настраивает запись событий в файл."""
    logging.basicConfig(
        filename="course_tracker.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8"
    )


def log_command(func):
    """Записывает вызовы команд и возникающие ошибки."""
    @wraps(func)
    def wrapper(course, history, command):
        logging.info("Команда: %s", " ".join(command))

        try:
            return func(course, history, command)
        except Exception as error:
            logging.error("Ошибка: %s", error)
            raise

    return wrapper