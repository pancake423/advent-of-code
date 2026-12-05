def read_file(filename: str) -> str:
    with open(filename, "r") as f:
        return f.read()


def parse(file_contents: str) -> tuple[tuple[str, ...], ...]:
    return tuple(tuple(c for c in line) for line in file_contents.strip().split("\n"))


def part_one(barcodes: tuple[tuple[str, ...], ...]) -> int:
    return sum(count_instructions(barcode) for barcode in barcodes)


def part_two(barcodes: tuple[tuple[str, ...], ...]) -> int:
    return count_instructions(tuple(s for b in barcodes for s in b))


def count_instructions(barcode: tuple[str, ...]) -> int:
    # print(barcode)
    for n in range(1, len(barcode) + 1):
        if can_repeat_with(n, barcode):
            # print(f"found pattern of length {n}\n")
            return n

    # unreachable, pattern can be at most len(barcode) characters.
    return -1


def can_repeat_with(n: int, barcode: tuple[str, ...]):
    pattern = list(barcode[:n])
    # print(f"trying pattern of length {n} ({pattern})")
    for i, c in enumerate(barcode):
        if c != pattern[i % n] and c != "?":
            # print(f"char {c} does not match expected {pattern[i % n]}")
            if pattern[i % n] == "?":
                # print(f"substituting ? with {c}")
                pattern[i % n] = c
                continue
            return False

    return True


if __name__ == "__main__":
    example_input = parse(read_file("example.txt"))
    example_input_2 = parse(read_file("example2.txt"))
    actual_input = parse(read_file("input.txt"))

    print("Part one:")
    print(f"  Example input: {part_one(example_input)}")
    print(f"  Actual input: {part_one(actual_input)}")

    print("Part two:")
    print(f"  Example input: {part_two(example_input_2)}")
    print(f"  Actual input: {part_two(actual_input)}")
