# Day 2 — review and alternative

## Review of `day2.py`

**Verdict: correct.** Both examples (16, 32) match, and so do your real answers. Ruff and ty are clean. Your
part 2 ordering is in fact the provably optimal one (proof below). Most of the improvement on offer is in
*knowing* that it's optimal, which then lets you skip the simulation.

### Correctness and edge cases

- **Part 1.** The fold keeps an *absolute* position and takes `(m[c] - pos) % 6`. That works because `pos % 6` is
  always the current colour, so you never need a separate "where am I on the wheel" variable. `delta or 6` turns a
  same-colour move into a full lap. Good.
- **Part 2.** Grouping by colour in the order `r v b g y o` gives the maximum. I checked it by brute force against
  every permutation of 400 random strings of up to 7 characters, and it agrees every time. `cn.get(c, 0)` handles
  missing colours (your real input has no `y`). Empty input gives 0.
- Your answers are right, but `day2.py` doesn't say *why* this order is optimal. The argument is the transferable
  part, so it's set out below.

### Complexity

Both parts are O(n). Part 2 builds the rearranged string with `+=` in a loop. CPython usually optimises that to
amortised O(n), but it's an implementation detail you shouldn't rely on. In any case it isn't the clearest way to
say "sort by this order".

### `itrx` usage and clarity

- **Parsing is mixed into the solving.** `step` does the colour lookup (`m[c]`) *and* the movement. Mapping to
  indices first (`.map(COLOURS.index)` or `.map_dict(m)`) keeps `step` pure arithmetic on ints.
- **`step` has no annotations.** The conventions ask for full annotations. ty doesn't flag this because it treats
  unannotated parameters as `Unknown`, so a passing `ty` doesn't prove the convention holds.
- **`pos += ...; return pos`** reassigns a parameter just to return it. A single `return pos + ...` is more direct.
- **The part 2 loop is a sort.** `"".join(Itr(raw_data).sorted_by("rvbgyo".index))` replaces `value_counts`, the
  dict and the loop. The order string doubles as the sort key.
- **Name.** `cn` → `counts`.

## Why `r v b g y o` is optimal

The total distance is the final absolute position. Write it as **6·W + c_last**, where `c_last` is the index of the
last colour and W is the number of steps that *wrap* (land on or pass `r`).

1. A step from colour `a` to colour `b` wraps exactly when `b ≤ a`. Same colour counts as a full lap; moving to a
   lower index wraps past `r`.
2. You start on `r` (index 0). If any non-`r` colour is present, the sequence of indices must *rise* at least once,
   and a rise never wraps. So W ≤ n − 1.
3. W = n − 1 means exactly one rise: all the `r`s first, one jump up, then non-increasing indices to the end.
   `c_last` is then the smallest index after the jump. The best you can do is put every `r` before the jump, which
   makes `c_last` the **lowest non-`r` colour present**.
4. Giving up one more wrap costs a full 6 and gains at most 5 in `c_last`, so it never pays off.

So the maximum is **6(n − 1) + (lowest non-`r` index present)**, or 6n if the input is all `r`. "Non-increasing
after the jump, starting with `r`s" is exactly the order `r v b g y o`, which is what you chose.

## Alternative

```python
from pathlib import Path

from itrx import Itr

COLOURS = "roygbv"

test_data1 = "obbvb"
test_data2 = "rybryb"

data = Path("./day2.txt").read_text().strip()


def part1(raw_data: str) -> int:
    def step(pos: int, colour: int) -> int:
        return pos + ((colour - pos) % 6 or 6)

    return Itr(raw_data).map(COLOURS.index).fold(0, step)


def part2(raw_data: str) -> int:
    # Max walk = 6 per step, minus one lap, plus the lowest non-r colour index (proof in day2_ai.md).
    # Chaining 6 covers the all-r (and empty) case: every step is then a full lap.
    lowest = Itr(raw_data).map(COLOURS.index).filter(bool).chain([6]).min()
    return 6 * (len(raw_data) - 1) + lowest
```

Why this, and not the obvious tidy-up of your version:

- **Part 2 doesn't simulate at all.** Once you know the shape of the optimal order, the answer depends only on n and
  one minimum. It still takes one O(n) pass, but there's no sort, no rearranged string and no second walk.
- **`.filter(bool)` drops index 0 (`r`).** It's terse. It works because `r` is the only falsy index. If that reads as
  too clever, `.filter(lambda i: i > 0)` says the same thing explicitly.
- **`.chain([6])` acts as a sentinel** instead of an `if` for "no other colours". It works because 6 ≡ 0 (`r`) on
  the wheel, so the formula then gives 6n. It also makes empty input return 0, matching part 1.
- **The middle ground** if you'd rather keep the simulation, since it is easier to trust without the proof:

  ```python
  def part2(raw_data: str) -> int:
      return part1("".join(Itr(raw_data).sorted_by("rvbgyo".index)))
  ```

  This is your algorithm in one line. Both versions give 32 / 6247.

## `itrx` feedback

- **`sorted_by(key_string.index)`** is a neat way to sort by an explicit order, but it does an O(k) `.index` per
  item. A `sorted_by` that accepts an order sequence, or an `Itr.sort_order("rvbgyo")` helper, would be both nicer
  and O(1) per item. That's minor, though.
- **`min` with a default.** Part 2 uses `.chain([6]).min()` as a sentinel. `Itr.min(default=...)`, matching the builtin
  `min(..., default=)`, would say this directly and wouldn't rely on knowing that 6 ≡ 0.
