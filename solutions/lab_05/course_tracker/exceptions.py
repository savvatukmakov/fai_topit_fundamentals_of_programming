class CourseTrackerError(Exception):
    """Общая ошибка приложения."""


class ValidationError(CourseTrackerError):
    """Ошибка проверки входных данных."""


class DuplicateError(CourseTrackerError):
    """Ошибка при попытке добавить уже существующий объект."""


class NotFoundError(CourseTrackerError):
    """Ошибка при поиске несуществующего объекта."""


class StorageError(CourseTrackerError):
    """Ошибка при работе с хранилищем."""