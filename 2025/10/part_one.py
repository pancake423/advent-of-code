from time import perf_counter


def parse_machine(line: str):
    segments = line.split(" ")
    goal_lights = goal_as_binary(segments[0][1:-1])
    buttons = tuple(button_as_binary(s) for s in segments[1:-1])
    joltage = tuple(int(n) for n in segments[-1][1:-1].split(","))

    return goal_lights, buttons, joltage


def goal_as_binary(goal_lights: str) -> int:
    bit_mask = 0
    for i, c in enumerate(goal_lights):
        if c == ".":
            continue
        bit_mask += 1 << i

    return bit_mask


def button_as_binary(button: str) -> int:
    bit_mask = 0
    for i in [int(n) for n in button[1:-1].split(",")]:
        bit_mask += 1 << i

    return bit_mask


def parse_input(filename: str):
    with open(filename, "r") as f:
        return [parse_machine(line) for line in f.read().split("\n")[:-1]]


# a note about how bit masks are displayed:
# index 0 of the light diagram is the least significant bit (makes calculations simpler),
# meaning you have to read the bitmasks right-to-left.
def print_machine(machine: tuple[int, tuple[int, ...], tuple[int, ...]]):
    print(
        f"[{bin(machine[0])}] {' '.join(bin(b) for b in machine[1])} {{{machine[2]}}}"
    )


def fewest_presses(machine: tuple[int, tuple[int, ...], tuple[int, ...]]) -> int:
    goal_state = machine[0]
    buttons = machine[1]

    press_combinations = all_subsets(buttons)
    min_button_presses = len(buttons)
    for combo in press_combinations:
        res = 0
        for press in combo:
            res ^= press

        if res == goal_state and len(combo) < min_button_presses:
            min_button_presses = len(combo)

    # print_machine(machine)
    # print(min_button_presses)
    return min_button_presses


def all_subsets(s: tuple) -> list[tuple]:
    return [
        tuple(
            filter(
                lambda x: x != None,
                [s[i] if (n >> i) % 2 == 1 else None for i in range(len(s))],
            )
        )
        for n in range(2 ** len(s))
    ]


def part_one(filename: str) -> int:
    return sum(fewest_presses(m) for m in parse_input(filename))


start = perf_counter()
print("Part one:")
print("Example input:", part_one("example.txt"))
print("Actual input:", part_one("input.txt"))

# print("Part two:")
# print("Example input:", part_two("example.txt"))
# print("Actual input:", part_two("input.txt"))
end = perf_counter()

print(f"\nTotal runtime: {end - start:.3f}s")
