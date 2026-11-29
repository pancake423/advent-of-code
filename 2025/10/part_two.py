def parse_machine(line: str):
    segments = line.split(" ")
    buttons = tuple(tuple(int(n) for n in s[1:-1].split(",")) for s in segments[1:-1])
    joltage = tuple(int(n) for n in segments[-1][1:-1].split(","))

    return buttons, joltage


def parse_input(filename: str):
    with open(filename, "r") as f:
        return [parse_machine(line) for line in f.read().split("\n")[:-1]]


def min_presses_guess_and_check(
    machine: tuple[tuple[tuple[int, ...], ...], tuple[int, ...]],
) -> int:
    buttons, goals = machine

    # one heuristic that might help: buttons with more digits get us towards our goal faster,
    # so we should try pressing those first.
    buttons = sorted(buttons, key=len, reverse=True)
    button_deltas = [[1 if i in b else 0 for i in range(len(goals))] for b in buttons]

    max_presses_per_button = [min(goals[i] for i in b) for b in buttons]

    print(f"solving machine {machine}")
    for n in range(max(goals), sum(goals) + 1):
        print(f"looking for solutions of length {n}")
        # we have n total presses to allocate across every button.
        if min_presses_recursive(n, [0 for _ in buttons], 0, button_deltas, goals, max_presses_per_button):
            return n

    return 0


def min_presses_recursive(n, presses, i, button_deltas, goal, max_presses_per_button):
    if i == len(presses) - 1:
        presses[i] = n
        return check_solution(presses, button_deltas, goal)
    for j in reversed(range(min(n, max_presses_per_button[i]) + 1)):
        if min_presses_recursive(
            n - j,
            [j if k == i else presses[k] for k in range(len(presses))],
            i + 1,
            button_deltas,
            goal,
            max_presses_per_button
        ):
            return True

    return False


def check_solution(presses, deltas, goal):
    state = [0 for _ in goal]
    for i, n in enumerate(presses):
        state = press_button(state, deltas[i], n)

    return solved_state(state, goal)


def press_button(state, button_delta, n=1):
    return [state[i] + button_delta[i] * n for i in range(len(state))]


def legal_state(state, goal):
    return False not in [state[i] <= goal[i] for i in range(len(goal))]


def solved_state(state, goal):
    return False not in [state[i] == goal[i] for i in range(len(goal))]


machines = parse_input("input.txt")
machines = sorted(machines, key=lambda m: len(m[1]) * 1000 + max(m[1]))
lower_bound = sum(max(m[1]) for m in machines)
upper_bound = sum(n for m in machines for n in m[1])
print(f"answer is between {lower_bound} and {upper_bound}")
total = 0
for i, machine in enumerate(machines):
    # we can think of this problem as minimizing the coefficients of a system of linear
    # equations with infinite solutions. Only problem is I have no idea how to do that.
    # instead, I'll just brute force it and see how horrible that is :)
    #
    # spoiler alert: it was horrible
    min_presses = min_presses_guess_and_check(machine)
    print(f"solved machine {i + 1}/{len(machines)}")
    total += min_presses

print(total)
