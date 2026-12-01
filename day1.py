from operator import itemgetter
from pathlib import Path

from itrx import Itr

test_data = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""

with Path("./day1.txt").open() as fd:
    data = fd.read()


def part1(raw_data: str) -> int:
    return Itr(raw_data.splitlines()).map(int).value_counts().take(3).map(itemgetter(0)).prod()


def part2(raw_data: str) -> int:
    return Itr(raw_data.splitlines()).map(int).value_counts().take_last(3).map(itemgetter(0)).prod()


if __name__ == "__main__":
    print(part1(test_data))  # 186276
    print(part1(data))  # 125968030

    print(part2(test_data))  # 193050
    print(part2(data))  # 40129375
