# Day 5 — review and alternative

## Review of `day5.py`

**Verdict: correct, and part 2 is modelled the right way. Part 2 does more work than it needs to, and part 1
enumerates button sequences when only the values they produce matter.** The four answers match your comments
(4268 / 19096 / 35332647 / 40829482), and the file runs in about 0.2s. `ty` passes. `ruff check` fails on one
thing: import order (I001, fixable with `--fix`). So the pre-commit hook would block the commit.

### What you got right

- **Part 2 treats the problem as reachability, not as sequences.** The puzzle sounds like it is about sequences of
  button presses, but the display holds only one value at a time, so what happens next depends only on that value.
  That makes it a graph search over at most 10,000 states. The 4-digit cap is what keeps the state set finite.
  Enumerating sequences could never finish, and you saw that.
- **`apply` is kept separate from the search,** and both parts share it. Each part only decides *which* states to
  visit.
- **`results` is a set from the start,** so duplicate values, which are very common here (`[9][bksp]` and
  `[bksp][bksp]` both reach 0), are dropped at once. Starting it at `{0}` is harmless, because 0 adds nothing to a
  sum.

### Correctness and edge cases

- **An unknown label is silently ignored.** `apply` falls through every branch and returns `result` unchanged.
  If a later day adds a `[+3]` button, you'll get a wrong answer and no error. Dispatching once at parse time with
  a `raise` at the end (see the alternative) turns that into a crash on the first line.
- **Digit buttons assume one digit.** `result * 10 + int(inst)` is only right for `[0]`–`[9]`. Your input only has
  single digits, so this is fine, but `int(f"{result}{inst}")` costs nothing and also handles `[12]`. Likewise,
  `inst[0]` / `inst[3]` in `->` assume one digit each side, and `a, b = inst.split("->")` doesn't.
- **`isnumeric()` is too broad.** It accepts `"½"` and `"²"`. Use `isdigit()` (or `isdecimal()`).
- **`if result:` in `bksp` isn't needed:** `0 // 10 == 0`.
- **`oct(result)[2:]`** works, but `f"{result:o}"` says what it does without slicing off the `0o` prefix.

### Complexity

- **Part 2 expands every state in every round.** Each pass of the `while` loop presses every button on *every*
  value in `results`, including the ones expanded in earlier rounds. The search takes 12 rounds on your input and
  15 on the example, so most of the work is repeated. Standard BFS keeps a **frontier**, the values that are new
  this round, and expands only that. Then each state is expanded exactly once: O(N·k) instead of O(R·N·k), for N
  states, k buttons and R rounds. On your input part 2 drops from ~124ms to ~18ms.
- **Part 1 enumerates k + k² + k³ sequences** (819 for 9 buttons) and replays each one from 0. The same BFS,
  stopped after 3 levels, expands only *distinct* values: 1 + 3 + 14 states, which reach 70 new ones at the third
  level. Both are fast at depth 3. The point is that one search answers both parts, as the alternative shows.
- **`process` in part 2 returns `previous` when a press would overflow.** That re-adds a value that is already in
  the set. It's correct, but what it means is "that button can't be pressed", which is a `filter`.

### `itrx` usage and clarity

- **The loop in part 1's `process` is a fold**: `Itr(seq).fold(0, apply)`. This is the most useful idiom to take
  from today. "Start at x, apply each step in turn" is always `fold`.
- **`.for_each(results.add)` builds a set by side effect** across three separate chains. `flat_map` over the
  lengths, then `unique().sum()`, does it in one chain. You don't need the `range(1, 4)` loop or the mutable set.
  Using `Itr` today, with only those two changes:

  ```python
  def part1(raw_data: str) -> int:
      insts = parse(raw_data)
      return (
          Itr(range(1, 4))
          .flat_map(lambda i: product(insts, repeat=i))
          .map(lambda seq: Itr(seq).fold(0, apply))
          .unique()
          .sum()
      )
  ```

  (This gives 4268 / 19096.) It still uses `itertools.product`, because `Itr.product` has no `repeat`: see
  below.
- **The nested `for` loops in part 2** build `results × insts`. That is `Itr(results).product(insts)`, which is
  the one place where today's `Itr.product` fits as it is.
- **Parsing**: three `replace`s and a `split` comes down to `raw.strip()[1:-1].split("] [")`. It strips the outer
  brackets, then splits on the separator.
- **Types**: `parse`, `apply` and both `process` functions have unannotated parameters. `ty` doesn't complain, but
  AGENTS.md asks for full annotations. `parse` returns `list[str]`, and `apply` is `(int, str) -> int`.

## Alternative

```python
type Button = Callable[[int], int]


def button(label: str) -> Button:
    match label:
        case "oct":
            return lambda n: int(f"{n:o}")
        case "bksp":
            return lambda n: n // 10
        case _ if label.isdigit():
            return lambda n: int(f"{n}{label}")
        case _ if label.startswith("*"):
            k = int(label[1:])
            return lambda n: n * k
        case _ if label.startswith("/"):
            k = int(label[1:])
            return lambda n: n // k
        case _ if "->" in label:
            a, b = label.split("->")
            return lambda n: int(str(n).replace(a, b))
    raise ValueError(label)


def parse(raw_data: str) -> tuple[Button, ...]:
    return Itr(raw_data.strip()[1:-1].split("] [")).map(button).collect()


def frontiers(buttons: tuple[Button, ...], limit: float = math.inf) -> Iterator[set[int]]:
    seen, frontier = {0}, {0}
    while frontier:
        yield frontier
        frontier = (
            Itr(frontier).product(buttons).starmap(lambda n, b: b(n)).filter(lambda n: n < limit).collect(set) - seen
        )
        seen |= frontier


def part1(raw_data: str) -> int:
    return Itr(frontiers(parse(raw_data))).take(4).flatten().sum()


def part2(raw_data: str) -> int:
    return Itr(frontiers(parse(raw_data), 10_000)).flatten().sum()
```

It gives the same four answers, with ruff and ty clean. Part 1 takes 0.1ms and part 2 18ms.

Why this shape:

- **Parse each label into a function once.** `button` turns a label into an `int -> int` closure, so the search
  only ever sees `Button`s and never looks at strings again. Parsing is separate from solving, and an unknown label
  fails at parse time instead of becoming a silent no-op. `match` with guards reads as a table of cases. Note the
  `k = ...` binding before each lambda: each closure captures its own `k`, so the late-binding problem from day 4
  doesn't come up.
- **One generator, both parts.** `frontiers` yields the values first reached after 0, 1, 2, … presses. Each
  frontier excludes everything seen before, so the frontiers are **disjoint**. Then summing all of them is the same
  as summing the distinct values. Part 1 is "the first 4 frontiers" (0 to 3 presses). Part 2 is "all frontiers,
  with a cap". The difference between the parts comes down to `take(4)` and `limit`.
- **The cap is a `filter`.** A press that would go past 4 digits can't be made, so that state is dropped. There's
  no "return previous". `limit` defaults to `math.inf`, so part 1 has no cap without needing a special case.
- **`seen, frontier = {0}, {0}`, not `seen = frontier = {0}`.** With the chained assignment, both names point to
  one set. Then `seen |= frontier` would grow the first set that was yielded. Here it would happen to give the
  right answer, because `flatten` has already used up each frontier before the generator resumes. But
  `.take(4).collect()` would then show a wrong first level. This is a quiet aliasing bug, worth knowing about.
- **Why a generator and not a chain:** the BFS needs state (`seen`) that is carried from one round to the next.
  `itrx` has no constructor for "unfold from a seed", so a `while` loop in a generator is the honest way to write
  it. Everything downstream is a chain. See the feedback below.
- **What I kept from yours:** the model (a search over display values, capped at 10,000) and the semantics of
  every button. Only how the states are visited changed.

## `itrx` feedback

### `product`

`Itr.product(other)` covers one case: self × exactly one other iterable. Today it fit once, `states × buttons`,
and was missing in the other place you needed it: `product(insts, repeat=i)`. Suggestions, roughly by value:

1. **Add `repeat`, keyword-only.** `Itr(insts).product(repeat=3)` is the commonest AoC use (every sequence of n
   presses, every n-bit mask, every cell offset in `product((-1, 0, 1), repeat=2)`). It can't be written with the
   current signature without repeating `self`, and `self` is single-pass, so `Itr(xs).product(xs, xs)` needs
   `xs` to be a re-iterable that you name twice.
2. **Accept several iterables, `*others`, with overloads to keep the tuple types.** I checked with `ty` that this
   overload set gives exact types for the common arities and falls back cleanly:

   ```python
   @overload
   def product(self, *, repeat: int) -> "Itr[tuple[T, ...]]": ...
   @overload
   def product[U](self, other: Iterable[U], /) -> "Itr[tuple[T, U]]": ...
   @overload
   def product[U, V](self, other1: Iterable[U], other2: Iterable[V], /) -> "Itr[tuple[T, U, V]]": ...
   @overload
   def product(self, *others: Iterable[Any], repeat: int = 1) -> "Itr[tuple[Any, ...]]": ...
   def product(self, *others: Iterable[Any], repeat: int = 1) -> "Itr[tuple[Any, ...]]":
       return Itr(itertools.product(self._it, *others, repeat=repeat))
   ```

   The revealed types are `Itr[tuple[str, ...]]`, `Itr[tuple[str, int]]`, `Itr[tuple[str, int, float]]`, and then
   `tuple[Any, ...]` for 3 or more others. One thing to note on compatibility: the `/` makes `other`
   positional-only, which breaks any caller that wrote `product(other=...)`. Leave out the `/` on the 1-arg
   overload if that matters.
3. **Document that it materialises everything.** `itertools.product` turns every input into a tuple before
   yielding anything. So `Itr(count()).product("ab")` hangs, which surprises people in a library whose methods are
   otherwise lazy. One line in the docstring would do.
4. **Maybe: lengths 1 to n.** "All sequences of 1 to n presses" (part 1) is `flat_map(lambda i: ...product(repeat=i))`.
   This would only be worth adding if it keeps coming up. As today shows, the better algorithm usually avoids
   enumerating sequences altogether.

### Others

- **`starmap` loses all types.** `Callable[..., U]` means `.product(buttons).starmap(lambda n, b: b(n))` is
  `Itr[Any]`, and so everything after it is unchecked. This matters more as `product` grows, because its output is
  always tuples. A self-typed overload fixes the 2-tuple case (checked with `ty`, which reveals `Itr[int]`):

  ```python
  @overload
  def starmap[A, B, U](self: "Itr[tuple[A, B]]", func: Callable[[A, B], U]) -> "Itr[U]": ...
  @overload
  def starmap[U](self, func: Callable[..., U]) -> "Itr[U]": ...
  ```

- **No way to unfold from a seed.** `frontiers` had to be a hand-written generator, because nothing in `itrx`
  builds an iterator from a state and a step function. Rust has `iter::successors(first, f)`, which stops when `f`
  returns `None`. Haskell's `iterate` is the infinite version. As a static constructor, the BFS would become
  `Itr.successors((seen, frontier), step).map(...)`. Fixed-point loops ("repeat until nothing changes") come up in
  AoC about every other year, so this is the most useful gap today.
