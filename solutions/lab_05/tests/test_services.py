from datetime import date

import pytest

from course_tracker.exceptions import DuplicateError, NotFoundError
from course_tracker.models import Student, Laboratory
from course_tracker.services import Course


def test_duplicate_student():
    """Проверяем отклонение повторной регистрации."""
    course = Course()

    course.add_student(Student("s001", "Анна Смирнова", "P3120"))

    with pytest.raises(DuplicateError):
        course.add_student(Student("s001", "Иван Иванов", "P3121"))

def test_add_laboratory():
    """Проверяем добавление и получение лабораторной работы."""
    course = Course()

    lab = Laboratory("lab_01", "Базовые типы", 100, date(2026, 10, 15))
    course.add_laboratory(lab)

    assert course.get_laboratory("lab_01") is lab


def test_laboratory_not_found():
    """Проверяем поиск несуществующей работы."""
    course = Course()

    with pytest.raises(NotFoundError):
        course.get_laboratory("lab_99")

def test_submission_numbering_and_best_score():
    """Проверяем нумерацию попыток и лучший результат."""
    course = Course()

    course.add_student(Student("s001", "Анна Смирнова", "P3120"))
    course.add_laboratory(
        Laboratory("lab_01", "Базовые типы", 100, date(2026, 10, 15))
    )

    # Проверяем результат до первой сдачи.
    assert course.best_score("s001", "lab_01") is None

    # Добавляем три попытки с разными результатами.
    first = course.submit("s001", "lab_01", 70)
    second = course.submit("s001", "lab_01", 90)
    third = course.submit("s001", "lab_01", 80)

    # Проверяем автоматическую нумерацию.
    assert first.attempt == 1
    assert second.attempt == 2
    assert third.attempt == 3
    assert len(course.submissions) == 3

    # Проверяем лучший результат.
    assert course.best_score("s001", "lab_01") == 90

def test_average_score():
    """Проверяем расчёт среднего балла студента."""
    course = Course()

    course.add_student(Student("s001", "Анна Смирнова", "P3120"))
    course.add_student(Student("s002", "Иван Иванов", "P3120"))

    course.add_laboratory(
        Laboratory("lab_01", "Базовые типы", 100, date(2026, 10, 15))
    )

    # Проверяем результат до первой сдачи.
    assert course.average_score("s001") is None

    # Добавляем попытки двух студентов.
    course.submit("s001", "lab_01", 70)
    course.submit("s001", "lab_01", 90)
    course.submit("s002", "lab_01", 30)

    # Проверяем средний балл Анны.
    assert course.average_score("s001") == pytest.approx(80.0)

def test_missing_labs():
    """Проверяем получение списка несданных работ."""
    course = Course()

    course.add_student(Student("s001", "Анна Смирнова", "P3120"))

    # Добавляем три лабораторные работы.
    course.add_laboratory(
        Laboratory("lab_01", "Типы данных", 100, date(2026, 10, 15))
    )
    course.add_laboratory(
        Laboratory("lab_02", "Коллекции", 100, date(2026, 10, 20))
    )
    course.add_laboratory(
        Laboratory("lab_03", "Функции", 100, date(2026, 10, 25))
    )

    # Первую работу приняли, вторую только отправили.
    course.submit("s001", "lab_01", 85)
    course.accept_submission("s001", "lab_01", 1)

    course.submit("s001", "lab_02", 90)

    # Проверяем список несданных работ.
    missing = course.missing_labs("s001")

    assert [lab.laboratory_id for lab in missing] == ["lab_02", "lab_03"]

def test_reject_submission():
    """Проверяем отклонение попытки и сохранение причины."""
    course = Course()
    course.add_student(Student("s001", "Анна Смирнова", "P3120"))
    course.add_laboratory(Laboratory("lab_01", "Типы данных", 100, date(2026, 10, 15)))

    work = course.submit("s001", "lab_01", 70)

    course.reject_submission("s001", "lab_01", 1, "Не пройдены проверки")

    assert work.status == "rejected"
    assert work.comment == "Не пройдены проверки"

def test_student_activity():
    """Проверяем изменение активности и сохранение истории."""
    course = Course()
    student = Student("s001", "Анна Смирнова", "P3120")
    course.add_student(student)
    course.add_laboratory(Laboratory("lab_01", "Типы данных", 100, date(2026, 10, 15)))
    course.submit("s001", "lab_01", 85)

    # Проверяем деактивацию и сохранение результатов.
    course.deactivate_student("s001")
    assert student.active is False
    assert course.get_student("s001") is student
    assert course.best_score("s001", "lab_01") == 85

    # Проверяем повторную активацию.
    course.activate_student("s001")
    assert student.active is True

def test_search_students():
    """Проверяем поиск по части имени без учёта регистра."""
    course = Course()
    anna = Student("s001", "Анна Смирнова", "P3120")
    boris = Student("s002", "Борис Иванов", "P3121")

    course.add_student(anna)
    course.add_student(boris)

    # Проверяем поиск с разным регистром.
    assert course.search_students("смир") == [anna]
    assert course.search_students("СМИР") == [anna]

    # Проверяем отсутствие совпадений.
    assert course.search_students("Петров") == []

def test_list_students():
    """Проверяем сортировку студентов по разным параметрам."""
    course = Course()
    anna = Student("s002", "Анна Смирнова", "P3121")
    boris = Student("s001", "Борис Иванов", "P3120")

    course.add_student(boris)
    course.add_student(anna)

    # Проверяем все три варианта сортировки.
    assert course.list_students("name") == [anna, boris]
    assert course.list_students("group") == [boris, anna]
    assert course.list_students("id") == [boris, anna]

    # Проверяем сохранение исходного порядка в словаре.
    assert list(course.students.values()) == [boris, anna]

def test_course_iteration():
    """Проверяем специальные методы и независимость итераторов."""
    course = Course()
    anna = Student("s001", "Анна Смирнова", "P3120")
    boris = Student("s002", "Борис Иванов", "P3121")

    course.add_student(anna)
    course.add_student(boris)

    # Проверяем количество студентов и наличие идентификатора.
    assert len(course) == 2
    assert "s001" in course
    assert "s003" not in course

    # Проверяем повторный обход.
    assert list(course) == [anna, boris]
    assert list(course) == [anna, boris]

    # Проверяем независимость итераторов.
    it1 = iter(course)
    it2 = iter(course)

    assert next(it1) is anna
    assert next(it1) is boris
    assert next(it2) is anna

def test_history():
    """Проверяем историю попыток и работу генератора."""
    course = Course()
    course.add_student(Student("s001", "Анна Смирнова", "P3120"))
    course.add_student(Student("s002", "Борис Иванов", "P3121"))
    course.add_laboratory(Laboratory("lab_01", "Типы данных", 100, date(2026, 10, 15)))

    first = course.submit("s001", "lab_01", 70)
    course.submit("s002", "lab_01", 60)
    second = course.submit("s001", "lab_01", 90)

    # Проверяем получение попыток только выбранного студента.
    history = course.history("s001")

    assert next(history) is first
    assert next(history) is second

    # Проверяем исчерпание генератора и создание нового.
    assert list(history) == []
    assert list(course.history("s001")) == [first, second]