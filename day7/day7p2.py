import re
import sys
import math
from collections import deque


# punkt -> (x, y), dla punktów ze znanymi koordynatami
point_coor = {}

# punkt -> (typ, [punkty powiązane], przesunięcie)
#   "between": ("between", [A, B], None)
#   "offset":  ("offset",  [P],    (dx, dy))
point_relation = {}

# WSZYSTKIE relacje, razem z duplikatami (point_relation trzyma tylko ostatnią definicję punktu)
#   ("between", M, A, B)        -> 2M = A + B
#   ("offset",  P, Q, (dx, dy)) -> P = Q + (dx, dy)
relations = []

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
            relations.append(("between", point, a, b))
        else:
            m = re.fullmatch(r"is ([+-]?\d+),([+-]?\d+) from (\w+)", rest)
            dx, dy, ref = m.groups()
            point_relation[point] = ("offset", [ref], (int(dx), int(dy)))
            relations.append(("offset", point, ref, (int(dx), int(dy))))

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

def find_coords(target):
    required_points = find_required_points(target)
    required_points.reverse()
    print(required_points)

    for p in required_points:
        if p not in point_coor:
            point_coor[p] = compute(p)
    print(target + ":" + point_coor[target])

def propagate():
    # Chodzimy w kółko po wszystkich relacjach. Jeśli w relacji brakuje dokładnie
    # jednego punktu, wyliczamy go (także "do tyłu"). Koniec, gdy całe przejście nic nie zmieni.
    known = dict(point_coor)
    passes = 0
    changed = True
    while changed:
        changed = False
        passes += 1
        for rel in relations:
            if rel[0] == "offset":
                _, p, q, (dx, dy) = rel
                if p not in known and q in known:      # P = Q + d
                    qx, qy = known[q]
                    known[p] = (qx + dx, qy + dy)
                    changed = True
                elif q not in known and p in known:    # Q = P - d
                    px, py = known[p]
                    known[q] = (px - dx, py - dy)
                    changed = True
            else:
                _, m, a, b = rel
                missing = [pt for pt in (m, a, b) if pt not in known]
                if len(missing) != 1:
                    continue
                if missing[0] == m:                    # M = (A + B) / 2
                    (ax, ay), (bx, by) = known[a], known[b]
                    known[m] = ((ax + bx) // 2, (ay + by) // 2)
                else:                                  # brakujący koniec = 2M - drugi koniec
                    other = b if missing[0] == a else a
                    (mx, my), (ox, oy) = known[m], known[other]
                    known[missing[0]] = (2 * mx - ox, 2 * my - oy)
                changed = True
    return known, passes

known, passes = propagate()
all_points = set(point_coor) | {pt for rel in relations for pt in rel[1:4] if isinstance(pt, str)}
print(f"przejść: {passes}, znane: {len(known)}/{len(all_points)}")
print("X:", known.get("X", "nieznany"))


# ---------------- Eliminacja Gaussa na tym, co zostało ----------------
# Równanie = (współczynniki {punkt: liczba}, prawa strona x, prawa strona y).
# Współrzędne x i y mają te same współczynniki, różnią się tylko prawą stroną,
# więc liczymy oba układy naraz.

def build_equations(known):
    # Każda relacja -> równanie. Znane punkty przenosimy od razu na prawą stronę.
    equations = []
    for rel in relations:
        if rel[0] == "offset":
            _, p, q, (dx, dy) = rel
            terms, rx, ry = [(p, 1), (q, -1)], dx, dy          # P - Q = d
        else:
            _, m, a, b = rel
            terms, rx, ry = [(m, 2), (a, -1), (b, -1)], 0, 0   # 2M - A - B = 0
        coefs = {}
        for pt, c in terms:
            if pt in known:
                kx, ky = known[pt]
                rx -= c * kx
                ry -= c * ky
            else:
                coefs[pt] = coefs.get(pt, 0) + c
        coefs = {pt: c for pt, c in coefs.items() if c != 0}
        if coefs:  # relacje bez niewiadomych pomijamy
            equations.append((coefs, rx, ry))
    return equations

def simplify(coefs, rx, ry):
    # Dzielimy całe równanie przez NWD, żeby liczby nie puchły.
    g = math.gcd(*coefs.values(), rx, ry)
    if g > 1:
        coefs = {pt: c // g for pt, c in coefs.items()}
        rx //= g
        ry //= g
    return coefs, rx, ry

def eliminate(eq, var, pivot_eq):
    # Usuwa zmienną var z eq przy pomocy pivot_eq, tylko na intach:
    # eq * p - pivot_eq * c, gdzie p i c to współczynniki var w obu równaniach.
    coefs, rx, ry = eq
    pcoefs, prx, pry = pivot_eq
    c, p = coefs[var], pcoefs[var]
    new = {pt: v * p for pt, v in coefs.items()}
    for pt, v in pcoefs.items():
        new[pt] = new.get(pt, 0) - v * c
    new = {pt: v for pt, v in new.items() if v != 0}
    return simplify(new, rx * p - prx * c, ry * p - pry * c)

def gauss(equations):
    # pivots: zmienna -> równanie, w którym ta zmienna "rządzi".
    # Pilnujemy, żeby każda zmienna-pivot występowała tylko w SWOIM równaniu (Gauss-Jordan).
    pivots = {}
    for eq in equations:
        # 1. Wyrzucamy z nowego równania wszystkie zmienne, które już mają pivot.
        for var in list(eq[0]):
            if var in pivots and var in eq[0]:
                eq = eliminate(eq, var, pivots[var])
        coefs, rx, ry = eq
        if not coefs:
            # Zostało 0 = coś: równanie nic nowego nie wnosi (albo dane są sprzeczne).
            if rx != 0 or ry != 0:
                print("SPRZECZNOŚĆ w danych!")
            continue
        # 2. Wybieramy dowolną zmienną z tego równania na nowy pivot.
        var = next(iter(coefs))
        pivots[var] = eq
        # 3. Wyrzucamy tę zmienną ze wszystkich starszych równań-pivotów.
        for other, other_eq in pivots.items():
            if other != var and var in other_eq[0]:
                pivots[other] = eliminate(other_eq, var, eq)
    return pivots

equations = build_equations(known)
pivots = gauss(equations)
print(f"równań: {len(equations)}, pivotów: {len(pivots)}")

coefs, rx, ry = pivots["X"]
if list(coefs) == ["X"]:
    k = coefs["X"]  # k * X = (rx, ry)
    print("X:", (rx // k, ry // k))
else:
    print("X nie jest wyznaczony jednoznacznie, zależy od:", [pt for pt in coefs if pt != "X"])




