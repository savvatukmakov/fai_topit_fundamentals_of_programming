from collections.abc import Iterator

from course_tracker.exceptions import DuplicateError, NotFoundError, ValidationError
from course_tracker.models import Student, Laboratory, Submission


class Course:
    """Управляет студентами, лабораторными работами и попытками сдачи."""

    def __init__(self) -> None:
        self.students: dict[str, Student] = {}
        self.laboratories: dict[str, Laboratory] = {}
        self.submissions: list[Submission] = []

    def __len__(self) -> int:
        """Возвращает количество студентов на курсе."""
        return len(self.students)

    def __contains__(self, student_id: str) -> bool:
        """Проверяет наличие студента на курсе."""
        return student_id in self.students

    def __iter__(self) -> Iterator[Student]:
        """Возвращает итератор по студентам курса."""
        return iter(self.students.values())

    def history(self, student_id: str) -> Iterator[Submission]:
        """Возвращает историю попыток студента."""
        self.get_student(student_id)

        for work in self.submissions:
            if work.student_id == student_id:
                yield work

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

        if not student.active:
            raise ValidationError("Студент уже деактивирован")

        student.active = False

    def activate_student(self, student_id: str) -> None:
        """Активирует студента."""
        student = self.get_student(student_id)

        if student.active:
            raise ValidationError("Студент уже активен")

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

    def search_laboratories(self, query: str) -> list[Laboratory]:
        """Ищет лабораторные работы по названию, описанию и тегам."""
        query = query.lower()
        result = []

        for lab in self.laboratories.values():
            if (query in lab.title.lower()
                    or query in lab.description.lower()
                    or any(query in tag for tag in lab.tags)):
                result.append(lab)

        return result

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

    def student_progress(self, student_id: str) -> tuple[int, int]:
        """Возвращает количество выполненных и всех работ."""
        total = len(self.laboratories)
        missing = len(self.missing_labs(student_id))
        completed = total - missing

        return completed, total

    def top_students(self, limit: int = 5) -> list[tuple[Student, float]]:
        """Возвращает рейтинг студентов с учётом одинаковых результатов."""
        if limit <= 0:
            raise ValidationError("Количество студентов должно быть положительным")

        rating = []

        # Собираем студентов, у которых есть результаты.
        for student in self.students.values():
            average = self.average_score(student.student_id)

            if average is not None:
                rating.append((student, average))

        # Сортируем по убыванию среднего балла.
        rating.sort(key=lambda pair: pair[1], reverse=True)

        if len(rating) <= limit:
            return rating

        # Учитываем студентов с одинаковым результатом на границе рейтинга.
        threshold = rating[limit - 1][1]

        return [pair for pair in rating if pair[1] >= threshold]

    def score_distribution(self, laboratory_id: str) -> dict[str, int]:
        """Возвращает распределение результатов по диапазонам."""
        lab = self.get_laboratory(laboratory_id)

        distribution = {
            "0–49%": 0,
            "50–69%": 0,
            "70–89%": 0,
            "90–100%": 0
        }

        for work in self.submissions:
            if work.laboratory_id != laboratory_id:
                continue

            percent = work.score / lab.max_score * 100

            if percent < 50:
                distribution["0–49%"] += 1
            elif percent < 70:
                distribution["50–69%"] += 1
            elif percent < 90:
                distribution["70–89%"] += 1
            else:
                distribution["90–100%"] += 1

        return distribution

    def laboratory_stats(self, laboratory_id: str) -> dict:
        """Возвращает статистику по лабораторной работе."""
        self.get_laboratory(laboratory_id)

        scores = [
            work.score for work in self.submissions
            if work.laboratory_id == laboratory_id
        ]

        if scores:
            best = max(scores)
            average = sum(scores) / len(scores)
        else:
            best = None
            average = None

        return {
            "attempts": len(scores),
            "best": best,
            "average": average,
            "distribution": self.score_distribution(laboratory_id)
        }

    def group_stats(self) -> list[dict]:
        """Возвращает статистику студентов курса."""
        result = []

        for student in self.list_students("group"):
            completed, total = self.student_progress(student.student_id)

            result.append({
                "name": student.full_name,
                "group": student.group,
                "average": self.average_score(student.student_id),
                "completed": completed,
                "total": total
            })

        return result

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