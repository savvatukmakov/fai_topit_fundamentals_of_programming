from contextlib import contextmanager
from copy import deepcopy

from course_tracker.exceptions import ValidationError
from course_tracker.services import Course


class History:
    """Хранит снимок курса и состояние для отмены изменения."""

    def __init__(self):
        self.snapshot: Course | None = None
        self.previous: Course | None = None

    def create_snapshot(self, course: Course) -> None:
        """Создаёт независимый снимок курса."""
        self.snapshot = deepcopy(course)

    def restore_snapshot(self) -> Course:
        """Возвращает копию сохранённого состояния."""
        if self.snapshot is None:
            raise ValidationError("Снимок ещё не создан")

        return deepcopy(self.snapshot)

    def save_previous(self, course: Course) -> None:
        """Сохраняет состояние перед изменением."""
        self.previous = deepcopy(course)

    def undo(self) -> Course:
        """Отменяет последнее изменение."""
        if self.previous is None:
            raise ValidationError("Нет действий для отмены")

        course = self.previous
        self.previous = None
        return course

@contextmanager
def transaction(course: Course):
    """Восстанавливает состояние курса при возникновении ошибки."""
    backup = deepcopy(course)

    try:
        yield course

    except Exception:
        # Восстанавливаем состояние курса до изменения.
        course.students = backup.students
        course.laboratories = backup.laboratories
        course.submissions = backup.submissions

        raise

if __name__ == "__main__":
    from course_tracker.models import Student

    course = Course()
    course.add_student(Student("s001", "Анна Смирнова", "P3120"))

    print("До транзакции:", len(course))

    try:
        with transaction(course):
            # Добавляем нового студента.
            course.add_student(Student("s002", "Борис Иванов", "P3121"))
            print("Внутри транзакции:", len(course))

            # Искусственно вызываем ошибку для проверки отката.
            raise ValueError("Искусственная ошибка")

    except ValueError as error:
        print("Ошибка:", error)

    print("После транзакции:", len(course))
    print("Борис остался на курсе:", "s002" in course)