from itertools import product
from pathlib import Path

from itrx import Itr

test_data = "[9] [*9] [/2] [1->9] [oct] [bksp]"

with Path("./day5.txt").open() as fd:
    data = fd.read()


def parse(raw_line: str):
    return raw_line.strip().replace("] [", ",").replace("[", "").replace("]", "").split(",")


def apply(result: int, inst: str) -> int:
    match inst:
        case "oct":
            result = int(oct(result)[2:])
        case "bksp":
            result //= 10
        case _ if inst.isnumeric():
            result = result * 10 + int(inst)
        case _ if inst.startswith("*"):
            result *= int(inst[1:])
        case _ if inst.startswith("/"):
            result //= int(inst[1:])
        case _ if "->" in inst:
            result = int(str(result).replace(inst[0], inst[3]))
    return result


def part1(raw_data: str) -> int:
    insts = parse(raw_data)
    results = {0}

    def process(seq: tuple[str, ...]) -> int:
        result = 0
        for inst in seq:
            result = apply(result, inst)

        return result

    Itr(range(1, 4)).map(lambda i: Itr(product(insts, repeat=i)).map(process).for_each(results.add)).consume()

    return sum(results)


def part2(raw_data: str) -> int:
    insts = parse(raw_data)
    results = {0}

    def process(result, inst) -> int:
        previous = result
        result = apply(result, inst)
        return result if result < 10000 else previous

    while True:
        new_results = set()
        Itr(results).product(insts).starmap(process).for_each(new_results.add)
        previous_size = len(results)
        results |= new_results
        if len(results) == previous_size:
            break
    return sum(results)


if __name__ == "__main__":
    print(part1(test_data))  # 4268
    print(part1(data))  # 19096

    print(part2(test_data))  # 35332647
    print(part2(data))  # 40829482
