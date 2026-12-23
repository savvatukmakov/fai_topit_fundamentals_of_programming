import json
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from course_tracker.exceptions import StorageError
from course_tracker.services import Course

from course_tracker.models import Student, Laboratory, Submission


def course_to_dict(course: Course) -> dict:
    """Преобразует данные курса в словарь."""
    return {
        "students": [asdict(student) for student in course.students.values()],
        "laboratories": [asdict(lab) for lab in course.laboratories.values()],
        "submissions": [asdict(work) for work in course.submissions]
    }

def json_default(value):
    """Преобразует типы данных, которые JSON не поддерживает."""
    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if isinstance(value, set):
        return sorted(value)

    raise TypeError("Неподдерживаемый тип данных")

def save_course(course: Course, path: Path) -> None:
    """Атомарно сохраняет состояние курса в JSON."""
    temp_path = None

    try:
        # Создаём папку для хранения данных.
        path.parent.mkdir(parents=True, exist_ok=True)

        # Записываем данные во временный файл.
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            temp_path = Path(file.name)
            json.dump(course_to_dict(course), file,
                      default=json_default, ensure_ascii=False, indent=4)

        # Заменяем основной файл после успешной записи.
        temp_path.replace(path)

    except (OSError, TypeError, ValueError) as error:
        raise StorageError(f"Ошибка сохранения: {error}") from error

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)

def load_course(path: Path) -> Course:
    """Загружает состояние курса из JSON."""
    course = Course()

    # При первом запуске сохранённых данных ещё нет.
    if not path.exists():
        return course

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        # Восстанавливаем студентов.
        for item in data["students"]:
            item["registered_at"] = date.fromisoformat(item["registered_at"])
            course.add_student(Student(**item))

        # Восстанавливаем лабораторные работы.
        for item in data["laboratories"]:
            item["deadline"] = date.fromisoformat(item["deadline"])
            item["tags"] = set(item["tags"])
            course.add_laboratory(Laboratory(**item))

        # Восстанавливаем попытки сдачи.
        for item in data["submissions"]:
            item["submitted_at"] = datetime.fromisoformat(item["submitted_at"])
            course.get_student(item["student_id"])
            lab = course.get_laboratory(item["laboratory_id"])

            work = Submission(**item, max_score=lab.max_score)
            course.submissions.append(work)

        return course

    except (OSError, ValueError, TypeError, KeyError) as error:
        raise StorageError(f"Ошибка загрузки: {error}") from error

