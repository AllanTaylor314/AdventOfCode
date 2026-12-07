from z3 import Solver, Real, unsat
from collections import defaultdict
import os
from pathlib import Path
from time import perf_counter
import re
timer_script_start=perf_counter()
SCRIPT_PATH=Path(os.path.realpath(__file__))
INPUT_PATH=SCRIPT_PATH.parent.parent/"inputs"/Path(SCRIPT_PATH.parent.name,"07.txt")
timer_parse_start=perf_counter()
############################## PARSER ##############################
with open(INPUT_PATH) as file:
    lines = file.read().splitlines()

s = Solver()

rules = defaultdict(list)
deps = defaultdict(set)

rules_for_later = []

for line in lines:
    if m := re.match(r"^(.+) is at (-?\d+),(-?\d+)$", line):
        name, sx, sy = m.groups()
        s.add(Real(f"{name}_x") == int(sx))
        s.add(Real(f"{name}_y") == int(sy))
    elif m := re.match(r"^(.+) is ([\+\-]\d+),([\+\-]\d+) from (.+)$", line):
        dest, dx, dy, source = m.groups()
        dx = int(dx)
        dy = int(dy)
        s.add(Real(f"{dest}_x") - Real(f"{source}_x") == dx)
        s.add(Real(f"{dest}_y") - Real(f"{source}_y") == dy)
    elif m := re.match(r"^(.+) is between (.+) and (.+)$", line):
        z,x,y = m.groups()
        s.add(Real(f"{z}_x") * 2 == (Real(f"{x}_x") + Real(f"{y}_x")))
        s.add(Real(f"{z}_y") * 2 == (Real(f"{x}_y") + Real(f"{y}_y")))
    else:
        raise ValueError(line)
    if s.check() == unsat:
        print(line)
        break

m = s.model()
print(f"Part 1: {m.evaluate(Real("SHOVEL_x"))},{m.evaluate(Real("SHOVEL_y"))}")
print(f"Part 2: {m.evaluate(Real("X_x"))},{m.evaluate(Real("X_y"))}")

for d in m.decls():
    if not m[d].is_int_value():
        print(f"{d.name()} = {m[d]}")