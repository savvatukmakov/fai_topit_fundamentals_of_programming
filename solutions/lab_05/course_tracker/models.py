from dataclasses import dataclass, field, InitVar
from datetime import date, datetime

from course_tracker.exceptions import ValidationError

import math


@dataclass
class Student:
    """Студент учебного курса."""

    student_id: str
    full_name: str
    group: str
    registered_at: date = field(default_factory=date.today)
    active: bool = True

    def __post_init__(self) -> None:
        """Проверяет корректность данных студента."""
        if not self.student_id or any(char.isspace() for char in self.student_id):
            raise ValidationError("Некорректный идентификатор студента")

        if not self.full_name.strip():
            raise ValidationError("Имя студента не может быть пустым")

@dataclass
class Laboratory:
    """Лабораторная работа учебного курса."""

    laboratory_id: str
    title: str
    max_score: float
    deadline: date
    description: str = ""
    tags: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        """Проверяет данные лабораторной и нормализует теги."""
        if not self.laboratory_id.strip():
            raise ValidationError("Идентификатор работы не может быть пустым")

        if not self.title.strip():
            raise ValidationError("Название работы не может быть пустым")

        # Проверяем, что максимальный балл положительный и конечный.
        if not math.isfinite(self.max_score) or self.max_score <= 0:
            raise ValidationError("Максимальный балл должен быть положительным и конечным")

        self.tags = {tag.strip().lower() for tag in self.tags if tag.strip()}


@dataclass
class Submission:
    """Попытка сдачи лабораторной работы."""

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    submitted_at: datetime = field(default_factory=datetime.now)
    comment: str = ""
    status: str = "submitted"
    max_score: InitVar[float] = 100.0

    def __post_init__(self, max_score: float) -> None:
        """Проверяет номер попытки, результат и статус."""
        # Проверяем, что номер попытки является положительным целым числом.
        if type(self.attempt) is not int or self.attempt <= 0:
            raise ValidationError("Номер попытки должен быть положительным целым числом")

        if not 0 <= self.score <= max_score:
            raise ValidationError("Балл выходит за допустимые границы")

        if self.status not in {"submitted", "accepted", "rejected"}:
            raise ValidationError("Некорректный статус попытки")