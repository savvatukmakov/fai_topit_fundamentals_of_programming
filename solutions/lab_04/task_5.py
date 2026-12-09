from abc import ABC, abstractmethod
from datetime import datetime
from collections.abc import Callable, Iterable, Iterator
from task_4 import Student, Submission


class CourseEvent(ABC):
    """Общая основа для событий курса."""

    def __init__(self) -> None:
        self.created_at = datetime.now()

    @property
    @abstractmethod
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        raise NotImplementedError

    @abstractmethod
    def describe(self) -> str:
        """Возвращает описание события."""
        raise NotImplementedError


class SubmissionEvent(CourseEvent):
    """Событие сдачи лабораторной работы."""

    def __init__(self, submission: Submission) -> None:
        super().__init__()
        self.submission = submission

    @property
    def student_id(self) -> str:
        """Берёт идентификатор студента из работы."""
        return self.submission.student_id

    def describe(self) -> str:
        """Описывает попытку сдачи."""
        work = self.submission
        return (
            f"{self.student_id}: сдача {work.laboratory_id}, "
            f"попытка {work.attempt}, балл {work.score}"
        )


class AttendanceEvent(CourseEvent):
    """Посещение занятия студентом."""

    def __init__(self, student_id: str, lesson: str) -> None:
        super().__init__()
        self._student_id = student_id
        self.lesson = lesson

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self._student_id

    def describe(self) -> str:
        """Возвращает описание посещённого занятия."""
        return f"{self.student_id}: посещение занятия «{self.lesson}»"

class CommentEvent(CourseEvent):
    """Текстовый комментарий студента."""

    def __init__(self, student_id: str, text: str) -> None:
        super().__init__()
        self._student_id = student_id
        self.text = text

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор автора комментария."""
        return self._student_id

    def describe(self) -> str:
        """Возвращает идентификатор автора и текст комментария."""
        return f"{self.student_id}: комментарий: {self.text}"

class DeadlineEvent(CourseEvent):
    """Срок сдачи лабораторной работы для студента."""

    def __init__(self, student_id: str, laboratory_id: str, deadline: str) -> None:
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.deadline = deadline

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self._student_id

    def describe(self) -> str:
        """Возвращает номер лабораторной и срок её сдачи."""
        return f"{self.student_id}: срок сдачи {self.laboratory_id} — {self.deadline}"

class CourseJournal:
    """Хранит события курса в порядке добавления."""

    def __init__(self) -> None:
        self._events: list[CourseEvent] = []

    def add_event(self, event: CourseEvent) -> None:
        """Добавляет событие в конец журнала."""
        self._events.append(event)

    def __len__(self) -> int:
        """Возвращает количество событий."""
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        """Возвращает итератор по событиям в порядке добавления."""
        return iter(self._events)

    def __getitem__(self, index: int | slice) -> CourseEvent | list[CourseEvent]:
        """Возвращает одно событие по индексу или список событий по срезу."""
        return self._events[index]

    def __str__(self) -> str:
        """Возвращает краткое описание журнала."""
        return f"Журнал курса, событий: {len(self)}"

    def __repr__(self) -> str:
        """Показывает типы событий журнала в порядке добавления."""
        event_types = [type(event).__name__ for event in self._events]
        return f"CourseJournal(event_types={event_types!r})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Выдаёт по одному события указанного студента."""
        for event in self._events:
            if event.student_id == student_id:
                # Нашли событие нужного студента.
                yield event

    def events_by_type(self, event_type: type[CourseEvent]) -> Iterator[CourseEvent]:
        """Выдаёт по одному события указанного типа."""
        for event in self._events:
            if isinstance(event, event_type):
                # Текущее событие относится к нужному типу.
                yield event

    def summary(self) -> dict[str, int]:
        """Возвращает количество событий каждого типа."""
        counts = {}
        for event in self._events:
            name = type(event).__name__
            counts[name] = counts.get(name, 0) + 1
        return counts

class ScoreView:
    """Позволяет повторно обходить баллы за сдачи из журнала."""

    def __init__(self, journal: CourseJournal) -> None:
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        """Выдаёт баллы за сдачи в порядке добавления событий."""
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                # У события сдачи берём балл из самой работы.
                yield event.submission.score

class FilteredJournalView:
    """Позволяет повторно обходить события журнала, подходящие под условие."""

    def __init__(
        self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]
    ) -> None:
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        """Выдаёт по одному события, для которых условие истинно."""
        for event in self._journal:
            if self._predicate(event):
                # Событие прошло проверку — передаём его в обход.
                yield event


def is_submission(event: CourseEvent) -> bool:
    """Проверяет, является ли событие сдачей работы."""
    return isinstance(event, SubmissionEvent)

def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Формирует временную шкалу, вызывая describe() у каждого события."""
    descriptions = []
    for event in events:
        descriptions.append(event.describe())
    return "\n".join(descriptions)

if __name__ == "__main__":
    # Создаём работу и записываем событие её сдачи.
    work = Submission("s1", "lab_04", 1, 85.0)
    event = SubmissionEvent(work)

    # Проверяем, откуда событие берёт данные для описания.
    print("Та же работа:", event.submission is work)
    print("Студент:", event.student_id)
    print("Описание:", event.describe())

    print("Событие курса:", isinstance(event, CourseEvent))
    print("Время создания:", event.created_at)

    comment = CommentEvent("s1", "Исправил вторую попытку")
    print("Автор комментария:", comment.student_id)
    print("Описание комментария:", comment.describe())

    # Добавляем посещение и проверяем все три вида событий в одной ленте.
    attendance = AttendanceEvent("s2", "Основы программирования")

    # Добавляем в журнал три уже созданных события.
    journal = CourseJournal()
    journal.add_event(event)
    journal.add_event(comment)
    journal.add_event(attendance)

    # Проверяем количество событий и порядок их вывода.
    print("Событий в журнале:", len(journal))
    print("Лента журнала:")
    print(render_timeline(journal))

    print("Событие с индексом 1:", journal[1].describe())

    print("Первые два события:")
    print(render_timeline(journal[:2]))

    print("Журнал:", journal)
    print("Для отладки:", repr(journal))

    print("События студента s1:")
    print(render_timeline(journal.events_for_student("s1")))

    print("Посещения занятий:")
    print(render_timeline(journal.events_by_type(AttendanceEvent)))

    counts = journal.summary()
    print("Событий по типам:", counts)

    # Меняем полученный словарь и заново запрашиваем сводку.
    counts["AttendanceEvent"] = 100
    print("После изменения словаря:", journal.summary())

    # Добавляем вторую попытку того же студента по той же лабораторной.
    second_work = Submission("s1", "lab_04", 2, 95.0)
    journal.add_event(SubmissionEvent(second_work))

    # Дважды обходим один и тот же объект, затем считаем сумму баллов.
    scores = ScoreView(journal)
    print("Баллы, первый обход:", list(scores))
    print("Баллы, второй обход:", list(scores))
    print("Сумма баллов:", sum(scores))

    # Добавляем срок сдачи и выводим обновлённую ленту журнала.
    deadline_event = DeadlineEvent("s3", "lab_04", "15.12.2026")
    journal.add_event(deadline_event)

    print("Лента после добавления срока:")
    print(render_timeline(journal))

    # Передаём правило отбора и дважды обходим одно представление.
    submissions = FilteredJournalView(journal, is_submission)

    print("Сдачи, первый обход:")
    print(render_timeline(submissions))
    print("Сдачи, второй обход:")
    print(render_timeline(submissions))

    # Выбираем все события студента s1.
    student_events = FilteredJournalView(journal, lambda event: event.student_id == "s1")

    print("События s1 через lambda:")
    print(render_timeline(student_events))

    # Создаём трёх студентов с теми же идентификаторами, что и в журнале.
    anna = Student("s1", "Анна")
    boris = Student("s2", "Борис Иванов")
    vera = Student("s3", "Вера")

    # Дополняем журнал до десяти событий.
    journal.add_event(AttendanceEvent(anna.student_id, "Основы программирования"))
    journal.add_event(CommentEvent(boris.student_id, "Проверил пример для s1"))
    journal.add_event(SubmissionEvent(Submission(vera.student_id, "lab_04", 1, 80.0)))
    journal.add_event(AttendanceEvent(vera.student_id, "Основы программирования"))
    journal.add_event(CommentEvent(vera.student_id, "Отправила работу"))

    print("Студенты:", [anna.name, boris.name, vera.name])
    print("Всего событий:", len(journal))
    print("Сводка:", journal.summary())
    print("События s1 в полном журнале:")
    print(render_timeline(student_events))
