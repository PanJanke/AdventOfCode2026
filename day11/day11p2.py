import re
from pathlib import Path

# Plik z instrukcjami: data/day11.txt (w katalogu głównym repozytorium)
INPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "day11.txt"

# Cel: znaleźć wszystkie startowe acc, dla których końcowe acc == TARGET
TARGET = 2026

# Format linii:
#   acc = acc + N            albo   acc = N - acc
#   ... if acc < M           albo   ... if acc > M   (warunek na bieżącej wartości acc)
LINE_RE = re.compile(r"^acc = (.+?)(?: if acc ([<>]) (-?\d+))?$")
ADD_RE = re.compile(r"^acc \+ (-?\d+)$")
SUB_RE = re.compile(r"^(-?\d+) - acc$")

INF = float("inf")


def parse(path):
    """Zamienia każdą linię pliku na krotkę (rodzaj, liczba, warunek)."""
    program = []
    with open(path, "r") as file:
        for nr, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue
            m = LINE_RE.match(line)
            if not m:
                raise ValueError(f"Linia {nr}: nieprawidłowa składnia: {line!r}")
            expr, op, value = m.groups()

            if (add := ADD_RE.match(expr)):
                kind, number = "add", int(add.group(1))
            elif (sub := SUB_RE.match(expr)):
                kind, number = "sub", int(sub.group(1))
            else:
                raise ValueError(f"Linia {nr}: nieznane wyrażenie: {expr!r}")

            condition = (op, int(value)) if op else None
            program.append((kind, number, condition))
    return program


def run(program, acc):
    """Wykonuje instrukcje po kolei, zaczynając od wartości acc."""
    for kind, number, condition in program:
        if condition is not None:
            op, value = condition
            if op == ">" and not acc > value:
                continue
            if op == "<" and not acc < value:
                continue
        acc = acc + number if kind == "add" else number - acc
    return acc


# --- Część 2: idziemy od końca ---
# Zbiór dozwolonych wartości przechowujemy jako listę rozłącznych przedziałów [lo, hi]
# (liczby całkowite, granice mogą być nieskończone).

def clip(intervals, lo, hi):
    """Przycina przedziały do zakresu [lo, hi]."""
    result = []
    for a, b in intervals:
        a, b = max(a, lo), min(b, hi)
        if a <= b:
            result.append((a, b))
    return result


def invert_op(intervals, kind, number):
    """Zbiór wartości przed instrukcją bezwarunkową, dający wynik w intervals.
    add: y = x + n  ->  x = y - n
    sub: y = n - x  ->  x = n - y  (przedział odbija się lustrzanie)"""
    if kind == "add":
        return [(a - number, b - number) for a, b in intervals]
    return [(number - b, number - a) for a, b in intervals]


def merge(intervals):
    """Sortuje i scala nakładające się lub sąsiadujące przedziały."""
    intervals = sorted(intervals)
    merged = []
    for a, b in intervals:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    return merged


def solve(program, target):
    """Cofa się przez program i zwraca przedziały wszystkich startowych wartości."""
    allowed = [(target, target)]  # wartości acc dozwolone PO aktualnej instrukcji
    for kind, number, condition in reversed(program):
        if condition is None:
            allowed = invert_op(allowed, kind, number)
            continue

        op, value = condition
        if op == ">":
            # warunek niespełniony: x <= value, wynik to x
            not_taken = clip(allowed, -INF, value)
            # warunek spełniony: x >= value + 1, wynik to f(x) w allowed
            taken = clip(invert_op(allowed, kind, number), value + 1, INF)
        else:
            # warunek niespełniony: x >= value, wynik to x
            not_taken = clip(allowed, value, INF)
            # warunek spełniony: x <= value - 1, wynik to f(x) w allowed
            taken = clip(invert_op(allowed, kind, number), -INF, value - 1)

        allowed = merge(not_taken + taken)
    return allowed


def count(intervals):
    """Liczy liczby całkowite w rozłącznych przedziałach."""
    if any(a == -INF or b == INF for a, b in intervals):
        raise ValueError("Zbiór rozwiązań jest nieskończony")
    return sum(b - a + 1 for a, b in intervals)


if __name__ == "__main__":
    program = parse(INPUT_PATH)
    solutions = solve(program, TARGET)
    print(f"Liczba przedziałów: {len(solutions)}")
    print(f"Liczba wartości startowych dających {TARGET}: {count(solutions)}")
