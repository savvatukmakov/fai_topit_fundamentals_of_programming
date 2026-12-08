class StepRangeIterator:
    """Выдаёт числа диапазона по одному."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        self.current = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> "StepRangeIterator":
        """Возвращает этот же итератор."""
        return self

    def __next__(self) -> int:
        """Выдаёт текущее число и сдвигается на один шаг."""
        if self.step > 0 and self.current >= self.stop:
            raise StopIteration
        if self.step < 0 and self.current <= self.stop:
            raise StopIteration

        value = self.current
        self.current += self.step
        return value


class StepRange:
    """Хранит начало, границу и шаг целочисленного диапазона."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        if step == 0:
            raise ValueError("Шаг не может быть нулём")

        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Создаёт новый итератор с начала диапазона."""
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        """Возвращает количество чисел в диапазоне."""
        if self.step > 0:
            distance = self.stop - self.start
        else:
            distance = self.start - self.stop

        if distance <= 0:
            return 0

        return 1 + (distance - 1) // abs(self.step)

    def __contains__(self, value: object) -> bool:
        """Проверяет принадлежность целого числа без перебора диапазона."""
        if not isinstance(value, int):
            return False

        if self.step > 0:
            in_bounds = self.start <= value < self.stop
        else:
            in_bounds = self.stop < value <= self.start

        return in_bounds and (value - self.start) % self.step == 0

    def __repr__(self) -> str:
        """Возвращает строку с параметрами диапазона."""
        return f"StepRange({self.start}, {self.stop}, {self.step})"


if __name__ == "__main__":
    numbers = StepRange(2, 11, 3)
    it1 = iter(numbers)
    it2 = iter(numbers)

    print("Начало:", it1.current, it2.current)
    print("next(it1):", next(it1), "| Дальше:", it1.current, it2.current)
    print("next(it2):", next(it2), "| Дальше:", it1.current, it2.current)
    print("next(it1):", next(it1), "| Дальше:", it1.current, it2.current)

    print("Положительный шаг:", list(StepRange(0, 5, 1)))
    print("Отрицательный шаг:", list(StepRange(5, 0, -1)))
    print("Равные границы:", list(StepRange(0, 0, 1)))
    print("Шаг от границы:", list(StepRange(0, 5, -1)))

    try:
        StepRange(0, 5, 0)
    except ValueError as error:
        print("Нулевой шаг:", error)

    print("Длина от 2 до 11:", len(numbers))
    print("Длина от 10 до 1:", len(StepRange(10, 1, -4)))
    print("Длина пустого диапазона:", len(StepRange(0, 5, -1)))

    print("5 входит:", 5 in numbers)
    print("6 входит:", 6 in numbers)
    print("11 входит:", 11 in numbers)
    print("2 входит при шаге -4:", 2 in StepRange(10, 1, -4))

    big_range = StepRange(0, 100000, 1)
    target = 99999

    print("Через in:", target in big_range)

    checked = 0
    found = False
    for value in big_range:
        checked += 1
        if value == target:
            found = True
            break

    print("При переборе:", found)
    print("Проверили элементов:", checked)

    print("Представление диапазона:", repr(numbers))
