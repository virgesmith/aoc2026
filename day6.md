# Day 6 — review and alternative

## Review of `day6.py`

**Verdict: correct, and part 2's key idea is the right one. Two hard-coded values and a slow BFS let it down.**
Part 1 gives 6 on the example and 1480 on your input. Part 2 gives (38, 37), which I checked separately. Ruff and ty
are clean. The whole file takes about 1.2s, nearly all of it in `distance`.

The input is a 41×41 grid graph with its labels shuffled. On a grid, the BFS distance between two nodes is their
Manhattan distance, and the whole puzzle follows from that.

### Part 1

Peeling off the outer ring until a single degree-4 node is left is a sound, readable idea. It takes 20 passes over
the edges, each O(E), so it's fast enough.

- **The return type is wrong.** `fcnodes[0]` is a label (`"1480"`), not an `int`. ty doesn't catch it because
  `flatten` loses the element type (see `itrx` feedback).
- **It depends on the side being odd.** On an even grid the last ring has four nodes, never one, and `while True`
  never ends. The puzzle presumably guarantees an odd side, but say so in the comment rather than leaving the reader
  to work it out.
- **`c=fcnodes` default-arg capture.** That's the usual fix for late binding. Note that `fcnodes` is a list, so each
  `in` test is O(n). `collect(set)` makes it O(1). That doesn't matter at this size, but it's a habit worth having.

### Part 2

**The corners idea is the key insight, and you found it.** Measured from a corner, every node sits in the same
quadrant, so its distance from that corner is a plain sum `(x − a) + (y − b)` with no absolute values. With two
adjacent corners you get two linear equations, and that gives every node's grid coordinates exactly. Nodes 1, 2 and 3
can't do that on their own: their Manhattan "circles" meet in diagonal segments, which is what your earlier printout
showed.

What gets in the way:

- **`40` is hard-coded**, so part 2 fails on the example (`AssertionError`, because the example's side is 2). That's
  why the example call disappeared from `__main__`. The side is `distance(corners[0], corners[1])` once you know
  they're adjacent, or `isqrt(len(nodes)) - 1`.
- **`corners[1]` is adjacent to `corners[0]` only by luck of input order.** The assert checks it but doesn't fix it.
  The nearest other corner is always an adjacent one: adjacent corners are `side` apart and the opposite one is
  `2·side` apart. So choose it with `min(others, key=distance_from_a)`.
- **`distance` costs far more than it needs to.** Every step scans all 3,280 edges (`filter(lambda n: s in n)`), so
  one BFS is O(N·E), roughly 5M operations. `queue.pop(0)` is also O(n). And you call it about 12 times, often
  repeating the same BFS: `get_corner_candidates` re-runs `distance(corners[0], corners[1])` on every call. Build an
  adjacency dict once and have BFS return **all** distances from its start node, `dict[str, int]`. Then two BFS runs
  answer everything, each O(N + E).
- **`raise` on its own with no active exception** raises `RuntimeError: No active exception to reraise`. It can't
  happen on a connected grid, so just drop it (and, as above, return the whole distance dict instead).
- **Point 3 is used in the final step but not the corner step.** `candidates` uses only points 1 and 2. One
  symmetry for point 1 and a different one for point 2 can land on the same corner by coincidence. It doesn't on
  your input (the assert passes), but adding point 3 to the intersection costs nothing and removes the doubt.
- **Locating the corner and then going back to diamonds is a detour.** Once you have `dx, dy` for every node,
  you're one step from the answer: the local frame and the puzzle's frame differ by one of 8 rotations/reflections
  plus a translation. Find the one that maps 1, 2 and 3 with the *same* translation, then apply it to the target.
  `offsets` and the set intersections are no longer needed.
- **Naming:** `dx` is really the distance from the A–B edge, and `dy` the distance along it. Calling them
  `(u, v)`, the grid-local coordinates, makes the formulas easier to check. `possible_offsets` is the 8 symmetries,
  so name it that.
- **Duplicated parsing.** Both parts build `edges` the same way. Move it into a `parse` function.

## Alternative

The idea: give every node local grid coordinates once, from two BFS runs. Both parts then become lookups in that
frame.

```python
from collections import defaultdict, deque
from collections.abc import Callable
from operator import itemgetter

from itrx import Itr

type Point = tuple[int, int]
type Symmetry = Callable[[int, int], Point]

SYMMETRIES: list[Symmetry] = [
    lambda u, v: (u, v),
    lambda u, v: (-u, v),
    lambda u, v: (u, -v),
    lambda u, v: (-u, -v),
    lambda u, v: (v, u),
    lambda u, v: (-v, u),
    lambda u, v: (v, -u),
    lambda u, v: (-v, -u),
]


def parse(raw_data: str) -> dict[str, set[str]]:
    adj = defaultdict(set)
    for a, b in (
        Itr(raw_data.splitlines())
        .map(lambda line: line.split("-"))
        .flat_map(lambda parts: ((parts[0], r) for r in parts[1].split(",")))
    ):
        adj[a].add(b)
        adj[b].add(a)
    return adj


def bfs(adj: dict[str, set[str]], start: str) -> dict[str, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        new = Itr(adj[node]).filter(lambda n: n not in dist).collect(list)
        dist.update(dict.fromkeys(new, dist[node] + 1))
        queue.extend(new)
    return dist


def local_frame(adj: dict[str, set[str]]) -> tuple[dict[str, Point], int]:
    """Grid coordinates of every node, with corner a at (0, 0) and its neighbour corner b at (side, 0)."""
    a, *others = Itr(adj.items()).filter(lambda kv: len(kv[1]) == 2).map(itemgetter(0))
    da = bfs(adj, a)
    b = Itr(others).min(key=da.__getitem__)
    db = bfs(adj, b)
    side = da[b]
    return {n: ((da[n] - db[n] + side) // 2, (da[n] + db[n] - side) // 2) for n in adj}, side


def part1(raw_data: str) -> str:
    frame, side = local_frame(parse(raw_data))
    return Itr(frame.items()).filter(lambda kv: kv[1] == (side // 2, side // 2)).map(itemgetter(0)).next()


def part2(raw_data: str, points: dict[str, Point], target: str) -> Point:
    frame, _ = local_frame(parse(raw_data))

    def offsets(sym: Symmetry) -> set[Point]:
        return (
            Itr(points.items())
            .map(lambda kv: (kv[1], sym(*frame[kv[0]])))
            .map(lambda pq: (pq[0][0] - pq[1][0], pq[0][1] - pq[1][1]))
            .collect(set)
        )

    sym = Itr(SYMMETRIES).filter(lambda s: len(offsets(s)) == 1).next()
    ((dx, dy),) = offsets(sym)
    x, y = sym(*frame[target])
    return x + dx, y + dy
```

This gives 6 / 1480 / (12, 22) / (38, 37) and runs in about 70ms in total, roughly 17× faster. Ruff and ty are
clean. It also runs on the example for part 2, because nothing assumes the side is 40.

Why this shape:

- **BFS returns a distance map.** "How far is everything from here?" is what BFS computes anyway. Asking it
  "how far is X from here?" over and over throws that work away. With the map, two BFS runs replace about 12.
- **The local frame does the geometry.** With `da = u + v` and `db = (side − u) + v`, you get `u = (da − db + side)/2`
  and `v = (da + db − side)/2`. That's your `dx, dy` idea, applied to every node in one dict comprehension.
- **Part 1 becomes a lookup.** The centre is the node at local `(side/2, side/2)`. Peeling still works, but with
  the frame already built it's one line, and part 1 shares code with part 2.
- **Choose the symmetry; don't intersect sets.** The puzzle's frame is `sym(local) + translation` for exactly one
  `sym`. Under the right `sym`, every known point gives the same translation (`len(offsets(s)) == 1`). Under a wrong
  one they differ. Three points that don't lie on a line always pick out a single symmetry. Two points can leave it
  ambiguous, for example when they differ along only one axis.
- **Choose the adjacent corner; don't assume it.** `min(key=da.__getitem__)` over the other corners always returns
  one at distance `side`.
- **What I kept from yours:** the corner insight and its formula, the degree-2 test for finding corners, and the
  set-of-offsets check that agrees with your final intersection step.

## `itrx` feedback

- **No `all_equal`.** "Does every point give the same translation?" became `collect(set)` then `len(...) == 1`, which
  is the standard trick but not obvious. Rust's itertools has `all_equal()`, and more-itertools has `all_equal`.
  Something like `Itr.all_equal()`, plus maybe `Itr.exactly_one()` (it would replace `((dx, dy),) = ...`), would read
  better.
- **Building an adjacency dict.** You can do it as a chain:
  `flat_map(lambda e: (e, e[::-1])).groupby(itemgetter(0)).map(lambda kg: (kg[0], {b for _, b in kg[1]})).collect(dict)`.
  But it sorts all 6,560 directed edges and then has to unpick the grouped tuples, so the plain `for` loop is
  clearer. A `into_group_map(key, value)` that collects into `dict[K, list[V]]` without sorting (as in Rust
  itertools) would close that gap.
- **`flatten` loses the element type.** Its signature is `def flatten[U](self) -> Itr[U]`, but `U` isn't tied to
  `T`, so ty sees `Unknown` from that point onwards. That's why part 1 can return a `str` annotated as `int`
  without ty noticing. An overload for `Itr[Iterable[U]]` would fix it.
- **`find` returns `T | None`** again forced `filter(...).map(itemgetter(0)).next()` in part 1. That's the same
  point as day 4: a raising `first(predicate)` would help.
