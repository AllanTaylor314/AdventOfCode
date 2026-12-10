import os
from pathlib import Path
from time import perf_counter
from collections import deque
from heapq import heappop, heappush
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,SCRIPT_PATH.stem+".txt")
DIRECTIONS = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)][::2]
INF = float("inf")
def add(*ps): return tuple(map(sum,zip(*ps)))
timer_parse_start=perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    lines = file.read().splitlines()

maze_lines = [[]]
for line in lines:
    if not line:
        maze_lines.append([])
    else:
        maze_lines[-1].append(line)

def parse_maze(ls):
    shelters = set()
    starts = set()
    spaces = set()
    for i,l in enumerate(ls):
        for j,c in enumerate(l):
            p = i,j
            if c == "@":
                starts.add(p)
            if c == "S":
                shelters.add(p)
            if c in ".S@":
                spaces.add(p)
    return starts, shelters, spaces

def adj(p):
    return [add(p,d) for d in DIRECTIONS]

def solve_maze_costs(starts, spaces):
    costs = dict.fromkeys(spaces, INF)
    for p in starts:
        costs[p] = 0
    q = deque(*adj(p) for p in starts)
    while q:
        p = q.popleft()
        if p not in costs: continue
        new_cost = min(costs.get(a,INF) for a in adj(p)) + 1
        if new_cost < costs[p]:
            costs[p] = new_cost
            q.extend(adj(p))
    return costs
def solve_maze(starts, shelters, spaces):
    costs = solve_maze_costs(starts, spaces)
    return list(map(costs.get, shelters))

timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
p1 = 1
for maze in maze_lines:
    p1 *= sum(solve_maze(*parse_maze(maze)))

print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
# A state is a frozenset of positions. Target is a frozenset of shelters

def step(state, direction, spaces):
    old = list(state)
    new = [add(p, direction) for p in old]
    return frozenset(n if n in spaces else o for n,o in zip(new,old))

# The direction is important - must move from start to shelter
def solve_broad_maze(starts, shelters, spaces):
    # Kinda ok heuristic I could try: max(p1_cost)
    # I could save 20 ms by saving this, but I don't (and it's backwards)
    heuristic_costs = solve_maze_costs(shelters, spaces)
    def h(s):
        return max(heuristic_costs[p] for p in s)
    start_state = frozenset(starts)
    target = frozenset(shelters)
    g_score = {}
    g_score[start_state] = 0
    def f(s):
        return g_score[s] + h(s)
    f_score = {}
    f_score[start_state] = f(start_state)
    heap = [(f(start_state),start_state)]
    open_set = {start_state}
    while heap:
        _, current = heappop(heap)
        open_set.remove(current)
        if current == target:
            return g_score[current]
        for neighbour in (step(current, d, spaces) for d in DIRECTIONS):
            tentative_g_score = g_score[current] + 1
            if tentative_g_score < g_score.get(neighbour, INF):
                g_score[neighbour] = tentative_g_score
                fs = f_score[neighbour] = f(neighbour)
                if neighbour not in open_set:
                    open_set.add(neighbour)
                    heappush(heap, (fs, neighbour))
    raise RuntimeError("No solution :(")

p2 = 1
for maze in maze_lines:
    p2 *= solve_broad_maze(*parse_maze(maze))

print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
