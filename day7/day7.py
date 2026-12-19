import re
import sys
from collections import deque
TARGET = "SHOVEL"

# punkt -> (x, y), dla punktów ze znanymi koordynatami
point_coor = {}

# punkt -> (typ, [punkty powiązane], przesunięcie)
#   "between": ("between", [A, B], None)
#   "offset":  ("offset",  [P],    (dx, dy))
point_relation = {}

path = "data/day7.txt"
with open(path, "r") as file:
    for line in file:
        line = line.strip()
        if not line:
            continue
        point, rest = line.split(" ", 1)
        if rest.startswith("is at"):
            x, y = map(int, re.findall(r"-?\d+", rest))
            point_coor[point] = (x, y)
        elif rest.startswith("is between"):
            m = re.fullmatch(r"is between (\w+) and (\w+)", rest)
            a, b = m.groups()
            point_relation[point] = ("between", [a, b], None)
        else:
            m = re.fullmatch(r"is ([+-]?\d+),([+-]?\d+) from (\w+)", rest)
            dx, dy, ref = m.groups()
            point_relation[point] = ("offset", [ref], (int(dx), int(dy)))

def compute(point):
    kind, deps, offset = point_relation[point]
    if kind == "offset":
        x, y = point_coor[deps[0]]
        dx, dy = offset
        return (x + dx, y + dy)
    (xa, ya), (xb, yb) = point_coor[deps[0]], point_coor[deps[1]]
    return ((xa + xb) // 2 , (ya + yb) // 2)


def find_required_points(target):
    queue = deque([target])
    visited = set() # pomocniczy zeby nie wpasc w cykle.
    required = [] # używam listy, po odwruceniu kolejnosci mam gotowa sciezke wyznaczania TARGET
    while queue:
        point = queue.popleft()

        if point in visited:
            continue
        visited.add(point)
        required.append(point)

        if point in point_relation:
            _, deps, _ = point_relation[point] # _ znaczy ze interesuje nas tylko srodek z ("between", [A, B], None)
            queue.extend(deps) #extend dodaje wszystkie elementy z listy deps

    return required

required_points = find_required_points(TARGET)
required_points.reverse()
print(required_points)

for p in required_points:
    if p not in point_coor:
        point_coor[p] = compute(p)
print(point_coor[TARGET])





