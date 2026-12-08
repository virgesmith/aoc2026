from operator import itemgetter
from pathlib import Path

from itrx import Itr

test_data = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

with Path("./day6.txt").open() as fd:
    data = fd.read()


def part1(raw_data: str) -> int:
    edges = (
        Itr(raw_data.splitlines())
        .map(lambda line: line.split("-"))
        .starmap(lambda first, rest: ((first, r) for r in rest.split(",")))
        .flatten()
    )

    while True:
        # fully-connected nodes have 4 edges
        fcnodes = edges.copy().flatten().value_counts().filter(lambda kv: kv[1] == 4).map(itemgetter(0)).collect()
        if len(fcnodes) == 1:
            return fcnodes[0]
        # update edges
        edges = edges.filter(lambda n, c=fcnodes: n[0] in c and n[1] in c)


def part2(raw_data: str, points: dict[str, tuple[int, int]], target: str) -> tuple[int, int]:
    edges = (
        Itr(raw_data.splitlines())
        .map(lambda line: line.split("-"))
        .starmap(lambda first, rest: ((first, r) for r in rest.split(",")))
        .flatten()
        .collect()
    )

    def distance(start: str, end: str) -> int:
        queue = [(start, 0)]
        visited = {start}

        while queue:
            node, dist = queue.pop(0)
            if node == end:
                return dist
            new = (
                Itr(edges)
                .filter(lambda n, s=node: s in n)
                .starmap(lambda a, b, n=node: a if a != n else b)
                .filter(lambda n, v=visited: n not in v)
                .collect()
            )
            queue.extend((n, dist + 1) for n in new)
            visited |= set(new)
        raise

    def offsets(x: int, y: int, d: int) -> set[tuple[int, int]]:
        return {(x + dx, y + d - abs(dx)) for dx in range(-d, d + 1)} | {
            (x + dx, y - (d - abs(dx))) for dx in range(-d, d + 1)
        }

    corners = Itr(edges).flatten().value_counts().filter(lambda kv: kv[1] == 2).map(itemgetter(0)).collect()

    # assume a square grid
    extent = Itr(edges).flatten().unique().count()
    side = int(extent**0.5) - 1

    def get_corner_candidates(n: str, x: int, y: int) -> set[tuple[int, int]]:
        dc0 = distance(corners[0], n)
        # find an adjacent corner
        for c in corners[1:]:
            dc1 = distance(c, n)
            if distance(corners[0], c) == side:
                break
        dx = (dc0 + dc1 - side) // 2
        dy = dc0 - dx

        possible_offsets = [
            (-dx, -dy),
            (-dx, dy),
            (dx, -dy),
            (dx, dy),
            (-dy, -dx),
            (-dy, dx),
            (dy, -dx),
            (dy, dx),
        ]

        return {(x + a, y + b) for a, b in possible_offsets}

    candidates = get_corner_candidates("1", *points["1"]) & get_corner_candidates("2", *points["2"])
    # should only be 1 point that is the right offset from both 1 and 2
    assert len(candidates) == 1

    valid = offsets(*candidates.pop(), distance(corners[0], target))
    for k, v in points.items():
        valid &= offsets(*v, distance(k, target))

    assert len(valid) == 1
    return valid.pop()


if __name__ == "__main__":
    print(part1(test_data))  # 6
    print(part1(data))  # 1480

    print(part2(data, {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026"))  # (38, 37)
