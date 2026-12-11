import os
from pathlib import Path
from time import perf_counter
from typing import Literal
import re

timer_script_start = perf_counter()
SCRIPT_PATH = Path(os.path.realpath(__file__))
INPUT_PATH = (
    SCRIPT_PATH.parent.parent
    / "inputs"
    / Path(SCRIPT_PATH.parent.name, SCRIPT_PATH.stem + ".txt")
)
DIRECTIONS = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)][::2]


def add(*ps):
    return tuple(map(sum, zip(*ps)))


INF = float("inf")
timer_parse_start = perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    lines = file.read().splitlines()

runnable_lines = [line.split(" = ")[1] + " else acc" * ("if" in line) for line in lines]

timer_parse_end = timer_part1_start = perf_counter()
############################## PART 1 ##############################
p1 = 0

acc = 2026
running_results = []
for line in runnable_lines:
    acc = eval(line.replace("acc", str(acc)))
    running_results.append(acc)
p1 = acc
print("Part 1:", p1)
timer_part1_end = timer_part2_start = perf_counter()


############################## PART 2 ##############################
COND_LINE = re.compile(r"^(.*) if acc ([<>]) (-?\d+)$")
ADD_STMT = re.compile(r"^acc \+ (-?\d+)$")
RSUB_STMT = re.compile(r"^(-?\d+) - acc$")

class Rule:
    def __new__(cls, line):
        if cls is Rule:
            line = line.removeprefix("acc = ")
            if m := COND_LINE.match(line):
                if m.group(2) == "<":
                    return super().__new__(LtRule)
                else:
                    return super().__new__(GtRule)
            if ADD_STMT.match(line):
                return super().__new__(AddRule)
            if RSUB_STMT.match(line):
                return super().__new__(SubRule)
            raise ValueError(f"Failed to dispatch {line!r}")
        return super().__new__(cls)

    def apply_ranges(self, ranges):
        ranges = self.ensure_ranges(ranges)
        out_ranges = []
        for a,b in ranges:
            out_ranges.extend(self.ensure_ranges(self.apply_range(a,b)))
        return self.combine_ranges(out_ranges)

    def unapply_ranges(self, ranges):
        ranges = self.ensure_ranges(ranges)
        out_ranges = []
        for a,b in ranges:
            out_ranges.extend(self.ensure_ranges(self.unapply_range(a,b)))
        return self.combine_ranges(out_ranges)

    @staticmethod
    def ensure_range(rng):
        if isinstance(rng, int):
            return (rng, rng)
        if isinstance(rng, tuple):
            assert len(rng) == 2
            return rng
        raise ValueError(f"Can't ensure {rng!r}")

    @staticmethod
    def ensure_ranges(ranges):
        if isinstance(ranges, list):
            return list(map(Rule.ensure_range, ranges))
        return [Rule.ensure_range(ranges)]
        

    @staticmethod
    def combine_ranges(ranges):
        # print("CMB:", ranges)
        if isinstance(ranges, int):
            return [(ranges, ranges)]
        if isinstance(ranges, tuple):
            assert len(ranges) == 2
            return [ranges]
        if isinstance(ranges, list):
            assert all(a <= b for a,b in ranges)
            ranges = sorted(ranges)
            results = []
            if not ranges:
                return []
            results.append(ranges[0])
            for c,d in ranges[1:]:
                a,b = results[-1]
                assert a <= c
                if b >= d:
                    continue # Fully enclosed
                if b >= c - 1:
                    results[-1] = a,d
                    continue
                results.append((c,d))
            # print("CMB>", results)
            if len(results) == 1:
                return results[0]
            return results
        raise ValueError(repr(ranges))

    @staticmethod
    def len(ranges):
        if isinstance(ranges, int):
            return 1
        if isinstance(ranges, tuple):
            a,b = ranges
            return b - a + 1
        if isinstance(ranges, list):
            return sum(map(Rule.len, ranges))
        raise ValueError(f"Cannot find size of {ranges!r}")


class AddRule(Rule):
    def __init__(self, line):
        line = line.removeprefix("acc = ")
        x, = ADD_STMT.match(line).groups()
        self.x = int(x)
    def __repr__(self):
        return f"acc + {self.x}"
    def apply(self, acc):
        return acc + self.x
    def unapply(self, acc):
        return acc - self.x
    def apply_range(self, lo, hi):
        return self.apply(lo), self.apply(hi)
    def unapply_range(self, lo, hi):
        return self.unapply(lo), self.unapply(hi)

class SubRule(Rule):
    def __init__(self, line):
        line = line.removeprefix("acc = ")
        x, = RSUB_STMT.match(line).groups()
        self.x = int(x)
    def __repr__(self):
        return f"{self.x} - acc"
    def apply(self, acc):
        return self.x - acc
    def unapply(self, acc):
        return self.x - acc
    # Range flips - keep it low to high
    def apply_range(self, lo, hi):
        return self.apply(hi), self.apply(lo)
    def unapply_range(self, lo, hi):
        return self.unapply(hi), self.unapply(lo)

class LtRule(Rule):
    def __init__(self, line):
        line = line.removeprefix("acc = ")
        statement, cond, y = COND_LINE.match(line).groups()
        assert cond == "<"
        self.y = int(y)
        self.inner = Rule(statement)
    def __repr__(self):
        return f"{self.inner!r} if acc < {self.y}"
    def apply(self, acc):
        if acc < self.y:
            return self.inner.apply(acc)
        return acc
    def unapply(self, acc):
        res = []
        if acc >= self.y:
            res.append(acc)
        back = self.inner.unapply(acc)
        if back < self.y:
            res.append(back)
        return res
    def apply_range(self, lo, hi):
        if lo >= self.y:
            return lo, hi
        if hi < self.y:
            return self.inner.apply_range(lo, hi)
        noop_range = (self.y, hi)
        op_range = self.inner.apply_range(lo, self.y - 1)
        return self.combine_ranges([noop_range, op_range])
    def unapply_range(self, lo, hi):
        ranges = []
        ilo, ihi = self.inner.unapply_range(lo, hi)
        assert ilo <= ihi
        if ilo < self.y:
            ihi = min(ihi, self.y - 1)
            ranges.append((ilo, ihi))
        if hi >= self.y:
            slo = max(lo, self.y)
            ranges.append((slo, hi))
        return self.combine_ranges(ranges)
        
        


class GtRule(Rule):
    def __init__(self, line):
        line = line.removeprefix("acc = ")
        statement, cond, y = COND_LINE.match(line).groups()
        assert cond == ">"
        self.y = int(y)
        self.inner = Rule(statement)
    def __repr__(self):
        return f"{self.inner!r} if acc > {self.y}"
    def apply(self, acc):
        if acc > self.y:
            return self.inner.apply(acc)
        return acc
    def unapply(self, acc):
        res = []
        if acc <= self.y:
            res.append(acc)
        back = self.inner.unapply(acc)
        if back > self.y:
            res.append(back)
        return res
    def apply_range(self, lo, hi):
        if hi <= self.y:
            return lo, hi
        if lo > self.y:
            return self.inner.apply_range(lo, hi)
        noop_range = (lo, self.y)
        op_range = self.inner.apply_range(self.y + 1, hi)
        return self.combine_ranges([noop_range, op_range])
    def unapply_range(self, lo, hi):
        ranges = []
        ilo, ihi = self.inner.unapply_range(lo, hi)
        assert ilo <= ihi
        if ihi > self.y:
            ilo = max(ilo, self.y + 1)
            ranges.append((ilo, ihi))
        if lo <= self.y:
            shi = min(hi, self.y)
            ranges.append((lo, shi))
        return self.combine_ranges(ranges)

rules = list(map(Rule, lines))

def verify(inp, out, rule):
    good = True
    inp = Rule.ensure_ranges(inp)
    out = Rule.ensure_ranges(out)
    inp_set = set()
    for a,b in inp:
        inp_set.update(range(a,b+1))
    out_set = set()
    for a,b in out:
        out_set.update(range(a,b+1))
    done_set = set()
    for i in inp_set:
        r = rule.apply(i)
        if r not in out_set:
            print(f"ERR: {i} -> {r} not in range for {rule}")
            good = False
        done_set.add(r)
    if out_set != done_set:
        print(rule)
        print("ERR: in ranges", len(out_set - done_set))
        print("ERR: produced", done_set - out_set)
        good = False
    return good


ranges = 2026
for rule in reversed(rules):
    # print(rule)
    og_ranges = ranges
    ranges = rule.unapply_ranges(ranges)
    if not ranges:
        raise ValueError
    fwd = rule.apply_ranges(ranges)
    # print(ranges)
    # if og_ranges != fwd:
    #     print("WRN:", fwd)
    # if not verify(ranges, og_ranges, rule):
    #     input()
p2 = Rule.len(ranges)
print("Part 2:", p2)
timer_part2_end = timer_script_end = perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")