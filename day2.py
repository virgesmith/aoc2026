from pathlib import Path

from itrx import Itr

test_data1 = "obbvb"
test_data2 = "rybryb"

with Path("./day2.txt").open() as fd:
    data = fd.read().strip()


def part1(raw_data: str) -> int:
    m = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}

    def step(pos, c):
        delta = (m[c] - pos) % 6
        pos += delta or 6
        return pos

    return Itr(raw_data).fold(0, step)


def part2(raw_data: str) -> int:
    cn = Itr(raw_data).value_counts().collect(dict)

    rearranged = ""
    for c in "rvbgyo":
        rearranged += c * cn.get(c, 0)
    return part1(rearranged)


if __name__ == "__main__":
    print(part1(test_data1))  # 16
    print(part1(data))  # 3756

    print(part2(test_data2))  # 32
    print(part2(data))  # 6247
