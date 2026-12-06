from queue import Queue
from time import perf_counter

from aoc_lib import matmul, solve_linear_system


def read_file(filename: str) -> str:
    with open(filename, "r") as f:
        return f.read()


def parse(file_contents: str) -> dict[int, list[int]]:
    connections = {}

    def add_conn(a, b):
        if a in connections:
            connections[a].append(b)
        else:
            connections[a] = [b]

    for line in file_contents.strip().split("\n"):
        n, c = line.split("-")
        d = [int(a) for a in c.split(",")]
        n = int(n)

        for b in d:
            add_conn(n, b)
            add_conn(b, n)

    return connections


# an auto-expanding grid
class Grid:
    # grid contents
    grid: list[list[int|None]]

    # map values to coordinates for fast lookups
    locs: dict[int, tuple[int, int]]

    def __init__(self) -> None:
        self.grid = [[]]
        self.locs = {}

    def __str__(self) -> str:
        cell_w = max(0 if n == None else len(str(n)) for r in self.grid for n in r)
        return "\n".join([" ".join(("x" if n == None else str(n)).rjust(cell_w) for n in row) for row in self.grid])



    def get(self, x: int, y: int) -> int | None:
        if x < 0 or y < 0 or y >= len(self.grid) or x >= len(self.grid[0]):
            return None

        return self.grid[y][x]


    def set(self, x: int, y:int, value: int):
        if x < 0 or y < 0:
            raise ValueError("x and y cannot be negative")

        while y >= len(self.grid):
            self.grid.append([None for _ in range(len(self.grid[0]))])

        if x >= len(self.grid[0]):
            for i in range(len(self.grid)):
                self.grid[i] = self.grid[i] + [None for _ in range(x - len(self.grid[i]) + 1)]

        self.grid[y][x] = value
        self.locs[value] = (x, y)

    def loc(self, value: int)->tuple[int, int]:
        return self.locs[value]


    def width(self)->int:
        return len(self.grid[0])


    def height(self)->int:
            return len(self.grid)



def build_grid(conns: dict[int, list[int]]) -> Grid:
    # find edge, corner, and center pieces
    # corners: exactly 2 connections
    # edges: exactly 3 connections
    # centers: 4 connections

    piece_types = [set(), set(), set()]

    for i, c in conns.items():
        piece_types[len(c) - 2].add(i)

    corners, edges, centers = piece_types

    # a fun side-challenge: what are the dimensions of
    # the grid given only its area and perimiter?
    #
    #
    # a = w * h
    # p = 2w + 2h
    #
    # h = 2 * a / (p - 2)
    # w = a / h

    # build the grid based on connections
    grid = Grid()
    start_cell = next(iter(corners))
    grid.set(0, 0, start_cell)
    grid.set(1, 0, conns[start_cell][0])

    live_cells = Queue()
    live_cells.put((1, 0))

    visited_ids = {start_cell}

    def set_if_empty(x, y, n):
        if grid.get(x, y) != None:
            return
        grid.set(x, y, n)
        live_cells.put((x, y))

    while live_cells.qsize() > 0:
        x, y = live_cells.get()
        id = grid.get(x, y)

        visited_ids.add(id)

        # figure out what type of cell we are
        if id in corners:
            for conn in conns[id]:
                if conn in visited_ids:
                    continue
                # we always start in the top-left corner, so there are only 3 cases here.
                if x == 0:
                    # bottom-left corner
                    set_if_empty(x, y-1, conn)
                elif y == 0:
                    # top-right corner
                    set_if_empty(x, y+1, conn)
                else:
                    # bottom-right corner
                    set_if_empty(x-1, y, conn)

        elif id in edges:
            # bottom edge
            edge_loc = (x - 1, y)
            center_loc = (x, y - 1)
            if x == 0:
                # left edge
                edge_loc = (x, y - 1)
                center_loc = (x + 1, y)
            elif y == 0:
                # top edge
                edge_loc = (x + 1, y)
                center_loc = (x, y + 1)
            elif x == grid.width() - 1:
                # right edge
                edge_loc = (x, y + 1)
                center_loc = (x - 1, y)

            for conn in conns[id]:
                if conn in visited_ids:
                    continue

                if conn in centers:
                    set_if_empty(*center_loc, conn)
                else:
                    set_if_empty(*edge_loc, conn)

        else:
            # center pieces
            count_visited = sum(1 if conn in visited_ids else 0 for conn in conns[id])
            if count_visited == 4:
                continue
            if count_visited != 3:
                live_cells.put((x, y))
                continue

            for conn in conns[id]:
                if conn in visited_ids:
                    continue

                for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                    set_if_empty(x + dx, y + dy, conn)

    return grid

def part_one(grid: Grid):
    return grid.get(grid.width() // 2, grid.height() // 2)

def part_two(grid: Grid, reorient: dict[int, tuple[int, int]], find: int):
    # how to figure out what the transformation is?
    # the computer graphics knowledge in me says build a transform matrix
    # that translates/rotates/flips the coordinates, but there is probably
    # a simpler approach. That said, this works and I'm reasonably
    # comfortable with it, so let's do it :)

    # [astronaut meme] Wait, it's linear algebra?
    # always has been (shoots him in the head)

    x1, y1 = grid.loc(1)
    x1t, y1t = reorient[1]
    x2, y2 = grid.loc(2)
    x2t, y2t = reorient[2]
    x3, y3 = grid.loc(3)
    x3t, y3t = reorient[3]

    a, b, c = solve_linear_system([
        [x1, y1, 1, x1t],
        [x2, y2, 1, x2t],
        [x3, y3, 1, x3t],
    ])

    d, e, f = solve_linear_system([
        [x1, y1, 1, y1t],
        [x2, y2, 1, y2t],
        [x3, y3, 1, y3t],
    ])

    transform_matrix = [
        [a, b, c],
        [d, e, f],
        [0, 0, 1]
    ]

    sx, sy = grid.loc(find)

    return ",".join(str(int(n)) for n in matmul(transform_matrix, [[sx], [sy], [1]])[0][:-1])




t0 = perf_counter()
# example_grid = build_grid(parse(read_file("example.txt")))
actual_grid = build_grid(parse(read_file("input.txt")))


# print(part_one(example_grid))
print(part_one(actual_grid))

# print(part_two(example_grid, {1 : (11, 20), 2: (10, 22), 3: (12, 20)}, 7))
print(part_two(actual_grid, {1 : (47, 30), 2: (29, 59), 3: (56, 35)}, 2026))
print(f"{perf_counter() - t0:.3f}s")
