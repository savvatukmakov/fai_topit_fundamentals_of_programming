from datetime import date

import pytest

from course_tracker.exceptions import ValidationError
from course_tracker.models import Student, Laboratory, Submission

def test_student_is_created():
    """Проверяем создание студента с корректными данными."""
    student = Student("s001", "Анна Смирнова", "P3120")

    assert student.student_id == "s001"
    assert student.full_name == "Анна Смирнова"
    assert student.group == "P3120"
    assert student.active is True

def test_student_rejects_empty_id():
    """Проверяем отклонение пустого идентификатора."""
    with pytest.raises(ValidationError):
        Student("", "Анна Смирнова", "P3120")


def test_student_rejects_empty_name():
    """Проверяем отклонение пустого имени."""
    with pytest.raises(ValidationError):
        Student("s001", "", "P3120")

def test_laboratory_is_created():
    """Проверяем создание лабораторной и нормализацию тегов."""
    lab = Laboratory(
        laboratory_id="lab_01",
        title="Базовые типы",
        max_score=100,
        deadline=date(2026, 10, 15),
        tags={"Python", " python ", "TYPES", ""}
    )

    assert lab.laboratory_id == "lab_01"
    assert lab.max_score == 100
    assert lab.tags == {"python", "types"}

def test_submission_rejects_too_large_score():
    """Проверяем отклонение результата выше максимального."""
    with pytest.raises(ValidationError):
        Submission(
            student_id="s001",
            laboratory_id="lab_01",
            attempt=1,
            score=101
        )

def test_submission_rejects_fractional_attempt():
    """Проверяем отклонение дробного номера попытки."""
    with pytest.raises(ValidationError):
        Submission("s001", "lab_01", 1.5, 85)

def test_laboratory_rejects_nan():
    """Проверяем отклонение неопределённого максимального балла."""
    with pytest.raises(ValidationError):
        Laboratory("lab_01", "Типы данных", float("nan"), date(2026, 10, 15))
