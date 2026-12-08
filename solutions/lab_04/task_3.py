from collections import deque
from collections.abc import Iterable, Iterator
import tracemalloc


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Пропускает пустые строки и выдаёт числа по одному."""
    for line in lines:
        line = line.strip()
        if line:
            yield float(line)


def filter_range(
    values: Iterable[float], minimum: float, maximum: float
) -> Iterator[float]:
    """Выдаёт значения от minimum до maximum включительно."""
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    """Выдаёт среднее по каждому полному окну."""
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")

    window = deque(maxlen=window_size)

    for value in values:
        window.append(value)
        if len(window) == window_size:
            yield sum(window) / window_size

def take(n: int, iterable: Iterable) -> Iterator:
    """Выдаёт до n первых элементов источника."""
    it = iter(iterable)
    for _ in range(n):
        try:
            value = next(it)
        except StopIteration:
            return None
        yield value

def drop(n: int, iterable: Iterable) -> Iterator:
    """Пропускает первые n элементов и выдаёт остальные."""
    it = iter(iterable)

    for _ in range(n):
        try:
            next(it)
        except StopIteration:
            return

    for value in it:
        yield value

def batch(iterable: Iterable, size: int) -> Iterator[list]:
    """Собирает элементы в группы по size штук."""
    if size <= 0:
        raise ValueError("Размер группы должен быть положительным")

    group = []
    for value in iterable:
        group.append(value)
        if len(group) == size:
            yield group
            group = []

    if group:
        yield group

if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    measurements = read_measurements(raw_lines)
    print("Первое число:", next(measurements))
    print("Второе число:", next(measurements))

    measurements = read_measurements(raw_lines)
    filtered = filter_range(measurements, 10.0, 13.0)
    print("После фильтрации:", list(filtered))

    measurements = read_measurements(raw_lines)
    filtered = filter_range(measurements, 10.0, 13.0)
    averages = moving_average(filtered, 2)

    print("Первое среднее:", next(averages))
    print("Второе среднее:", next(averages))
    print("Остальные:", list(averages))
    print("Повторный обход:", list(averages))

    measurements = read_measurements(raw_lines)
    filtered = filter_range(measurements, 10.0, 13.0)
    averages = moving_average(filtered, 2)
    print("Новый конвейер:", list(averages))

    even_squares = [n * n for n in range(1, 21) if n % 2 == 0]
    lengths = {len(line) for line in raw_lines if line}
    squares = {n: n * n for n in range(1, 11)}
    total = sum(n * n for n in range(100_000))

    print("Квадраты чётных чисел:", even_squares)
    print("Длины непустых строк:", sorted(lengths))
    print("Числа и их квадраты:", squares)
    print("Сумма квадратов:", total)

    measurements = read_measurements(raw_lines)
    print("Взяли два числа:", list(take(2, measurements)))
    print("Следующее число в источнике:", next(measurements))

    measurements = read_measurements(raw_lines)
    print("После пропуска двух чисел:", list(drop(2, measurements)))

    measurements = read_measurements(raw_lines)
    remaining = drop(1, measurements)
    selected = take(5, remaining)
    print("Группы по два:", list(batch(selected, 2)))

    lines = [str(n) for n in range(100_000)]

    tracemalloc.start()
    measurements = read_measurements(lines)
    filtered = filter_range(measurements, 0, 99_999)
    lazy_total = sum(moving_average(filtered, 2))
    _, lazy_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    numbers_list = list(read_measurements(lines))
    filtered_list = list(filter_range(numbers_list, 0, 99_999))
    averages_list = list(moving_average(filtered_list, 2))
    list_total = sum(averages_list)
    _, list_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("Суммы совпали:", lazy_total == list_total)
    print("Пик памяти, генераторы:", round(lazy_peak / 1024, 2), "КБ")
    print("Пик памяти, списки:", round(list_peak / 1024, 2), "КБ")

    try:
        next(moving_average([10.0, 12.5], 0))
    except ValueError as error:
        print("Нулевой размер окна:", error)