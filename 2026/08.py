from itertools import count
import math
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
seed = lines[0].split()[-1]
start = int(lines[1].split()[-1])
length = int(lines[2].split()[-1])
timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
pass_string = seed

for n in count(1):
    sublen = n
    i = n - 1
    pass_string += pass_string[i:i+sublen][::-1]
    if len(pass_string) > start + length:
        break
idx = start - 1
p1 = pass_string[idx:idx+length]

print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
def nth_tri(n):
    return (n * (n + 1)) // 2

# def tri_n(t):
#     for n in count(1):
#         if t <= n:
#             return n
#         t -= n

def tri_n(t):
    return math.ceil((math.sqrt(1+8*t)-1)/2)

def equiv_idx(i, seed): # 1-indexed
    init = i
    i -= len(seed)
    n = tri_n(i)
    row_pos = i - nth_tri(n - 1)
    res = n + n - row_pos
    assert res < init, f"{init} -> {res}"
    return res

def smarter_pass(seed, start, length):
    out = ""
    for i in range(start, start+length):
        while i > len(seed):
            i = equiv_idx(i, seed)
        out += seed[i - 1]
    return out

if (p1b := smarter_pass(seed, start, length)) != p1:
    print("MISMATCH:")
    print(p1, "<- GOOD")
    print(p1b, "<- BAD")

start2 = start + 100000000000000
p2 = smarter_pass(seed, start2, length)

print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
