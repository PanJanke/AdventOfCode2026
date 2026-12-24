import re
from pathlib import Path

# Format linii:
#   acc = acc + N            albo   acc = N - acc
#   ... if acc < M           albo   ... if acc > M   (warunek na bieżącej wartości acc)
LINE_RE = re.compile(r"^acc = (.+?)(?: if acc ([<>]) (-?\d+))?$")
ADD_RE = re.compile(r"^acc \+ (-?\d+)$")
SUB_RE = re.compile(r"^(-?\d+) - acc$")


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


if __name__ == "__main__":
    start = 2026
    program = parse("data/day11.txt")
    print(f"Wynik acc: {run(program, start)}")
