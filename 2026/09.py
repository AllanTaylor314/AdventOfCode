from collections import defaultdict
import os
from pathlib import Path
from time import perf_counter
from functools import reduce
from operator import and_, or_, xor
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,SCRIPT_PATH.stem+".txt")
DIRECTIONS = [(-1,0),(0,1),(1,0),(0,-1)]
PRETTY_BOX = str.maketrans("-|F7LJ", "═║╔╗╚╝")
def add(*ps): return tuple(map(sum,zip(*ps)))
timer_parse_start=perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    lines = file.read().splitlines()
BASE_COSTS = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

DOT_OPTIONS = "".join(BASE_COSTS)
# i is row, j is col
def cost(i,j,c):
    return BASE_COSTS.get(c, 0) * (1 + i + j * 1000)

global_board = {(i,j):DOT_OPTIONS if c == '.' else c for i,row in enumerate(lines) for j,c in enumerate(row)}

# +->j 1
# v   8 2
# i    4
CONNECTIVITY = {
    "|": 0b0101,
    "-": 0b1010,
    "F": 0b0110,
    "7": 0b1100,
    "L": 0b0011,
    "J": 0b1001,
    "#": 0b0000,
}

timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################

def flip(mask):
    return ((mask << 2) | (mask >> 2)) & 0xF

def could_join(cs):
    if cs:
        return reduce(or_,map(CONNECTIVITY.get,cs))
    return 0

def must_join(cs):
    if cs:
        return reduce(and_,map(CONNECTIVITY.get,cs))
    return 0

def possible_traces(p, board, loud = False):
    # Return whether it has improved
    if len(board[p]) == 1:
        return False
    options = board[p]
    for idx, delta in enumerate(DIRECTIONS):
        mask = 1 << idx
        neighbour = board.get(add(p, delta),"#")
        ncj = flip(could_join(neighbour)) & mask
        nmj = flip(must_join(neighbour)) & mask
        new_options = ""
        for c in options:
            connects = CONNECTIVITY[c] & mask
            assert ncj & nmj == nmj
            if loud:
                print(p, c, connects, ncj, nmj)
            must_connect = bool(nmj)
            unknown = bool(ncj - nmj)
            cannot_connect = not ncj
            if unknown or (must_connect and connects) or (cannot_connect and not connects):
                new_options += c
        options = new_options
    if board[p] != options:
        board[p] = options
        return True
    return False

tc_tracker = {}
def total_cost(board):
    tc = sum(cost(i,j,c) for (i,j),c in board.items())
    tc_tracker[tc] = board.copy()
    return tc

def step(board):
    improved = 0
    for p in board:
        improved += possible_traces(p, board)
    return improved

def show_board(board):
    mi,mj = max(board)
    for i in range(mi+1):
        for j in range(mj+1):
            c = board[i,j]
            c = c.translate(PRETTY_BOX)
            print(end=c if len(c) == 1 else '.' if c else 'X')
        print()

# show_board(global_board)
prev = 0
while prev != (p1 := total_cost(global_board)):
    step(global_board)
    prev = p1

show_board(global_board)
p1 = total_cost(global_board)
print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
connected_region_idx = {}
def flood_region(p, value):
    if p in connected_region_idx:
        return 0
    if global_board.get(p) not in BASE_COSTS:
        return 0
    total = 1
    connected_region_idx[p] = value
    c = global_board[p]
    for i,d in enumerate(DIRECTIONS):
        if (1 << i) & CONNECTIVITY[c]:
            total += flood_region(add(p,d),value)
    return total

undetermined_region_idx = {}
def flood_undetermined(p, value):
    if p in undetermined_region_idx:
        return 0
    if len(global_board.get(p, "#")) == 1:
        return 0
    total = 1
    undetermined_region_idx[p] = value
    for d in DIRECTIONS:
        total += flood_undetermined(add(p,d), value)
    return total

idx = 0
for p in global_board:
    if flood_region(p, idx):
        idx += 1

idx = 0
for p in global_board:
    if flood_undetermined(p, idx):
        idx += 1

hole_regions = [set() for _ in range(idx)]
for p, v in undetermined_region_idx.items():
    hole_regions[v].add(p)

def inflate_set(s):
    return {add(p,d) for p in s for d in DIRECTIONS}

def set_to_board(s, b=global_board):
    return {p:b.get(p,"#") for p in s}

def adj(p,b):
    c = b[p]
    mask = CONNECTIVITY[c]
    for i, d in enumerate(DIRECTIONS):
        if mask & (1 << i):
            yield add(p,d)

def regionise(b):
    region_map = {}
    idx = 0
    def rec(p):
        if p in region_map:
            return 0
        if b.get(p) not in BASE_COSTS:
            return 0
        total = 1
        region_map[p] = idx
        c = b[p]
        for i,d in enumerate(DIRECTIONS):
            if (1 << i) & CONNECTIVITY[c]:
                total += rec(add(p,d))
        return total
    for p in b:
        if rec(p):
            idx += 1
    return region_map

def regions_this_connects(ps,b):
    edge_nodes = set(b) - ps
    local_to_global = defaultdict(list)
    region_map = regionise(set_to_board(ps, b))
    for node in edge_nodes:
        for p in adj(node, b):
            if p in region_map:
                local_to_global[region_map[p]].append(connected_region_idx.get(node))

    # Include dummy pairings for self-cycles
    for local_id in set(region_map.values()):
        if local_id not in local_to_global:
            local_to_global[local_id] = [-1,-1]
    return sorted(tuple(sorted(v)) for v in local_to_global.values())

def solve_hole(hole_region: set[tuple[int,int]]):
    points = hole_region.copy()
    sub_board = set_to_board(inflate_set(points))
    for quantum_board in multiverse(sub_board):
        rtc = regions_this_connects(points, quantum_board)
        if any(x==y for x,y in rtc):
            continue # Skip cyclic e.g. (0, 0)
        if len(set(rtc)) < len(rtc):
            continue # Skip e.g. (0, 1), (0, 1)
        yield total_cost({p:quantum_board[p] for p in points}), rtc

def unrefined(b):
    return {k for k,v in b.items() if len(v) != 1}

def solve_as_much_as_possible(b):
    while step(b): ...
    return unrefined(b)

def multiverse(b):
    b = b.copy()
    u = solve_as_much_as_possible(b)
    if not u:
        yield b
        return
    pivot = min(u)
    for c in b[pivot]:
        bc = b.copy()
        bc[pivot] = c
        yield from multiverse(bc)

merge_options = sorted((list(solve_hole(region)) for region in hole_regions), key=len)

"""
Quick region merge idea:
List where l[i] <= i
If l[i] == i, it's a region
If l[i] < i, check l[l[i]] etc.
"""
num_regions = max(connected_region_idx.values()) + 1
canon_region_map = list(range(num_regions))
def canon(n, m):
    while n != (n := m[n]): ...
    return n

def merge(x,y,m):
    x = canon(x, m)
    y = canon(y, m)
    if x > y:
        x, y = y, x
    m[y] = x

def num_regions(m):
    return sum(i==n for i,n in enumerate(m))

def equiv(x,y,m):
    return canon(x,m) == canon(y,m)

def try_stuff(m, i):
    nr = num_regions(m)
    if i >= len(merge_options):
        yield () if nr == 1 else None
        return
    opts = merge_options[i]
    for cost, merges in opts:
        local_m = m.copy()
        lnr = nr
        for x,y in merges:
            if equiv(x,y,local_m):
                if lnr > 1:
                    break
            else:
                lnr -= 1
            merge(x,y,local_m)
        else:
            for sub_cost in try_stuff(local_m, i + 1):
                if sub_cost is None:
                    continue
                yield (cost,) + sub_cost

num_p2_solns = 0
for res in try_stuff(canon_region_map, 0):
    local_board = reduce(or_, [global_board, *(tc_tracker[c] for c in res)])
    p2 = p1 + sum(res)
    show_board(local_board)
    print("Part 2:",p2)
    num_p2_solns += 1
if num_p2_solns != 1:
    print(f"WARNING: Found {num_p2_solns} solutions for part 2!")
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
