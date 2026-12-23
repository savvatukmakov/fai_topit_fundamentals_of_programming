import csv
from pathlib import Path

from course_tracker.exceptions import (
    CourseTrackerError, StorageError, ValidationError
)
from course_tracker.models import Student
from course_tracker.services import Course


def import_csv(course: Course, path: Path,
               data_type: str) -> tuple[int, list[str]]:
    """Загружает студентов или попытки сдачи из CSV."""
    accepted = 0
    errors = []

    if data_type not in ("students", "submissions"):
        raise ValidationError("Неизвестный тип данных")

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            # Получаем названия столбцов.
            header = next(csv.reader(file, strict=True), None)

            if not header:
                raise ValidationError("Отсутствует заголовок CSV")

            for number, line in enumerate(file, start=2):
                try:
                    # Обрабатываем каждую строку отдельно.
                    values = next(csv.reader([line], strict=True))

                    if len(values) != len(header):
                        raise ValidationError("Неверное количество столбцов")

                    row = dict(zip(header, values))

                    # Регистрируем студента.
                    if data_type == "students":
                        student = Student(
                            row["student_id"],
                            row["full_name"],
                            row["group"]
                        )
                        course.add_student(student)

                    # Регистрируем попытку сдачи.
                    else:
                        course.submit(
                            row["student_id"],
                            row["laboratory_id"],
                            float(row["score"]),
                            row.get("comment", "")
                        )

                    accepted += 1

                except (CourseTrackerError, ValueError,
                        KeyError, csv.Error) as error:
                    errors.append(f"Строка {number}: {error}")

    except (OSError, UnicodeError, csv.Error) as error:
        raise StorageError(f"Ошибка чтения CSV: {error}") from error

    return accepted, errors

def export_csv(course: Course, path: Path) -> None:
    """Экспортирует результаты попыток сдачи в CSV."""
    try:
        # Создаём папку для экспорта.
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)

            # Записываем названия столбцов.
            writer.writerow([
                "student_id", "laboratory_id", "attempt",
                "score", "submitted_at", "comment", "status"
            ])

            # Записываем данные каждой попытки.
            for work in course.submissions:
                writer.writerow([
                    work.student_id,
                    work.laboratory_id,
                    work.attempt,
                    work.score,
                    work.submitted_at.isoformat(),
                    work.comment,
                    work.status
                ])

    except (OSError, csv.Error) as error:
        raise StorageError(f"Ошибка экспорта CSV: {error}") from error