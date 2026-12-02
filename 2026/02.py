import os
from pathlib import Path
from time import perf_counter
from itertools import cycle
from collections import Counter
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,SCRIPT_PATH.stem+".txt")
DIRECTIONS = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)][::2]
def add(*ps): return tuple(map(sum,zip(*ps)))
timer_parse_start=perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    line = file.read().strip()

base = "roygbv"
timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
p1 = 0
cyc = cycle(base)
next(cyc)
for c in line:
    for b in cyc:
        p1 += 1
        if b == c:
            break

print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
p2 = 0
available_moves = Counter(line)
steps = [available_moves[b] for b in base[0] + base[:0:-1]]
while steps[-1] == 0:
    steps.pop()
p2 = sum(steps) * len(base) - len(steps) + 1

print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
