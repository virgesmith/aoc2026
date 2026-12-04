# Day 4 — review and alternative

## Review of `day4.py`

**Verdict: correct, and the core idea is the right one. Some of the code around it can go.** The example gives 16,
and your real answers are 7904 and 1613. Ruff and ty are clean, and the whole file runs in under 10ms.

### The core idea is the best part

You test a candidate period `n` by splitting the code into its `n` residue classes, `code[i::n]`, and checking
that each class holds at most one symbol once the `?`s are removed. That is the right test, and it is easy to get
wrong. The obvious version compares neighbours: "for every `i`, `code[i]` matches `code[i + n]`, where `?` matches
anything". That is **wrong**, because a wildcard match isn't transitive. In `r?v` with `n = 1`, `r` matches `?` and
`?` matches `v`, yet `r ≠ v`. The pairwise check accepts it anyway. On your input it gives 6200 for part 1, where
the right answer is 7904, and raises no error. Looking at a whole residue class at once avoids this, because the
class has to agree as a group.

The same non-transitivity is why the usual linear-time tool doesn't help here. Without wildcards you'd find the
smallest period with the KMP failure function or the Z-algorithm in O(L). Both depend on matching being transitive,
so with `?` they give wrong answers. Your test is worst-case O(L) per candidate, so O(L·p) overall, where p is the
answer. `all` stops at the first class that fails, so in practice almost every wrong `n` is rejected at once. Part 2
(L ≈ 20k, p = 1613) takes about 3ms. There is no need to be cleverer.

One more thing that's easy to miss: the period needn't divide the length (`rgbrgbrgbr` has length 10 and period 3).
So you can't restrict the candidates to divisors, and you were right not to.

### Clarity

- **`lambda i: i <= 1`**: here `i` is a count of distinct symbols, but the line before uses `i` as an index. Use a
  name that says what it is, or fold the comparison into the first lambda (below).
- **`n=n` in the lambda** is the usual fix for late-binding closures in a loop. It isn't needed here, because `all`
  uses up the lambda before `n` changes. It's a sign that the loop wants to be a chain: once `n` is a function
  parameter, the problem goes away.
- **`check` returns a period, not a yes/no.** `period` says what it returns. `check` also doesn't need to be nested
  inside `solve`: it uses nothing from `solve`'s scope.
- **`return 0` can't be reached** except for an empty line, because `n = len(code)` always fits (every class then
  has one character). Your input has no empty lines, the shortest is 2 characters.
- **The `#` comments** after `print(part1(data))` and both part 2 lines are missing their values: 7904, 16 (if
  that's the expected example answer) and 1613.

### Part 2

- **`Itr([codes])`** wraps one string in a one-item iterator so that `solve` can map over it and sum the result.
  That's a sign `solve` is at the wrong level. If the per-code function lives at module level, part 1 maps it over
  the lines and part 2 just calls it once.
- **`reduce(add)` on strings is quadratic.** Every `+` copies the string built so far. CPython's in-place trick for
  `s += t` doesn't apply when the call goes through `operator.add`. With 4000 lines that's about 40M characters
  copied. It still takes milliseconds here, but `"".join(...)` (or `raw_data.replace("\n", "")`) is the standard
  idiom and is linear. If you want to stay inside `itrx`, `collect` takes any callable, so
  `Itr(lines).collect("".join)` works.

## Alternative

```python
def period(code: str) -> int:
    def fits(n: int) -> bool:
        return Itr(range(n)).all(lambda i: len(set(code[i::n]) - {"?"}) <= 1)

    return Itr(range(1, len(code) + 1)).filter(fits).next()


def part1(raw_data: str) -> int:
    return Itr(raw_data.splitlines()).map(period).sum()


def part2(raw_data: str) -> int:
    return period(raw_data.replace("\n", ""))
```

This gives 16 / 7904 / 16 / 1613. Ruff and ty are clean, and it runs as fast as yours.

Why this shape:

- **The search is a chain too.** "The first `n` that fits" is `filter(fits).next()`. The `for`/`return` loop, the
  `n=n` capture and the dead `return 0` all go. `next()` raises `StopIteration` if nothing fits. That can only
  happen for an empty code, and since that would be a parsing bug, failing loudly is better than summing a 0.
- **`fits` names the predicate.** The chain then reads as the puzzle does: the smallest period such that every
  residue class is consistent.
- **One function, two callers.** Part 1 maps `period` over the lines and part 2 calls it on the joined string. No
  wrapping.
- **What I kept from yours:** the residue-class test itself, unchanged. It's the part that matters, and it is
  already as clear as it can be.

## `itrx` feedback

- **`find` returns `T | None`**, so with ty it's awkward exactly where you know a match exists. That's why I used
  `filter(...).next()`. A `first(predicate)` that raises on no match, the counterpart to `find`, would read better.
- **String joining.** `reduce(add)` was the natural thing to reach for because nothing in `itrx` says "join". This
  is worth documenting: `collect` already does it (`collect("".join)`). Its return type is `Any`, though, so a typed
  `join(sep)` for `Itr[str]` would be worth having.
