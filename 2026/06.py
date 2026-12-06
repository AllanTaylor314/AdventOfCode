from collections import defaultdict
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

partial_connections = {}
connections = defaultdict(set)
for line in lines:
    a,b = line.split("-")
    c = b.split(",")
    ia = int(a)
    ic = frozenset(map(int,c))
    partial_connections[ia] = ic
    connections[ia] |= ic
    for d in ic:
        connections[d].add(ia)


corners = {a for a,b in connections.items() if len(b) == 2}
edges = {a for a,b in connections.items() if len(b) == 3}
body = {a for a,b in connections.items() if len(b) == 4}

print(len(corners), len(edges), len(body))
assert len(corners) + len(edges) + len(body) == len(connections)

size = round(len(connections) ** 0.5)
print(size)
assert size ** 2 == len(connections)
grid = {(i,j):None for i in range(size) for j in range(size)}

# Top row
grid[0,0] = corners.pop()
for j in range(1,size-1):
    possibilities = connections[grid[0,j-1]] & edges
    new = possibilities.pop()
    grid[0,j] = new
    edges.remove(new)
grid[0,size-1], = corner, = corners & connections[grid[0,size-2]]
corners.remove(corner)

# Left col
for i in range(1,size-1):
    possibilities = connections[grid[i-1,0]] & edges
    new = possibilities.pop()
    grid[i,0] = new
    edges.remove(new)
grid[size-1,0], = corner, = corners & connections[grid[size-2,0]]
corners.remove(corner)

remaining_pieces = body | edges | corners
for i in range(1,size):
    for j in range(1,size):
        possibilities = connections[grid[i,j-1]] & connections[grid[i-1,j]] & remaining_pieces
        assert len(possibilities) == 1, (str(possibilities), i, j)
        new = possibilities.pop()
        grid[i,j] = new
        remaining_pieces.remove(new)

timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
p1 = grid[size//2,size//2]

print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
dirg = {v:k for k,v in grid.items()}

target = {
    1: (47,30),
    2: (29,59),
    3: (56,35),
}

def warp(p, flag):
    x,y = p
    if flag & 1: # swap
        y,x = x,y
    if flag & 2: # flip x
        x = -x
    if flag & 4: # flip y
        y = -y
    return x,y

for flag in range(8):
    offsets = set()
    for pid, xy in target.items():
        tx,ty = xy
        i, j = ij = dirg[pid]
        wi, wj = wij = warp(ij, flag)
        offset = tx-wi,ty-wj
        print(f"{flag:03b}", pid, offset)
        offsets.add(offset)
    if len(offsets) == 1:
        print(f"Locking in {flag=:03b} and {offset=}")
        rx, ry = warp(dirg[2026], flag)
        ox, oy = offset
        p2 = f"{rx+ox},{ry+oy}"

print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
