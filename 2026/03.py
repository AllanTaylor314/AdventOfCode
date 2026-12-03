import os
from pathlib import Path
from time import perf_counter
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,SCRIPT_PATH.stem+".txt")
DIRECTIONS = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)][::2]
def add(*ps): return tuple(map(sum,zip(*ps)))
timer_parse_start=perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    lines = file.read().splitlines()
cells = {(i,j) for i,row in enumerate(lines) for j,c in enumerate(row) if c == '#'}
timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
p1 = 0
for a, b in cells:
    for x, y in cells:
        if a == x or b == y: # Check if line/point
            continue
        if (x - a) != (y - b): # Check if square
            continue
        if (a,y) in cells and (x,b) in cells:
            p1 += 1

p1 //= 2
print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
p2 = 0
for a, b in cells:
    for x, y in cells:
        if a == x and b == y:
            continue
        m = ((x-a)-(y-b)) / 2
        p3 = (a+m,y+m)
        p4 = (x-m,b-m)
        if p3 in cells and p4 in cells:
            p2 += 1
p2 //= 4
print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
