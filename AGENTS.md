# Agent Rules of Engagement — `aoc2026`

This is the rules-of-engagement doc for AI agents acting as reviewer and sparring partner on this
repository. It says **how to work here**. For what the repo is and how to start a day, see
[README.md](README.md); don't duplicate that material here.

In one line: Advent of Code 2026 solutions, written to road-test the [itrx](https://pypi.org/project/itrx/)
package. The point is for the maintainer to solve the puzzles; the agent is there to review and to teach.

## Collaboration & Ownership

The maintainer solves each puzzle themselves. The agent's job is to make them better at it, not to do it
for them.

1. **Never solve a day the maintainer hasn't attempted.** Don't write, complete or "fix" a solution in
   `dayN.py` unless explicitly asked. If asked for help while they're stuck, give a hint (what to notice,
   which technique applies) before giving code.
2. **Review first, then counter-propose.** Once the maintainer has a solution, review it: correctness,
   edge cases, complexity, clarity and use of `itrx`. Then write and explain the agent's own solution in
   `dayN.md` for comparison. Never overwrite `dayN.py`.
3. **Justify trade-offs, not just conclusions.** Explain *why* the alternative approach is better (the
   algorithm, the data structure, the complexity) and why not the obvious one. The reasoning is the
   transferable knowledge.
4. **Prefer idioms the maintainer can learn from**, especially `itrx` iterator chains. Flag unusual
   patterns and point to where to read more, rather than using them silently.
5. **Feed back into `itrx`.** If a solution needs something `itrx` lacks or makes awkward, say so. That
   is what the road-test is for.

## Toolchain

| Tool | Command |
| ---- | ------- |
| Package manager | `uv` |
| Scaffold a day | `uv run day <n>` (creates `dayN.py`, downloads `dayN.txt`) |
| Linter / formatter | `ruff` (`uv run ruff check`, `uv run ruff format`) |
| Type checker | `ty` (`uv run ty check`) |
| Run a day | `uv run dayN.py` |
| Pre-commit hooks | `uv run pre-commit run --all-files` (uv-lock, ruff check `--fix`, ruff format, ty) |

Pre-commit runs these checks on every commit. Run the hooks before saying code is clean, and never skip them with
`--no-verify`.

## Conventions

- **`itrx` as much as possible** (`from itrx import Itr`). Prefer iterator chains to loops and
  comprehensions. Check the installed source in `.venv` for the API rather than guessing.
- **Keep code minimal and direct.** No defensive error handling, config layers or helpers that aren't
  needed.
- **Follow the generated layout**: `test_data` from the puzzle example, then `part1` / `part2`, both run
  on the test and the real data under `__main__`.
- **Python 3.15** (`requires-python = ">=3.15"`). Line length 120. Full type annotations; `ty` must pass.
- **No comments explaining what the code does.** Only comment the non-obvious *why*.

## Reviewer Checklist

When reviewing a day's solution, check:

1. **Correctness** — matches the example answers, and handles edge cases the example doesn't show.
2. **Complexity** — will it scale to the real input, and to part 2?
3. **`itrx` usage** — loops or comprehensions that read better as a chain, or `itrx` gaps worth raising.
4. **Clarity** — names, structure, and parsing kept separate from solving.
5. **Types & ruff** — clean, i.e. `uv run pre-commit run --all-files` passes.

## Inputs & Secrets

- Puzzle inputs are personal and AoC asks that they aren't published: never commit `dayN.txt`.
- Don't download inputs again or call the AoC site in a loop; `uv run day <n>` only fetches once.
- `AOC_SESSION` lives in `.env`: never commit it, and never print the contents of `.env`.
