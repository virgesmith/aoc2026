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


def part1(raw_data: str) -> int:
    map = raw_data.splitlines()
    trees = Itr(range(len(map))).product(range(len(map[0]))).filter(lambda p: map[p[0]][p[1]] == "#").collect()

    def is_square(side) -> bool:
        (y0, x0), (y1, x1) = side
        return y0 == y1 and (y0 + x1 - x0, x0) in trees and (y0 + x1 - x0, x1) in trees

    return Itr(combinations(trees, 2)).filter(is_square).count()


def part2(raw_data: str) -> int:
    map = raw_data.splitlines()
    trees = Itr(range(len(map))).product(range(len(map[0]))).filter(lambda p: map[p[0]][p[1]] == "#").collect()

    squares = 0

    for (y0, x0), (y1, x1) in combinations(trees, 2):
        (y2, x2) = (y1 + (x1 - x0), x1 - (y1 - y0))
        (y3, x3) = (y2 - (y1 - y0), x2 - (x1 - x0))

        if (y2, x2) in trees and (y3, x3) in trees:
            squares += 1

    # each square is counted twice
    return squares // 2


if __name__ == "__main__":
    print(part1(test_data))  # 1
    print(part1(data))  # 277

    print(part2(test_data))  # 5
    print(part2(data))  # 1103
