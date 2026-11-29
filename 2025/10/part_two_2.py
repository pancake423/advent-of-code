total_short_circuits = 0
total_invalid_aborts = 0

def parse_machine(line: str):
    segments = line.split(" ")
    buttons = tuple(tuple(int(n) for n in s[1:-1].split(",")) for s in segments[1:-1])
    joltage = tuple(int(n) for n in segments[-1][1:-1].split(","))

    return buttons, joltage


def parse_input(filename: str):
    with open(filename, "r") as f:
        return [parse_machine(line) for line in f.read().split("\n")[:-1]]


# part 2, second attempt
# the first brute force method was just too slow.
# not sure if this one is any better, but whatever...


def solve_machine(machine: tuple[tuple[tuple[int, ...], ...], tuple[int, ...]], idx):
    buttons, goal = machine

    print(f"solving machine {idx+1}:\n{machine}...")

    # create a system of linear equations
    coeff_matrix = [[1 if i in b else 0 for b in buttons] for i in range(len(goal))]

    # print(buttons)
    # for eq in coeff_matrix:
    #     print(eq)
    # print(goal)

    # now, we need to efficiently generate candidate solutions.
    # in some way smarter than trying every possible vector of len(goal).
    return build_solutions(coeff_matrix, [0 for _ in buttons], goal)


def build_solutions(coeff_matrix, presses, goal, eq_idx=0):
    global total_short_circuits
    if eq_idx == len(goal):
        if check_solution(coeff_matrix, presses, goal):
            return sum(presses)
        return 99999

    button_ids = list(
        filter(
            lambda n: n != None,
            (i if coeff == 1 else None for i, coeff in enumerate(coeff_matrix[eq_idx])),
        )
    )
    total = goal[eq_idx]

    # filter out buttons whose presses have already been assigned at this point
    # this also reduces the needed total.
    filtered_button_ids = []
    for i in button_ids:
        if presses[i] > 0:
            total -= presses[i]
        else:
            filtered_button_ids.append(i)

    if total < 0:
        # this equation has been violated by a previous choice, short-circuit evaluation on this branch
        total_short_circuits += 1
        return 99999

    if total == 0 or len(filtered_button_ids) == 0:
        # no presses to assign for this equation.
        # jump to the next equation
        return build_solutions(coeff_matrix, presses, goal, eq_idx + 1)

    # actually do the recursion part: split up total between
    # buttons in filtered_button_ids in every available way
    return assign_presses(
        coeff_matrix, presses, goal, eq_idx, filtered_button_ids, total
    )


def assign_presses(coeff_matrix, presses, goal, eq_idx, button_ids, total, btn_idx=0):
    global total_invalid_aborts
    # we're wasting a ton of effort on branches that violate a future equation.
    # check every equation is still satisfiable here before recursing deeper.
    if not current_assignment_is_legal(coeff_matrix, presses, goal):
        total_invalid_aborts += 1
        return 99999
    if btn_idx == len(button_ids) - 1:
        presses[button_ids[-1]] = total
        return build_solutions(coeff_matrix, presses, goal, eq_idx + 1)
    best_score = 99999
    for i in range(total + 1):
        score = assign_presses(
            coeff_matrix,
            [i if j == button_ids[btn_idx] else p for j, p in enumerate(presses)],
            goal,
            eq_idx,
            button_ids,
            total - i,
            btn_idx + 1,
        )
        best_score = min(score, best_score)

    return best_score


def current_assignment_is_legal(coeff_matrix, presses, goal):
    for i, n in enumerate(goal):
        if sum(coeff_matrix[i][j] * p for j, p in enumerate(presses)) > n:
            return False

    return True


def check_solution(coeff_matrix, presses, goal):
    for i, n in enumerate(goal):
        if sum(coeff_matrix[i][j] * p for j, p in enumerate(presses)) != n:
            return False

    print(f"{presses}: {sum(presses)}")
    return True


if __name__ == "__main__":
    print(sum(solve_machine(m, i) for i, m in enumerate(parse_input("test.txt"))))
    print(f"\n{total_short_circuits}")
    print(total_invalid_aborts)
