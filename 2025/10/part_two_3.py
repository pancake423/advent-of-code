from copy import deepcopy
from math import prod


def parse_machine(line: str):
    segments = line.split(" ")
    buttons = tuple(tuple(int(n) for n in s[1:-1].split(",")) for s in segments[1:-1])
    joltage = tuple(int(n) for n in segments[-1][1:-1].split(","))

    return buttons, joltage


def parse_input(filename: str):
    with open(filename, "r") as f:
        return [parse_machine(line) for line in f.read().split("\n")[:-1]]


# part 2, third attempt
# no more brute force. lets try gaussian elimination,
# though I'm pretty sure that will just give negative coefficients
# for some variables.


def solve_machine(machine: tuple[tuple[tuple[int, ...], ...], tuple[int, ...]]):
    buttons, goal = machine

    # create a system of linear equations
    coeff_matrix = [
        [1 if i in b else 0 for b in buttons] + [g] for i, g in enumerate(goal)
    ]

    # print("initial state:")
    # print_matrix(coeff_matrix)

    max_presses_per_button = [min(goal[i] for i in b) for b in buttons]

    print(buttons)
    print(max_presses_per_button)
    print(goal)

    coeff_matrix = gaussian_elimination(coeff_matrix, max_presses_per_button)

    # check if we found the solution to this matrix
    if len(coeff_matrix) >= len(buttons):
        # we always are constrained to exactly one solution iff the number of non-free equations == the number of buttons.
        # source: I made it up, but it seems true
        #
        # if we have an exact solution, it's just the sum of the augment row of the matrix.
        soln = [r[-1] for r in coeff_matrix]
        print(soln, sum(soln))
        return sum(soln)

    print_matrix(coeff_matrix)

    # now we have an almost-solution where we just need to find optimal parameters of up to 3 free variables.
    # I think we can get away with guess-and-check at this point. There are some gotchas still: for example,
    # sometimes increasing the value of one of the free parameters can actually decrease the total sum.
    # plus, all solutions have to be positive integers, no half or negative presses.
    #

    return brute_force_free_params(coeff_matrix, max_presses_per_button)


def brute_force_free_params(
    m: list[list[int | float]], upper_bounds: list[int], i=0, params=()
):
    # we really need an upper and lower bound for every parameter.
    # lower bound is zero (ez)
    # upper bound is maximum number of button presses for this variable
    offset = len(m)
    col_idx = offset + i
    if col_idx == len(m[0]) - 1:
        return check_solution(deepcopy(m), params)

    best_solution = 99999
    if i == 0:
        print(
            f"trying {prod(n + 1 for n in upper_bounds[offset:])} free parameter combinations"
        )
    for j in range(upper_bounds[col_idx] + 1):
        best_solution = min(
            brute_force_free_params(m, upper_bounds, i + 1, (*params, j)), best_solution
        )

    return best_solution

def check_solution(m, params):
    offset = len(m)
    for i, p in enumerate(params):
        # substitute in parameter to matrix
        for j in range(len(m)):
            n = m[j][offset + i]
            m[j][offset + i] = 0
            m[j][-1] -= n * p

    normalize_to_ints(m)

    presses = [r[-1] for r in m]

    for p in presses:
        # add tolerance to account for floating point error
        if abs(p - round(p)) > 1e-8 or p < 0:
            # print(f"illegal coefficient {p} in {presses}")
            # illegal solution: negative or fractional coefficient
            return 99999

    print(f"found solution {[*presses, *params]}")
    return sum(presses) + sum(params)


def gaussian_elimination(
    m: list[list[int | float]], swap_tracker: list[int]
) -> list[list[int | float]]:
    # gaussian elimination downward pass
    for i in range(len(m)):
        # don't gaussian eliminate the augment row
        if i == len(m[i]) - 1:
            break
        # ensure this equation starts with a one.
        # we do this by adding a row further down, as to not hurt my brain too much.
        if abs(m[i][i]) < 1e-8:
            for add_eq in m[i + 1 :]:
                if add_eq[i] != 0:
                    m[i] = add(m[i], add_eq)
                    break

        if abs(m[i][i]) < 1e-8:
            continue

        if m[i][i] != 1:
            m[i] = scale(m[i], 1 / m[i][i])

        # cancel out any rows further down that have a value in this column
        for j in range(i + 1, len(m)):
            m[j] = add(m[j], scale(m[i], -m[j][i]))


    normalize_to_ints(m)

    # special extra step: normalize first coefficient of every row,
    # even those the elim might have missed
    for i in range(len(m)):
        for j in range(len(m[i])):
            if abs(m[i][j]) < 1e-8:
                continue
            if m[i][j] != 1:
                m[i] = scale(m[i], 1 / m[i][j])
            break

    # do upward pass of gaussian elimination
    for i in reversed(range(len(m))):
        try:
            j = m[i].index(1)
        except:
            continue

        # don't gaussian eliminate the augmented row
        if j == len(m[i]) - 1:
            continue

        for k in range(i):
            m[k] = add(m[k], scale(m[i], -m[k][j]))

    # print("gaussian elim second pass:")
    # normalize_to_ints(coeff_matrix)
    # print_matrix(coeff_matrix)

    # at this point, matrices fall into a few categories:
    # 1. those that have one solution (perfect gaussian elim, with maybe a few free rows we can ignore (I think))
    # 2. those where the gaussian elim worked perfectly as far as possible, but have a few "free variables" we have to minimize
    # 3. those where something went wrong:
    # we can swap columns and re-gaussify it to get to case 2.
    # normally, swapping columns is bad, but since we don't care about which buttons are pressed, only the total number of
    # button presses, it's OK here.

    # we don't care about free rows (all zeroes), so remove them from the matrices.
    normalize_to_ints(m)
    m = list(filter(lambda r: any(n != 0 for n in r[:-1]), m))

    bad_col = -1
    for i in range(len(m)):
        if m[i][i] != 1:
            bad_col = i
            break

    if bad_col == -1:
        return m

    swap_with = -2
    for i in range(len(m[bad_col]) - 1):
        if m[bad_col][i] != 0:
            swap_with = i
            break

    for i in range(len(m)):
        temp = m[i][bad_col]
        m[i][bad_col] = m[i][swap_with]
        m[i][swap_with] = temp

    # also swap button orders so we can get a human-interpretable
    # version of our answer at the end
    print(f"swapped columns {bad_col} and {swap_with}")
    temp = swap_tracker[bad_col]
    swap_tracker[bad_col] = swap_tracker[swap_with]
    swap_tracker[swap_with] = temp

    return gaussian_elimination(m, swap_tracker)


def normalize_to_ints(m):
    for i in range(len(m)):
        for j in range(len(m[i])):
            # add some tolerance to undo floating point math errors
            if abs(m[i][j] - round(m[i][j])) < 1e-8:
                m[i][j] = round(m[i][j])


def print_matrix(m):
    for r in m:
        print(r)
    print()


def scale(v, n):
    return [n * i for i in v]


def add(a, b):
    return [a[i] + b[i] for i in range(len(a))]


machines = parse_input("input.txt")
total = 0
for i, m in enumerate(machines):
    min_presses = solve_machine(m)
    if min_presses == 99999:
        raise ValueError(f"Machine {i+1} could not be solved!\n{m}")
    total += min_presses
print("\n\nPart two:", total)
