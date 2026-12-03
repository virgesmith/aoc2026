from itertools import combinations
from pathlib import Path

from itrx import Itr

test_data = """#.###
.##.#
##.##
.#.#.
.##.#
"""

with Path("./day3.txt").open() as fd:
    data = fd.read()


def parse(raw_data: str) -> Itr[tuple[int, int]]:
    map = raw_data.splitlines()
    return Itr(range(len(map))).product(range(len(map[0]))).filter(lambda p: map[p[0]][p[1]] == "#")


def part1(raw_data: str) -> int:
    trees = parse(raw_data)

    # O(1) rather than O(n)
    lookup = trees.copy().collect(set)

    def is_square(side) -> bool:
        (y0, x0), (y1, x1) = side
        return y0 == y1 and (y0 + x1 - x0, x0) in lookup and (y0 + x1 - x0, x1) in lookup

    return Itr(combinations(trees, 2)).filter(is_square).count()


def part2(raw_data: str) -> int:
    trees = parse(raw_data)

    # O(1) rather than O(n)
    lookup = trees.copy().collect(set)

    def is_square(side) -> bool:
        (y0, x0), (y1, x1) = side
        dy, dx = y1 - y0, x1 - x0
        (y2, x2) = (y1 + dx, x1 - dy)
        (y3, x3) = (y2 - dy, x2 - dx)
        return dy >= 0 and dx > 0 and (y2, x2) in lookup and (y3, x3) in lookup

    return Itr(combinations(trees, 2)).filter(is_square).count()


if __name__ == "__main__":
    print(part1(test_data))  # 1
    print(part1(data))  # 277

    print(part2(test_data))  # 5
    print(part2(data))  # 1103
