import os
from pathlib import Path
from time import perf_counter
import re
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,SCRIPT_PATH.stem+".txt")
DIRECTIONS = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)][::2]
def add(*ps): return tuple(map(sum,zip(*ps)))
timer_parse_start=perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    button_strs = file.read().split()

def funky_button(button: str):
    # [A] append
    if m := re.match(r"^\[(\d)\]$", button):
        a = int(m.group(1))
        return lambda x: x*10+a
    # [*A] mul
    if m := re.match(r"^\[\*(\d)\]$", button):
        a = int(m.group(1))
        return lambda x: x*a
    # [/A] div
    if m := re.match(r"^\[/(\d)\]$", button):
        a = int(m.group(1))
        return lambda x: x//a
    # [A->B] replace
    if m := re.match(r"^\[(\d)->(\d)\]$", button):
        a, b = m.groups()
        return lambda x: int(str(x).replace(a,b))
    if button == "[oct]":
        return lambda x: int(f"{x:o}")
    if button == "[bksp]":
        return lambda x: x//10

test_buttons = list(map(funky_button, "[9] [*9] [/2] [1->9] [oct] [bksp]".split()))
buttons = list(map(funky_button, button_strs))

# buttons = test_buttons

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
