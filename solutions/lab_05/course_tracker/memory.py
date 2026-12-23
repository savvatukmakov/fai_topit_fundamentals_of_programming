import sys
import tracemalloc

from course_tracker.services import Course


def show_memory(course: Course) -> None:
    """Выводит количество объектов и потребление памяти."""

    # Определяем количество основных объектов.
    print("Студентов:", len(course.students))
    print("Лабораторных работ:", len(course.laboratories))
    print("Попыток сдачи:", len(course.submissions))

    # Измеряем размеры внешних коллекций.
    print("Словарь студентов:", sys.getsizeof(course.students), "байт")
    print("Словарь работ:", sys.getsizeof(course.laboratories), "байт")
    print("Список попыток:", sys.getsizeof(course.submissions), "байт")

    # Получаем текущую и пиковую память.
    current, peak = tracemalloc.get_traced_memory()

    print(f"Текущая память: {current / 1024:.2f} КБ")
    print(f"Пиковая память: {peak / 1024:.2f} КБ")

def report_rows(course: Course):
    """Формирует строки отчёта по одной."""
    for _ in range(10000):
        for work in course.submissions:
            yield f"{work.student_id} {work.laboratory_id} {work.score}"


def memory_profile(course: Course) -> None:
    """Сравнивает потребление памяти списка и генератора."""

    # Измеряем память при создании списка.
    tracemalloc.reset_peak()
    start = tracemalloc.get_traced_memory()[0]

    rows = list(report_rows(course))
    list_count = len(rows)

    list_peak = tracemalloc.get_traced_memory()[1] - start

    # Освобождаем список перед следующим измерением.
    del rows

    # Измеряем память при обработке генератора.
    tracemalloc.reset_peak()
    start = tracemalloc.get_traced_memory()[0]

    generator_count = sum(1 for row in report_rows(course))

    generator_peak = tracemalloc.get_traced_memory()[1] - start

    print("Количество строк:", list_count)
    print("Количество строк совпало:", list_count == generator_count)
    print(f"Пик памяти списка: {list_peak / 1024:.2f} КБ")
    print(f"Пик памяти генератора: {generator_peak / 1024:.2f} КБ")