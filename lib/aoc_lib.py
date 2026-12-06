# Various utility functions that I find myself using repeatedly in AOC

from collections.abc import Callable, Iterable
from time import perf_counter
from typing import Any


def read_file(filename: str) -> str:
    with open(filename, "r") as f:
        return f.read()


def solve_linear_system(mat: Iterable[Iterable[int | float]]) -> list[int | float]:
    """
    solves a system of linear equations using Gaussian elimination
    given an augmented matrix m.

    now I can use this solver guilt-free in my solutions because I implemented
    it myself :)

    only works on systems with exactly one solution.
    """

    M = [[c for c in r] for r in mat]

    def swap_row(i, j):
        temp = M[i]
        M[i] = M[j]
        M[j] = temp

    def scale(row, n):
        return [c * n for c in row]

    def add(r1, r2):
        return [r1[i] + r2[i] for i in range(len(r1))]

    def fp_error_correct(m):
        return [[round(c, 8) for c in r] for r in m]

    # first pass
    for i in range(len(M)):
        # if the diagonal entry is a zero, find a row below where it is nonzero
        if M[i][i] == 0:
            for j in range(i + 1, len(M)):
                if abs(M[j][i]) > 1e-8:
                    swap_row(i, j)
                    break

        # scale row to have a leading coefficient of 1
        M[i] = scale(M[i], 1 / M[i][i])

        # subtract multiples of this row from subsequent rows
        # to eliminate variables
        for j in range(i + 1, len(M)):
            M[j] = add(M[j], scale(M[i], -M[j][i]))

    # second pass
    for i in reversed(range(1, len(M))):
        for j in range(i):
            M[j] = add(M[j], scale(M[i], -M[j][i]))

    M = fp_error_correct(M)

    return [r[-1] for r in M]


def matmul(A, B):
    return [
        [sum(a * b for a, b in zip(A[r], [row[c] for row in B])) for r in range(len(A))]
        for c in range(len(B[0]))
    ]


def print_grid(grid: Iterable[Iterable[Any]]) -> None:
    cell_w = max(len(str(n)) for r in grid for n in r)
    for row in grid:
        for cell in row:
            print(str(cell).ljust(cell_w), end=" ")
        print()
    print()
