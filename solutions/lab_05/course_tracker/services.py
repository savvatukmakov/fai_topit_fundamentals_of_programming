from course_tracker.exceptions import DuplicateError, NotFoundError, ValidationError
from course_tracker.models import Student, Laboratory, Submission


class Course:
    """Управляет студентами, лабораторными работами и попытками сдачи."""

    def __init__(self) -> None:
        self.students: dict[str, Student] = {}
        self.laboratories: dict[str, Laboratory] = {}
        self.submissions: list[Submission] = []

    def add_student(self, student: Student) -> None:
        """Регистрирует нового студента."""
        if student.student_id in self.students:
            raise DuplicateError("Студент с таким идентификатором уже существует")

        self.students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Возвращает студента по идентификатору."""
        if student_id not in self.students:
            raise NotFoundError("Студент не найден")

        return self.students[student_id]

    def deactivate_student(self, student_id: str) -> None:
        """Деактивирует студента с сохранением истории."""
        student = self.get_student(student_id)
        student.active = False

    def activate_student(self, student_id: str) -> None:
        """Активирует студента."""
        student = self.get_student(student_id)
        student.active = True

    def search_students(self, query: str) -> list[Student]:
        """Ищет студентов по части имени без учёта регистра."""
        query = query.lower()
        result = []

        for student in self.students.values():
            if query in student.full_name.lower():
                result.append(student)

        return result

    def list_students(self, sort_by: str = "name") -> list[Student]:
        """Возвращает список студентов с выбранной сортировкой."""
        students = self.students.values()

        if sort_by == "name":
            return sorted(students, key=lambda student: student.full_name.lower())

        if sort_by == "group":
            return sorted(students, key=lambda student: student.group)

        if sort_by == "id":
            return sorted(students, key=lambda student: student.student_id)

        raise ValidationError("Неизвестный параметр сортировки")

    def add_laboratory(self, laboratory: Laboratory) -> None:
        """Добавляет лабораторную работу на курс."""
        if laboratory.laboratory_id in self.laboratories:
            raise DuplicateError("Лабораторная работа уже существует")

        self.laboratories[laboratory.laboratory_id] = laboratory

    def get_laboratory(self, laboratory_id: str) -> Laboratory:
        """Возвращает лабораторную работу по идентификатору."""
        if laboratory_id not in self.laboratories:
            raise NotFoundError("Лабораторная работа не найдена")

        return self.laboratories[laboratory_id]

    def submit(self, student_id: str, laboratory_id: str,
               score: float, comment: str = "") -> Submission:
        """Регистрирует новую попытку сдачи лабораторной работы."""
        self.get_student(student_id)
        lab = self.get_laboratory(laboratory_id)

        # Определяем номер последней попытки.
        last_attempt = 0

        for work in self.submissions:
            if work.student_id == student_id and work.laboratory_id == laboratory_id:
                last_attempt = max(last_attempt, work.attempt)

        # Создаём и сохраняем новую попытку.
        submission = Submission(
            student_id=student_id,
            laboratory_id=laboratory_id,
            attempt=last_attempt + 1,
            score=score,
            comment=comment,
            max_score=lab.max_score
        )

        self.submissions.append(submission)
        return submission

    def best_score(self, student_id: str, laboratory_id: str) -> float | None:
        """Возвращает лучший результат студента за лабораторную."""
        self.get_student(student_id)
        self.get_laboratory(laboratory_id)

        scores = (
            work.score
            for work in self.submissions
            if work.student_id == student_id
            and work.laboratory_id == laboratory_id
        )

        return max(scores, default=None)

    def average_score(self, student_id: str) -> float | None:
        """Возвращает средний балл по всем попыткам студента."""
        self.get_student(student_id)

        total = 0.0
        count = 0

        for work in self.submissions:
            if work.student_id == student_id:
                total += work.score
                count += 1

        if count == 0:
            return None

        return total / count

    def missing_labs(self, student_id: str) -> list[Laboratory]:
        """Возвращает список несданных лабораторных работ."""
        self.get_student(student_id)

        # Собираем идентификаторы принятых работ студента.
        accepted = set()

        for work in self.submissions:
            if work.student_id == student_id and work.status == "accepted":
                accepted.add(work.laboratory_id)

        # Выбираем работы, которые студент ещё не сдал.
        missing = []

        for lab in self.laboratories.values():
            if lab.laboratory_id not in accepted:
                missing.append(lab)

        return missing

    def get_submission(self, student_id: str, laboratory_id: str,
                       attempt: int) -> Submission:
        """Возвращает конкретную попытку сдачи."""
        for work in self.submissions:
            if (work.student_id == student_id
                    and work.laboratory_id == laboratory_id
                    and work.attempt == attempt):
                return work

        raise NotFoundError("Попытка не найдена")

    def accept_submission(self, student_id: str, laboratory_id: str,
                          attempt: int) -> None:
        """Принимает попытку сдачи."""
        work = self.get_submission(student_id, laboratory_id, attempt)
        work.status = "accepted"

    def reject_submission(self, student_id: str, laboratory_id: str,
                          attempt: int, reason: str) -> None:
        """Отклоняет попытку сдачи с указанием причины."""
        work = self.get_submission(student_id, laboratory_id, attempt)
        work.status = "rejected"
        work.comment = reason