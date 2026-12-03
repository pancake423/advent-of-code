def parse(filename: str)->tuple[tuple[int, int], ...]:
    with open(filename, "r") as f:
        return tuple(filter(lambda n: n != None, ((i, j) if c =="#" else None for i, line in enumerate(f) for j, c in enumerate(line.strip()))))


def part_one(trees: tuple[tuple[int, int], ...])->int:
    trees_set = set(trees)
    # track squares in a set to avoid duplicates.
    squares = set();
    for i, t1 in enumerate(trees[:-1]):
        for t2 in trees[i+1:]:
            dx = abs(t1[0] - t2[0])
            dy = abs(t1[1] - t2[1])
            if dy == 0 or dx == 0 or dy != dx:
                continue;

            if (t1[0], t2[1]) in trees_set and (t2[0], t1[1]) in trees_set:
                squares.add(frozenset([t1, t2, (t1[0], t2[1]), (t2[0], t1[1])]))
    return len(squares);

def part_two(trees: tuple[tuple[int, int], ...])->int:
    trees_set = set(trees)
    squares = set();
    for i, t1 in enumerate(trees[:-1]):
        for t2 in trees[i+1:]:
            # for every pair of trees t1, t2,
            # we assume we're looking at the diagonal of a square.
            # compute the coordinates of the other two corners of the square.
            # if they are present in the set of trees, then we've found a square.

            # we can find the other corners by travelling halfway along the diagonal,
            # then turning left or right 90deg, and continuing that same distance
            # in the new direction.
            #
            # Using the trick that for any slope dy/dx, the perpendicular slope is
            # -dx/dy, we can compute the position of the other two corners without
            # anything but basic math operations.

            # (dx, dy) is the vector from t1 to the center of the square
            dy = (t2[1] - t1[1]) / 2
            dx = (t2[0] - t1[0]) / 2

            # (ddx, ddy) is a vector perpendicular to, and with the same length as (dx, dy)
            ddy = -dx
            ddx = dy

            c3 = (t1[0] + dx + ddx, t1[1] + dy + ddy)
            c4 = (t1[0] + dx - ddx, t1[1] + dy - ddy)

            if c3 in trees_set and c4 in trees_set:
                squares.add(frozenset([t1, t2, c3, c4]))
    return len(squares);

# who needs a testing library when you can just hack something together

EXAMPLES_1 = {
    "examples/1/a.txt": 1,
    "examples/1/b.txt": 1,
    "examples/1/c.txt": 1,
    "examples/1/d.txt": 1,

    "examples/1/e.txt": 2,
    "examples/1/f.txt": 2,
    "examples/1/g.txt": 2,
    "examples/1/h.txt": 2,

    "examples/1/i.txt": 5,

    "examples/1/j.txt": 30,
}

EXAMPLES_2 = {
    "examples/2/a.txt": 1,
    "examples/2/b.txt": 1,
    "examples/2/c.txt": 1,
    "examples/2/d.txt": 1,
    "examples/2/e.txt": 6,
    "examples/2/f.txt": 6,
    "examples/2/g.txt": 5,
    "examples/2/h.txt": 196,
}

for filename, n in EXAMPLES_1.items():
    res = part_one(parse(filename))
    if res != n:
        print(f"Error: failed example {filename}: expecting {n}, got {res}")

for filename, n in EXAMPLES_2.items():
    res = part_two(parse(filename))
    if res != n:
        print(f"Error: failed example {filename}: expecting {n}, got {res}")

print(part_one(parse("input.txt")))
print(part_two(parse("input.txt")))
