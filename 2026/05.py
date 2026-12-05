import os
from pathlib import Path
from time import perf_counter
from itertools import combinations
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,SCRIPT_PATH.stem+".txt")
DIRECTIONS = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)][::2]
def add(*ps): return tuple(map(sum,zip(*ps)))
timer_parse_start=perf_counter()
############################## PARSER ##############################
test_buttons = [
    lambda x: x*10+9,
    lambda x: x*9,
    lambda x: x//2,
    lambda x: int(str(x).replace("1","9")),
    lambda x: int(oct(x)[2:]),
    lambda x: x//10,
]
# Real buttons were hardcoded based on input. Not included in commit
buttons = test_buttons
timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
reachable = {0}
for a in buttons:
    reachable.add(a(0))
    for b in buttons:
        reachable.add(b(a(0)))
        for c in buttons:
            reachable.add(c(b(a(0))))
p1 = sum(reachable)
# print(sorted(reachable))
print("Part 1:",p1) # not 2339
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
reachable2 = {0}
go = True
while go:
    go = False
    for i in sorted(reachable2):
        for b in buttons:
            r = b(i)
            if r < 10000 and r not in reachable2:
                reachable2.add(r)
                go = True

p2 = sum(reachable2)
print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
