from collections.abc import Callable, Generator, Iterable
from itertools import product
from time import perf_counter


def read_file(filename: str) -> str:
    with open(filename, "r") as f:
        return f.read()


def parse(file_contents: str) -> tuple[Callable[[int], int], ...]:
    return tuple(get_button_func(btn) for btn in file_contents.strip().split(" "))


def get_button_func(button: str) -> Callable[[int], int]:
    if button == "[oct]":
        return lambda n: int(oct(n)[2:])
    elif button == "[bksp]":
        return lambda n: 0 if len(str(n)) == 1 else int(str(n)[:-1])
    elif button.startswith("[*"):
        return lambda n: n * int(button[2:-1])
    elif button.startswith("[/"):
        return lambda n: n // int(button[2:-1])
    elif "->" in button:
        if len(button) != 6:
            raise ValueError(f"button {button} has multi-digit numbers.")
        return lambda n: int(str(n).replace(button[1], button[4]))
    else:
        return lambda n: int(button[1:-1]) if n == 0 else int(str(n) + button[1:-1])


def apply_buttons(
    buttons: tuple[Callable[[int], int], ...], start_value: int = 0
) -> int:
    n = start_value
    for button in buttons:
        n = button(n)
    return n


def product_repeats[T](
    iterable: Iterable[T], repeats: Iterable[int]
) -> Generator[tuple[T, ...]]:
    return (t for repeat in repeats for t in product(iterable, repeat=repeat))


def part_one(buttons: tuple[Callable[[int], int], ...]) -> int:
    reachable = set()
    for button_set in product_repeats(buttons, range(1, 4)):
        reachable.add(apply_buttons(button_set))

    return sum(reachable)


def limit_to_four_digits(n: int, button: Callable[[int], int]) -> int:
    res = button(n)
    if len(str(res)) > 4:
        return n
    return res


def part_two(buttons: tuple[Callable[[int], int], ...]) -> int:
    reachable = frozenset([0])
    # track the previous length of the set.
    # if no new items are added in the next iteration, we are done.
    prev_len = 0
    while prev_len < len(reachable):
        prev_len = len(reachable)
        new_items = set()
        for n in reachable:
            for button in buttons:
                new_items.add(limit_to_four_digits(n, button))
        reachable = reachable.union(new_items)

    return sum(reachable)


if __name__ == "__main__":
    t0 = perf_counter()
    example_input = parse(read_file("example.txt"))
    actual_input = parse(read_file("input.txt"))
    print("Part one:")
    print("  Example input:", part_one(example_input))
    print("  Actual input:", part_one(actual_input))
    print("\nPart two:")
    print("  Example input:", part_two(example_input))
    print("  Actual input:", part_two(actual_input))
    t1 = perf_counter()

    print(f"\ntotal time: {int((t1 - t0) * 1000)}ms")
