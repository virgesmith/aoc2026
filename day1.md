# Day 1 — review and alternative

## Review of `day1.py`

**Verdict: correct and already idiomatic.** Both parts are a single `itrx` chain. The example gives 186276 / 193050
as expected. Ruff and ty are clean.

### Correctness and edge cases

- **Ties at the cut-off.** `value_counts()` is `Counter.most_common()`, and that orders equal counts by *first
  appearance*. If the 3rd and 4th most common values had the same count, part 1 would quietly pick whichever turned
  up first in the input, and part 2 (via `take_last`) whichever turned up last. In the example the counts are
  6, 5, 4, 3, 2, 1, so there are no ties. The puzzle presumably guarantees this for the real input too. It's worth
  knowing that this is where the answer would turn ambiguous, but it isn't worth guarding against
  (no defensive code).
- **`day1.txt` is missing from the working tree.** The module reads it at import, so `uv run day1.py` currently
  crashes before anything runs. `uv run day 1` re-fetches it only if it's missing, so that's safe to run once. I
  haven't run it. Because the file is missing, I couldn't check the real input for ties either.

### Complexity

Counting is O(n). `most_common()` sorts the k distinct values, O(k log k). `take_last(3)` goes through a
`deque(maxlen=3)`, so it holds only three items. That is already optimal for one pass. `heapq.nlargest` would avoid
the full sort, but k is tiny here, so it would add code for no measurable gain.

### Clarity

- `part1` and `part2` are the same chain apart from `take` vs `take_last`. Pulling out the shared part means the one
  difference between the two parts is the only thing that reads differently.
- Map to the value (`itemgetter(0)`) *before* slicing, not after. Then the shared helper returns "values, most
  common first", a meaningful thing that you can name, instead of `(value, count)` pairs.
- `split()` over `splitlines()` is a small robustness win: it ignores blank lines and stray whitespace. You get that
  for free, so it doesn't count as defensive code.

## Alternative

```python
from operator import itemgetter
from pathlib import Path

from itrx import Itr

test_data = """..."""  # unchanged

data = Path("./day1.txt").read_text()


def by_frequency(raw_data: str) -> Itr[int]:
    return Itr(raw_data.split()).map(int).value_counts().map(itemgetter(0))


def part1(raw_data: str) -> int:
    return by_frequency(raw_data).take(3).prod()


def part2(raw_data: str) -> int:
    return by_frequency(raw_data).take_last(3).prod()
```

Why:

- **`by_frequency` returns an `Itr`, not a tuple.** It stays lazy at the edge, and each part chooses how much of it
  to consume. `value_counts` is eager inside, but the caller doesn't need to know that.
- **`Path.read_text()`** does in one expression what the `with ... open()` block does in three lines. That block
  comes from the template in `src/aoc2026/template.py`, so the template is the place to change it if you agree.

This is a refactor, not a different algorithm. Your solution was already the right one.

## `itrx` feedback

- **Taking the key from a pair is a common pattern.** `value_counts().map(itemgetter(0))` is how you get "values by
  frequency". A `keys()` / `values()` pair (or `firsts()` / `seconds()`) on `Itr[tuple[K, V]]` would read better
  and remove the `operator` import. `unzip()` technically works, but it tees both halves just to discard one.
- **Make the tie order visible.** The `value_counts` docstring does say "ties are ordered by first appearance". It's
  worth also noting that `take_last` on the result therefore picks the *last-appearing* of tied values. That
  consequence is easy to miss.
