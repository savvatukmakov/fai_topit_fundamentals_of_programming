import shlex
from pathlib import Path

from course_tracker.exceptions import CourseTrackerError
from course_tracker.services import Course
from course_tracker.storage import load_course, save_course

from copy import deepcopy

from course_tracker.history import History, transaction
from course_tracker.models import Student, Laboratory

from datetime import date

from course_tracker.logger import setup_logging, log_command

from course_tracker.csv_io import import_csv, export_csv

import tracemalloc

from course_tracker.memory import show_memory, memory_profile

DATA_PATH = Path("data/course.json")


def show_help() -> None:
    """Выводит доступные команды и примеры их использования."""
    print("""
ОСНОВНЫЕ КОМАНДЫ
help — показать справку
save — сохранить состояние
exit — сохранить данные и выйти

СТУДЕНТЫ
student add s001 "Анна Смирнова" P3120
student list
student list name
student list group
student list id
student show s001
student deactivate s001
student activate s001
student search смир

ЛАБОРАТОРНЫЕ РАБОТЫ
lab add lab_01 "Типы данных" 100 2026-10-15 python,types
lab list
lab show lab_01
lab search python

ПОПЫТКИ СДАЧИ
submit s001 lab_01 85 "Первая попытка"
submission accept s001 lab_01 1
submission reject s001 lab_01 1 "Есть ошибки"
history s001

ОТЧЁТЫ
report student s001
report group
report lab lab_01
report missing
top 5

ИМПОРТ И ЭКСПОРТ
import students data/students.csv
import submissions data/submissions.csv
export json exports/report.json
export csv exports/report.csv

УПРАВЛЕНИЕ СОСТОЯНИЕМ
snapshot create — создать снимок
snapshot restore — восстановить снимок
undo — отменить последнее изменение

АНАЛИЗ ПАМЯТИ
memory — показать потребление памяти
memory profile — сравнить список и генератор
""")

@log_command
def execute_command(course: Course, history: History,
                    command: list[str]) -> bool:
    """Выполняет команду пользователя."""
    match command:
        case ["help"]:
            show_help()

        case ["student", "add", student_id, full_name, group]:
            previous = deepcopy(course)
            course.add_student(Student(student_id, full_name, group))
            history.previous = previous
            print(f"Студент {student_id} добавлен.")

        case ["student", "show", student_id]:
            student = course.get_student(student_id)
            print("Имя:", student.full_name)
            print("Группа:", student.group)
            print("Активен:", student.active)

        case ["student", "list"] | ["student", "list", _]:
            sort_by = command[2] if len(command) == 3 else "name"

            for student in course.list_students(sort_by):
                print(student.student_id, student.full_name, student.group)

        case ["student", "search", query]:
            students = course.search_students(query)

            if not students:
                print("Студенты не найдены.")

            for student in students:
                print(student.student_id, student.full_name, student.group)

        case ["student", "deactivate", student_id]:
            previous = deepcopy(course)
            course.deactivate_student(student_id)
            history.previous = previous
            print("Студент деактивирован.")

        case ["student", "activate", student_id]:
            previous = deepcopy(course)
            course.activate_student(student_id)
            history.previous = previous
            print("Студент активирован.")

        # Управление лабораторными работами.
        case ["lab", "add", lab_id, title, max_score, deadline, tags]:
            lab = Laboratory(
                laboratory_id=lab_id,
                title=title,
                max_score=float(max_score),
                deadline=date.fromisoformat(deadline),
                tags=set(tags.split(","))
            )

            previous = deepcopy(course)
            course.add_laboratory(lab)
            history.previous = previous
            print(f"Лабораторная работа {lab_id} добавлена.")

        case ["lab", "list"]:
            for lab in course.laboratories.values():
                print(lab.laboratory_id, lab.title, lab.max_score, lab.deadline)

        case ["lab", "show", lab_id]:
            lab = course.get_laboratory(lab_id)
            print("Название:", lab.title)
            print("Описание:", lab.description)
            print("Максимальный балл:", lab.max_score)
            print("Срок сдачи:", lab.deadline)
            print("Теги:", ", ".join(sorted(lab.tags)))

        case ["lab", "search", query]:
            laboratories = course.search_laboratories(query)

            if not laboratories:
                print("Лабораторные работы не найдены.")

            for lab in laboratories:
                print(lab.laboratory_id, lab.title)

        # Регистрация попыток сдачи.
        case ["submit", student_id, lab_id, score, *comments] if len(comments) <= 1:
            comment = comments[0] if comments else ""

            previous = deepcopy(course)
            work = course.submit(student_id, lab_id, float(score), comment)
            history.previous = previous
            print(f"Сохранена попытка № {work.attempt}.")

        case ["submission", "accept", student_id, lab_id, attempt]:
            previous = deepcopy(course)
            course.accept_submission(student_id, lab_id, int(attempt))
            history.previous = previous
            print("Попытка принята.")

        case ["submission", "reject", student_id, lab_id, attempt, reason]:
            previous = deepcopy(course)
            course.reject_submission(student_id, lab_id, int(attempt), reason)
            history.previous = previous
            print("Попытка отклонена.")

        case ["history", student_id]:
            for work in course.history(student_id):
                print(
                    work.laboratory_id,
                    "Попытка:", work.attempt,
                    "Балл:", work.score,
                    "Статус:", work.status,
                    "Комментарий:", work.comment
                )

        # Формирование отчётов.
        case ["report", "student", student_id]:
            student = course.get_student(student_id)
            completed, total = course.student_progress(student_id)
            average = course.average_score(student_id)
            attempts = list(course.history(student_id))

            print(student.full_name)
            print("Количество попыток:", len(attempts))
            print(f"Выполнено работ: {completed}/{total}")

            if average is not None:
                print(f"Средний балл: {average:.2f}")

            for lab in course.laboratories.values():
                best = course.best_score(student_id, lab.laboratory_id)

                if best is not None:
                    print(f"{lab.title}: {best:.2f}/{lab.max_score}")

        case ["report", "group"]:
            for item in course.group_stats():
                average = item["average"]

                if average is None:
                    score = "Нет попыток"
                else:
                    score = f"{average:.2f}"

                print(
                    item["name"],
                    item["group"],
                    "Средний балл:", score,
                    f"Выполнено: {item['completed']}/{item['total']}"
                )

        case ["report", "lab", lab_id]:
            stats = course.laboratory_stats(lab_id)

            print("Количество попыток:", stats["attempts"])

            if stats["best"] is not None:
                print("Лучший балл:", stats["best"])
                print(f"Средний балл: {stats['average']:.2f}")

            print("Распределение результатов:")

            for interval, count in stats["distribution"].items():
                print(interval, count)

        case ["report", "missing"]:
            for student in course:
                missing = course.missing_labs(student.student_id)

                if missing:
                    titles = [lab.title for lab in missing]
                    print(student.full_name, "—", ", ".join(titles))
                else:
                    print(student.full_name, "— все работы сданы")

        case ["top", limit]:
            rating = course.top_students(int(limit))

            for student, average in rating:
                print(f"{student.full_name}: {average:.2f}")

        # Импорт данных из CSV.
        case["import", data_type, filename]:
            previous = deepcopy(course)

            # При ошибке чтения файла восстанавливаем состояние курса.
            with transaction(course):
                accepted, errors = import_csv(course, Path(filename), data_type)

            if accepted > 0:
                history.previous = previous

            print("Принято записей:", accepted)
            print("Отклонено записей:", len(errors))

            for error in errors:
                print(error)

        # Экспорт данных в JSON и CSV.
        case["export", "json", filename]:
            save_course(course, Path(filename))
            print("Данные экспортированы в JSON.")

        case["export", "csv", filename]:
            export_csv(course, Path(filename))
            print("Данные экспортированы в CSV.")

        case ["snapshot", "create"]:
            history.create_snapshot(course)
            print("Снимок создан.")

        case ["snapshot", "restore"]:
            restored = history.restore_snapshot()
            history.save_previous(course)
            course.students = restored.students
            course.laboratories = restored.laboratories
            course.submissions = restored.submissions
            print("Снимок восстановлен.")

        case ["undo"]:
            restored = history.undo()
            course.students = restored.students
            course.laboratories = restored.laboratories
            course.submissions = restored.submissions
            print("Последнее изменение отменено.")

        # Анализ потребления памяти.
        case["memory"]:
            show_memory(course)

        case ["memory", "profile"]:
            memory_profile(course)

        case ["save"]:
            save_course(course, DATA_PATH)
            print("Данные сохранены.")

        case ["exit"]:
            save_course(course, DATA_PATH)
            print("Работа завершена.")
            return False

        case _:
            print("Неизвестная команда. Введите help.")

    return True


def main() -> None:
    """Запускает интерактивный цикл приложения."""
    tracemalloc.start()
    setup_logging()
    print("CourseTracker 1.0")
    print("Введите help для просмотра команд.")

    # Загружаем сохранённое состояние.
    try:
        course = load_course(DATA_PATH)
    except CourseTrackerError as error:
        print("Ошибка:", error)
        return

    history = History()

    while True:
        try:
            # Получаем и разбираем команду.
            line = input("course-tracker> ")
            command = shlex.split(line)

            if not command:
                continue

            # Завершаем цикл при получении команды exit.
            if not execute_command(course, history, command):
                break

        except (CourseTrackerError, ValueError) as error:
            print("Ошибка:", error)