import argparse
import datetime
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

TEMPLATE = '''from pathlib import Path

from itrx import Itr

test_data = """
"""

with Path("./day{n}.txt").open() as fd:
    data = fd.read()


def part1(raw_data: str) -> int:
    pass


def part2(raw_data: str) -> int:
    pass


if __name__ == "__main__":
    print(part1(test_data))  #
    # print(part1(data))  #

    # print(part2(test_data))  #
    # print(part2(data))  #
'''


def fetch_input(year: int, day: int) -> str:
    session = os.environ.get("AOC_SESSION")
    if not session:
        sys.exit("AOC_SESSION not set in .env, skipping input fetch")
    response = requests.get(
        f"https://adventofcode.com/{year}/day/{day}/input",
        cookies={"session": session},
        headers={"User-Agent": "aoc-input-fetcher"},
        timeout=30,
    )
    if response.status_code == 404:
        sys.exit(f"{year} day {day} not unlocked yet")
    if not response.ok:
        sys.exit(f"Failed to fetch input (HTTP {response.status_code}) - AOC_SESSION probably wrong or expired")
    return response.text


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold an AoC day: create dayN.py and download dayN.txt")
    parser.add_argument("day", type=int, help="puzzle day (1-25)")
    parser.add_argument("--year", type=int, default=datetime.date.today().year, help="puzzle year (default: current)")
    args = parser.parse_args()

    year, day = args.year, args.day

    code_file = Path(f"./day{day}.py")
    if code_file.exists():
        print(f"{code_file} already exists, skipping")
    else:
        code_file.write_text(TEMPLATE.format(n=day))
        print(f"created {code_file}")

    # only download once - AoC asks that inputs aren't re-requested unnecessarily
    input_file = Path(f"./day{day}.txt")
    if input_file.exists():
        print(f"{input_file} already exists, skipping")
    else:
        input_file.write_text(fetch_input(year, day))
        print(f"downloaded {input_file}")


if __name__ == "__main__":
    main()
