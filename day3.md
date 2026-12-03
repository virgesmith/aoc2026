# Day 3 — review and alternative

## Review of `day3.py`

**Verdict: correct, but part 2 is about 100× slower than it needs to be.** The examples (1, 5) match, and so do
your real answers (277, 1103). Ruff and ty are clean. The whole file takes about 10s, almost all of it in part 2.
One change brings that down to 0.1s, but the obvious version of that change quietly breaks your `// 2`.

### Complexity: why part 2 is slow

`trees` is collected into a tuple, so each `(y2, x2) in trees` is a linear scan of all 1,290 trees. You do that for
about 830k pairs, which makes part 2 O(n³) when the pair loop alone is O(n²). Membership tests belong in a set,
where each one is O(1) on average.

### Correctness: the `// 2` depends on iteration order

The tempting fix is `.collect(set)`. Do that and part 2 returns **1094 instead of 1103**, with no error.

The reason: `combinations` yields pairs in the order of its input. Your list is row-major, so in every pair the
first tree comes earlier in reading order, and the direction `(y1 - y0, x1 - x0)` always lies in one half-plane.
Now take a square and order its corners the same way. The earliest corner and the latest corner are always
*opposite* each other, so each of the two paths around the square between them is two edges that both point
"forwards". Going round the square in one direction, two edges point forwards and two point backwards. Your
rotation only finds the square from edges oriented one way round, so exactly 2 of its 4 edges find it. That is
where the factor of 2 comes from, and it only holds while the pairs come out in reading order. A set has no order,
so some squares are then found once or three times instead of twice.

The safe fix keeps the list for iterating and adds a set for lookups:

```python
tree_set = set(trees)
...
if (y2, x2) in tree_set and (y3, x3) in tree_set:
```

That gives 1103 in about 0.1s. If you keep the `// 2`, make the comment say why it's 2 and that it relies on
reading order. As written, "each square is counted twice" reads as if any order would do.

### `itrx` usage and clarity

- **Part 1 is a special case of part 2.** An axis-aligned square is one whose edge has `dy == 0`. One counting
  function with an edge filter covers both parts.
- **Part 1 is all loops**, with three nested `for`s and a counter. It reads better as a chain over pairs of trees
  (below).
- **Part 1 parsing.** `Itr(raw_data.splitlines()).collect()` only turns a list into a tuple, so you can drop it.
  `map` shadows the builtin. `range(0, n)` → `range(n)`.
- **Part 2 parsing** nests a full `Itr` chain inside a lambda, then a tuple comprehension, then a `flatten`. It's
  hard to read. Taking the product of the row and column ranges, then filtering on the grid character, gives the
  coordinates in one flat chain.
- **Parsing and solving are mixed** in both parts. A separate `parse` that returns the set of coordinates keeps
  each part to the counting logic.
- The `#` after `part1(test_data)` is missing its expected value, `1`.

## Counting each square exactly once

Rather than counting twice and halving, you can pick out one edge per square so that each is counted once. Then
nothing depends on iteration order.

1. A square's four edge directions are u, rot(u), −u and −rot(u), 90° apart. So exactly one of them lies in the
   quarter-turn `dx > 0, dy ≥ 0` (closed on one side, open on the other, so the boundaries don't double up).
2. Two parallel edges share that direction. Rotating it by a fixed +90° points into the square from one of them
   and out of it from the other.
3. So: loop over every ordered pair (p, q), keep only those whose direction q − p lies in that quarter-turn, and
   check that the two corners you get by rotating are trees. Each square passes for exactly one pair.

Part 1 is the same count with the extra condition `dy == 0`.

## Alternative

```python
from collections.abc import Callable
from pathlib import Path

from itrx import Itr

type Point = tuple[int, int]

test_data = """#.###
.##.#
##.##
.#.#.
.##.#
"""

with Path("./day3.txt").open() as fd:
    data = fd.read()


def parse(raw_data: str) -> set[Point]:
    rows = raw_data.splitlines()
    return Itr(range(len(rows))).product(range(len(rows[0]))).filter(lambda p: rows[p[0]][p[1]] == "#").collect(set)


def count_squares(trees: set[Point], edge_ok: Callable[[int, int], bool]) -> int:
    # Only one edge per square has its direction in dx > 0, dy >= 0 and the square on its +90 side,
    # so each square is counted once and iteration order doesn't matter (see day3.md).
    def is_square(p: Point, q: Point) -> bool:
        dy, dx = q[0] - p[0], q[1] - p[1]
        return (
            dx > 0
            and dy >= 0
            and edge_ok(dy, dx)
            and (p[0] - dx, p[1] + dy) in trees
            and (q[0] - dx, q[1] + dy) in trees
        )

    return Itr(trees).product(trees).filter(lambda pq: is_square(*pq)).count()


def part1(raw_data: str) -> int:
    return count_squares(parse(raw_data), lambda dy, _: dy == 0)


def part2(raw_data: str) -> int:
    return count_squares(parse(raw_data), lambda _, __: True)
```

This gives 1 / 277 / 5 / 1103, and the whole file runs in about 0.35s. Ruff and ty are clean.

Why this, and not just the set fix to your version:

- **It doesn't depend on order.** The reason it's correct is a fact about one square (only one edge passes the
  filter), not about how the whole collection is ordered. So it stays correct with a set, and changing the
  parsing can't break it without anyone noticing.
- **One function for both parts.** Part 1 becomes a one-line filter on the edge direction instead of a separate
  algorithm.
- **The cost:** it's slower than your fixed version (0.35s against 0.1s). `product` checks all 1.66M ordered pairs
  and the quarter-turn filter throws three-quarters of them away, where `combinations` would give 830k. I used
  `product` to stay within `itrx`, which has no `combinations` (see below). With `itertools.combinations` on a
  sorted list you could keep your halving and your speed, as long as the reason for the 2 is written down.

## `itrx` feedback

- **`combinations(r)`.** You had to import it from `itertools`, and staying inside `itrx` cost me twice the pairs.
  Having `product` without `combinations` is a clear gap.
- **A filter that unpacks tuples**, to go with `starmap`. `filter(lambda pq: is_square(*pq))` is a common awkward
  pattern. Something like `.starfilter(is_square)` would read better.
- **A grid helper.** Turning a block of text into `(y, x)` coordinates comes up on many AoC days. Something like
  `Itr.grid(lines)` that yields `((y, x), char)` would make the parsing in both versions much shorter.
