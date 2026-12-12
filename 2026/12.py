from collections import deque
import os
from pathlib import Path
from time import perf_counter
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,SCRIPT_PATH.stem+".txt")
DIRECTIONS = [(-1,0),(0,1),(1,0),(0,-1)]
def add(*ps): return tuple(map(sum,zip(*ps)))
INF = float("inf")

BOX_CHARS = {
    "": " ",
    "<>":"═",
    "^v":"║",
    "<^":"╔",
    ">^":"╗",
    "<v":"╚",
    ">v":"╝",
    "<^v":"╠",
    ">^v":"╣",
    "<>^":"╦",
    "<>v":"╩",
    "<>^v":"╬",
}

timer_parse_start=perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    data = file.read()
room_def_strs = data.split("\n\n\n")
def parse_room(text):
    header, recursive, mundane = text.split("\n\n")
    room_name = header.split('"')[1]
    recursive = recursive.splitlines()
    mundane = mundane.splitlines()
    return room_name, recursive, mundane

recursive_definitions: dict[str, list[str]] = {}
mundane_definitions: dict[str, list[str]] = {}

for rds in room_def_strs:
    n,r,m = parse_room(rds)
    recursive_definitions[n] = r
    mundane_definitions[n] = m

def map_to_spaces(maze):
    return {(i,j) for i,row in enumerate(maze) for j,c in enumerate(row) if c == "."}

# Technically I think each room has a space that's shared by all paths, but I won't rely on it
# 12 different paths, so I could do 3 fills to get them all (might do 4)

def solve_all_mundane_maze(spaces):
    top = min(spaces)
    bot = max(spaces)
    lft = min(spaces, key=lambda x:x[::-1])
    rgt = max(spaces, key=lambda x:x[::-1])
    edges = [top, rgt, lft, bot]
    agg_costs = {}
    for ec, edge in zip("v<>^", edges):
        costs = fully_solve_mundane(spaces, edge)
        for xc, target in zip("^><v", edges):
            # Not all of them are reachable
            if target in costs and target != edge:
                agg_costs[ec+xc] = costs[target]
    return agg_costs

def adjs(p):
    return [add(p,d) for d in DIRECTIONS]

def fully_solve_mundane(spaces, start):
    costs = {start:1} # Initial cost is 1 to account for the join (will need to -1 at very end)
    q = deque(n for n in adjs(start) if n in spaces)
    while q:
        p = q.popleft()
        c = costs.get(p, INF)
        ns = [n for n in adjs(p) if n in spaces]
        nc = min(costs.get(n,INF) for n in ns) + 1
        if nc < c:
            costs[p] = nc
            q.extend(ns)
    return costs

mundane_costs = {}
for name, maze in mundane_definitions.items():
    mundane_costs[name] = solve_all_mundane_maze(map_to_spaces(maze))

box_chars = {c:BOX_CHARS["".join(sorted(set(a[0] for a in v)))] for c, v in mundane_costs.items()}
def print_box(c, rules=mundane_costs):
    maze = recursive_definitions[c]
    for row in maze:
        for n in row:
            # print(end=box_chars[n])
            print(end=get_box_char(n, rules))
        print()

def get_box_char(name, rules):
    v = rules[name]
    return BOX_CHARS["".join(sorted(set(a[0] for a in v)))]

for c in sorted(recursive_definitions):
    print(c)
    print_box(c)
# Observation: The recursive definitions only have viable edges in the middle of the edge
# I also think it's acyclic, so the one (non-backtracking) path is the shortest regardless of edge cost
# I probably won't use that though

# state will be (i, j, entry direction)
# I guess goal is anything where j is the (max+1)

timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
# A function to return all next steps and their cost
# room name: {entry-exit: cost}
# Each layer of recursion will have its own map
def step(state: tuple[int, int, str],
         parent_maze_name: str,
         cost_rules: dict[str, dict[str, int]]):
    i, j, dir_char = state
    maze_board = recursive_definitions[parent_maze_name]
    if i < 0 or j < 0 or i >= len(maze_board) or j >= len(maze_board[i]):
        return # state is outside board
    current_maze_name = maze_board[i][j]
    for io, cost in cost_rules[current_maze_name].items():
        if io.startswith(dir_char):
            d = DIRECTIONS["^>v<".index(io[1])]
            ni, nj = add((i,j),d)
            yield (ni, nj, io[1]), cost

def fully_solve_recursive(
        start: tuple[int,int,str],
        maze_name: str,
        cost_rules: dict[str, dict[str, int]]
    ):
    # targets are kinda the spot one beyond the edge
    costs = {start:0}
    q = deque([start])
    while q:
        state = q.popleft()
        curr_cost = costs[state]
        for new_state, marginal_cost in step(state, maze_name, cost_rules):
            new_cost = curr_cost + marginal_cost
            if new_cost < costs.get(new_state, INF):
                costs[new_state] = new_cost
                q.append(new_state)
    return costs

def solve_all_recursive_maze(
        maze_name: str,
        cost_rules: dict[str, dict[str, int]]
    ):
    height = len(recursive_definitions[maze_name])
    width = len(recursive_definitions[maze_name][0])
    top_start = (0, width//2, "v")
    bot_start = (height - 1, width//2, "^")
    lft_start = (height // 2, 0, ">")
    rgt_start = (height // 2, width - 1, "<")
    start_edges = [top_start, rgt_start, lft_start, bot_start]
    end_edges = [
        (-1, width//2, "^"),
        (height, width//2, "v"),
        (height // 2, -1, "<"),
        (height // 2, width, ">")
    ]
    agg_costs = {}
    for start in start_edges:
        ec = start[-1]
        costs = fully_solve_recursive(start, maze_name, cost_rules)
        for target in end_edges:
            xc = target[-1]
            # Not all of them are reachable
            if target in costs:
                agg_costs[ec+xc] = costs[target]
    return agg_costs

# Probably A-star again, but I mightn't need it's full power
old_costs = mundane_costs
# height = len(recursive_definitions["T"])
# width = len(recursive_definitions["T"][0])
# start_state = (height // 2, 0, ">")
# end_state = (height // 2, width, ">")
for i in range(9):
    recursive_costs = {}
    for name in recursive_definitions:
        recursive_costs[name] = solve_all_recursive_maze(name, old_costs)
    old_costs = recursive_costs
p1 = recursive_costs["T"][">>"] - 1
print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
p2 = "I don't expect there to be one"

print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")

# 28599960292622 too low
assert p1 > 28599960292622