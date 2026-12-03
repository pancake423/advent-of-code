from math import prod


def solve(filename: str, reverse: bool = True) -> int:
    with open(filename, "r") as f:
        counts = {}
        for id in (int(n) for n in f.read().split("\n")[:-1]):
            if id in counts:
                counts[id] += 1
            else:
                counts[id] = 1

        return prod(
            [
                i[0]
                for i in sorted(counts.items(), key=lambda i: i[1], reverse=reverse)[:3]
            ]
        )


print("Part One")
print("Example input: ", solve("example.txt"))
print("Actual input:", solve("input.txt"))

print("\nPart Two")
print("Example input: ", solve("example.txt", False))
print("Actual input:", solve("input.txt", False))
