from operator import add
from pathlib import Path

from itrx import Itr

test_data1 = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""


test_data2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""

with Path("./day4.txt").open() as fd:
    data = fd.read()


def solve(codes: Itr[str]) -> int:

    def check(code: str) -> int:
        return (
            Itr(range(1, len(code) + 1))
            .filter(lambda n: Itr(range(n)).map(lambda i, n=n: len(set(code[i::n]) - {"?"})).all(lambda i: i <= 1))
            .next()
        )

    return codes.map(check).sum()


def part1(raw_data: str) -> int:
    codes = Itr(raw_data.splitlines())
    return solve(codes)


def part2(raw_data: str) -> int:
    codes = Itr(raw_data.splitlines()).reduce(add)
    return solve(Itr([codes]))


if __name__ == "__main__":
    print(part1(test_data1))  # 16
    print(part1(data))  # 7904

    print(part2(test_data2))  # 16
    print(part2(data))  # 1613
