import json
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from course_tracker.exceptions import StorageError
from course_tracker.services import Course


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

if __name__ == "__main__":
    from course_tracker.models import Student, Laboratory

    # Создаём курс с одной лабораторной работой и студентом.
    course = Course()
    course.add_student(Student("s001", "Анна Смирнова", "P3120"))
    course.add_laboratory(
        Laboratory("lab_01", "Типы данных", 100, date(2026, 10, 15),
                   tags={"python", "types"})
    )
    course.submit("s001", "lab_01", 85)

    # Преобразуем курс в словарь, затем в JSON.
    # Проверяем сохранение курса в файл.
    path = Path("data/course.json")
    save_course(course, path)

    print("Файл создан:", path.exists())
    print("Путь к файлу:", path)