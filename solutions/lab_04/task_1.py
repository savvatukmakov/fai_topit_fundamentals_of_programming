def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    lst = []
    it = iter(iterable)
    while True:
        try:
            value = (next(it))
            lst.append(value)
        except StopIteration:
            return lst

def my_enumerate(iterable, start=0):
    number = start
    for value in iterable:
        yield (number, value)
        number += 1

def my_zip(first, second):
    it1 = iter(first)
    it2 = iter(second)

    while True:
        try:
            value1 = next(it1)
            value2 = next(it2)
        except StopIteration:
            return

        yield (value1, value2)

if __name__ == "__main__":
    values = [10, 20, 30]
    iterator = iter(values)

    print(iterator is values)
    print(iter(iterator) is iterator)
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))
    #print(next(iterator)) - ошибка StopIteration
    print("Список:", consume([10, 20, 30]))
    print("Кортеж:", consume((10, 20, 30)))
    print("Строка:", consume("кот"))
    print("range:", consume(range(5)))

    it = iter([10, 20, 30])
    print("Взяли до вызова consume:", next(it))
    print("Частично использованный итератор:", consume(it))

    print("Список, первый обход:", consume(values))
    print("Список, второй обход:", consume(values))

    it = iter(values)
    print("Итератор, первый обход:", consume(it))
    print("Итератор, второй обход:", consume(it))

    print("Нумерация списка:", list(my_enumerate(values)))
    print("Нумерация строки с 1:", list(my_enumerate("кот", start=1)))

    print("Короче первый:", list(my_zip("ко", values)))
    print("Короче второй:", list(my_zip("кот", [10, 20])))

    squares = (n * n for n in values)
    print("Пары с генератором:", list(my_zip("кот", squares)))

    squares = (n * n for n in values)
    print("Нумерация генератора:", list(my_enumerate(squares)))

    from task_2 import StepRange

    numbers = StepRange(2, 11, 3)
    print("Нумерация StepRange:", list(my_enumerate(numbers)))
    print("Пары со StepRange:", list(my_zip(numbers, "кот")))



