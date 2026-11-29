from functools import cache
from itertools import permutations


def parse_input(filename: str):
    with open(filename, "r") as f:
        output = {}
        for line in f.read().strip().split("\n"):
            name, conns = line.split(":")
            output[name] = tuple(conns.strip().split(" "))

        output["out"] = ()

        return frozendict(output)


def part_one(
    connection_map: frozendict[str, tuple[str, ...]],
    start_node: str = "you",
    end_node: str = "out",
) -> int:
    return num_paths(connection_map, start_node, end_node)


@cache
def num_paths(
    connection_map: frozendict[str, tuple[str, ...]], start_node: str, end_node: str
) -> int:
    if end_node in connection_map[start_node]:
        return 1
    return sum(
        num_paths(connection_map, conn, end_node) for conn in connection_map[start_node]
    )


def part_two(
    connection_map: frozendict[str, tuple[str, ...]],
    start_node: str = "svr",
    end_node: str = "out",
    cross_nodes: tuple[str, ...] = ("dac", "fft"),
) -> int:
    possible_paths = [(start_node, *p, end_node) for p in permutations(cross_nodes)]

    total_paths = 0
    for path in possible_paths:
        print(path)
        path_count = 1
        for i, s in enumerate(path[:-1]):
            e = path[i + 1]
            path_count *= num_paths(connection_map, s, e)
            print(num_paths(connection_map, s, e))

        total_paths += path_count

    return total_paths


print("Part one:")
print("Example input:", part_one(parse_input("example.txt")))
print("Actual input:", part_one(parse_input("input.txt")))

print("Part two:")
print("Example input:", part_two(parse_input("example2.txt")))
print("Actual input:", part_two(parse_input("input.txt")))
