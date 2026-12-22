from dataclasses import dataclass, field, InitVar
from datetime import date, datetime

from course_tracker.exceptions import ValidationError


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

        if self.max_score <= 0:
            raise ValidationError("Максимальный балл должен быть положительным")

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
        if self.attempt <= 0:
            raise ValidationError("Номер попытки должен быть положительным")

        if not 0 <= self.score <= max_score:
            raise ValidationError("Балл выходит за допустимые границы")

        if self.status not in {"submitted", "accepted", "rejected"}:
            raise ValidationError("Некорректный статус попытки")