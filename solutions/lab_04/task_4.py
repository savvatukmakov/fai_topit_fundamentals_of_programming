from dataclasses import dataclass
from collections.abc import Iterator

@dataclass
class Submission:
    """Одна попытка сдачи лабораторной работы."""

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        """Проверяет данные попытки после заполнения полей."""
        if not self.student_id.strip():
            raise ValueError("Идентификатор студента не может быть пустым")
        if not self.laboratory_id.strip():
            raise ValueError("Идентификатор лабораторной не может быть пустым")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if not 0 <= self.score <= 100:
            raise ValueError("Балл должен быть от 0 до 100")

class Student:
    """Студент и его попытки сдачи лабораторных работ."""

    def __init__(self, student_id: str, name: str) -> None:
        if not self.is_valid_id(student_id):
            raise ValueError("Идентификатор студента не может быть пустым")

        self.student_id = student_id
        self.name = name
        self._submissions: list[Submission] = []

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        """Проверяет, есть ли в идентификаторе непробельные символы."""
        return bool(student_id.strip())

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        """Создаёт студента по идентификатору и полному имени."""
        name = " ".join(full_name.split())
        return cls(student_id, name)

    def add_submission(self, submission: Submission) -> None:
        """Добавляет попытку сдачи этого студента."""
        if submission.student_id != self.student_id:
            raise ValueError("Работа принадлежит другому студенту")

        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Возвращает попытки сдачи в виде кортежа."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Возвращает средний балл по всем попыткам студента."""
        if not self._submissions:
            return 0.0

        total = sum(work.score for work in self._submissions)
        return total / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float | None:
        """Возвращает лучший балл за указанную лабораторную."""
        scores = [
            work.score
            for work in self._submissions
            if work.laboratory_id == laboratory_id
        ]
        return max(scores, default=None)

    def sorted_submissions(self) -> list[Submission]:
        """Возвращает работы по возрастанию номера попытки и балла."""
        return sorted(self._submissions, key=lambda work: (work.attempt, work.score))

    def __len__(self) -> int:
        """Возвращает количество попыток студента."""
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        """Возвращает итератор по попыткам в порядке добавления."""
        return iter(self._submissions)

    def __str__(self) -> str:
        """Возвращает имя студента, идентификатор и количество попыток."""
        return f"{self.name} ({self.student_id}), попыток: {len(self)}"

    def __repr__(self) -> str:
        """Возвращает название класса и значения его полей для отладки."""
        return (
            f"Student(student_id={self.student_id!r}, name={self.name!r}, "
            f"submissions={self._submissions!r})"
        )

if __name__ == "__main__":
    # Создаём попытку с допустимым баллом и смотрим, какие поля сохранились.
    submission = Submission("s1", "lab_04", 1, 85.0)
    print("Первая попытка:", submission)

    # Проверяем, что балл выше 100 вызывает ошибку.
    try:
        Submission("s1", "lab_04", 2, 105.0)
    except ValueError as error:
        print("Ошибка в балле:", error)

    # Добавляем Анне её работу и читаем результат через свойство submissions.
    student = Student("s1", "Анна")
    student.add_submission(submission)
    print("Работы Анны:", student.submissions)

    # Пробуем добавить Анне работу другого студента и проверяем,
    # что после ошибки у неё осталась только своя работа.
    other_submission = Submission("s2", "lab_04", 1, 90.0)
    try:
        student.add_submission(other_submission)
    except ValueError as error:
        print("Чужая работа:", error)

    print("Количество работ после проверки:", len(student.submissions))

    # Добавляем вторую попытку по lab_04 и первую по lab_03.
    student.add_submission(Submission("s1", "lab_04", 2, 95.0))
    student.add_submission(Submission("s1", "lab_03", 1, 60.0))

    # Сравниваем среднее по всем попыткам и лучший балл по каждой работе.
    print("Средний балл Анны:", student.average_score)
    print("Лучший балл за lab_04:", student.best_score("lab_04"))
    print("Лучший балл за lab_03:", student.best_score("lab_03"))

    # Проверяем, что вернёт метод для работы, которую Анна ещё не сдавала.
    print("Лучший балл за lab_05:", student.best_score("lab_05"))

    # Проверяем, сколько всего попыток у Анны, и обходим их в порядке добавления.
    print("Количество попыток Анны:", len(student))
    for work in student:
        print("Работа:", work.laboratory_id, "Попытка:", work.attempt, "Балл:", work.score)

    # Сравниваем обычный вывод студента и представление для отладки.
    print("Студент:", student)
    print("Для отладки:", repr(student))

    # Проверяем идентификаторы до создания студента.
    print("Идентификатор s2 подходит:", Student.is_valid_id("s2"))
    print("Только пробелы:", Student.is_valid_id("   "))

    # Создаём студента по полному имени с лишними пробелами.
    second_student = Student.from_full_name("s2", "  Борис   Иванов  ")
    print("Новый студент:", second_student)

    # Смотрим, в каком порядке Анна сдала работы.
    print("До сортировки:", [(work.attempt, work.score) for work in student])

    # Сортируем по номеру попытки, а при равенстве — по баллу.
    ordered = student.sorted_submissions()
    print("Отсортированный список:", [(work.attempt, work.score) for work in ordered])

    # Проверяем, сохранился ли исходный порядок у Анны.
    print("Порядок у Анны:", [(work.attempt, work.score) for work in student])

