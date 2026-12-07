from collections import defaultdict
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
    lines = file.read().splitlines()

# class CachedPosition:
#     ALL_ITEMS = {}
#     def __new__(cls):
#         pass
#     def __init__(self, name):
#         self.name = name
#         self._pos = None
#         self._from = None
#         self._between = None
#         assert name not in self.ALL_ITEMS, name
#         self.ALL_ITEMS[name] = self
#     def set_pos(self, x, y):
#         self._pos = x,y

#     @property
#     def position(self):
#         if self._pos is not None:
#             pass
#         elif self._from is not None:
#             src, dx, dy = self._from
#             x,y = self.ALL_ITEMS[src].position
#             self._pos = (x+dx, y+dy)
#         elif self._between is not None:
#             a,b = self._between
#         return self._pos
#     @position.setter
#     def position(self, p):
#         self._pos = p

known_positions = {}
offset_rules = defaultdict(set)
between_relationships = []

for line in lines:
    if m := re.match(r"^(.+) is at (-?\d+),(-?\d+)$", line):
        name, sx, sy = m.groups()
        # c = CachedPosition(name)
        # c.position = int(sx), int(sy)
        known_positions[name] = int(sx), int(sy)
    elif m := re.match(r"^(.+) is ([\+\-]\d+),([\+\-]\d+) from (.+)$", line):
        name, dx, dy, source = m.groups()
        dx = int(dx)
        dy = int(dy)
        # c = CachedPosition(name)
        # c._from = (source, int(dx), int(dy))
        offset_rules[name].add((source, dx, dy))
        offset_rules[source].add((name, -dx, -dy))
    elif m := re.match(r"^(.+) is between (.+) and (.+)$", line):
        name, a, b = m.groups()
        # c = CachedPosition(name)
        # c._between = a,b
        between_relationships.append((a,name,b))
    else:
        raise ValueError(line)
    

timer_parse_end=timer_part1_start=perf_counter()
############################## PART 1 ##############################
def handle_offset():
    global offset_rules, known_positions
    for name,l in offset_rules.items():
        for src, dx, dy in l:
            if src in known_positions:
                x,y = known_positions[src]
                known_positions[name] = x+dx,y+dy
    for name in list(offset_rules):
        if name in known_positions:
            del offset_rules[name]

def handle_between():
    global known_positions, between_relationships
    for a,b,c in between_relationships:
        if a in known_positions and b in known_positions:
            ax,ay = known_positions[a]
            bx,by = known_positions[b]
            dx = bx - ax
            dy = by - ay
            known_positions[c] = bx + dx, by + dy
        if a in known_positions and c in known_positions:
            ax,ay = known_positions[a]
            cx,cy = known_positions[c]
            dx = (cx - ax) // 2
            dy = (cy - ay) // 2
            known_positions[b] = ax + dx, ay + dy
        if b in known_positions and c in known_positions:
            bx,by = known_positions[b]
            cx,cy = known_positions[c]
            dx = bx - cx
            dy = by - cy
            known_positions[a] = bx + dx, by + dy
    between_relationships = [(a,b,c) for a,b,c in between_relationships if a not in known_positions or b not in known_positions or c not in known_positions]

def handle_between_but_better():
    ...

SHOVEL = "SHOVEL"
num_known = len(known_positions)
while SHOVEL not in known_positions:
    handle_offset()
    handle_between()
    
    if num_known == len(known_positions):
        print("STALLED")
        break
    num_known = len(known_positions)

p1 = "{},{}".format(*known_positions[SHOVEL])

print("Part 1:",p1)
timer_part1_end=timer_part2_start=perf_counter()
############################## PART 2 ##############################
def betweens_to_offsets():
    for a,b,c in between_relationships + [v[::-1] for v in between_relationships]:
        for src, dx, dy in offset_rules[b].copy():
            if src == a:
                offset_rules[c].add((b,dx,dy))
                offset_rules[b].add((c,-dx,-dy))
            elif src == c:
                offset_rules[a].add((b,dx,dy))
                offset_rules[b].add((a,-dx,-dy))
        for src, dx, dy in offset_rules[c].copy():
            if src == a:
                offset_rules[b].add((a,dx//2,dy//2))
                offset_rules[a].add((b,-dx//2,-dy//2))

                offset_rules[b].add((c,-dx//2,-dy//2))
                offset_rules[c].add((b,dx//2,dy//2))

def chain_offsets():
    for dst, l in offset_rules.items():
        for src, dx, dy in list(l):
            for other_src, odx, ody in offset_rules[src]:
                if other_src != dst:
                    offset_rules[dst].add((other_src, dx + odx, dy + ody))

def mirror_offsets():
    for dst, l in offset_rules.items():
        for src, dx, dy in l:
            offset_rules[src].add((dst, -dx, -dy))

def clean_offsets():
    for k,v in list(offset_rules.items()):
        if not v:
            del offset_rules[k]

for _ in range(1000):
    chain_offsets()
    betweens_to_offsets()
    mirror_offsets()
    clean_offsets()

## Does nothing to help :(
# between_relationship_chains = []
# while between_relationships:
#     chain = list(between_relationships.pop())
#     reducable = True
#     while reducable:
#         reducable = False
#         for abc in between_relationships.copy():
#             a,b,c = abc
#             if chain[-2:] == [a,b]:
#                 chain.append(c)
#             elif chain[:2] == [b,c]:
#                 chain.insert(0,a)
#             elif chain[-2:] == [c,b]:
#                 chain.append(a)
#             elif chain[:2] == [b,a]:
#                 chain.insert(0,c)
#             else:
#                 continue
#             between_relationships.remove(abc)
#             reducable = True
#     between_relationship_chains.append(tuple(chain))

# Turn offsets + betweens into more offsets

while "X" not in known_positions:
    handle_offset()
    handle_between()
    
    if num_known == len(known_positions):
        print("STALLED")
        break
    num_known = len(known_positions)

for a,b,c in between_relationships:
    if d := len({a,b,c} & set(known_positions)):
        print(d,
              a.lower() if a in known_positions else a,
              b.lower() if b in known_positions else b,
              c.lower() if c in known_positions else c)

p2 = "{},{}".format(*known_positions["X"])

print("Part 2:",p2)
timer_part2_end=timer_script_end=perf_counter()
print(f"""Execution times (sec)
Parse: {timer_parse_end-timer_parse_start:3.3f}
Part1: {timer_part1_end-timer_part1_start:3.3f}
Part2: {timer_part2_end-timer_part2_start:3.3f}
Total: {timer_script_end-timer_script_start:3.3f}""")
