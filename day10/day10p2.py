import heapq
from collections import deque
from itertools import combinations

# Zwykły BFS jest tu za wolny, bo przeszukuje stany warstwami i wszystkie po kolei.
# Używamy A* z heurystyką: zamiast warstw wybiera stan wg priorytetu f = g + h,
# więc najpierw rozwija te stany, które wyglądają najbardziej obiecująco.

# Przykład dla tablicy 2:
# A*: 24 komendy, rozwinął 237 stanów, zapamiętał 563.
# Zwykły BFS (szacunek): doszedł do głębokości 21 i zebrał 12,4 mln stanów w 174 s.
# Wynik 24 wymagałby jeszcze trzech warstw, czyli łącznie około 80–90 mln stanów
# i rzędu 1,5 godziny. Liczba to ekstrapolacja, nie zmierzony wynik.

# Skąd bierze się heurystyka: liczymy dokładnie wynik dla pojedynczych robotów
# oraz dla par. Wynik dla podzbioru robotów jest zawsze mniejszy lub równy wynikowi
# dla wszystkich robotów, bo pełne rozwiązanie zawiera w sobie rozwiązanie dla
# podzbioru. Dlatego maksimum tych wyników jest bezpiecznym dolnym oszacowaniem
# i A* nie traci optymalności, a może odrzucać stany, które nie mogą prowadzić
# do najkrótszego wyniku.

# Wczytanie tablic - kolejne labirynty oddzielone są pustą linią
with open("data/day10.txt", "r") as file:
    blocks = file.read().strip().split("\n\n")
grids = [[list(line) for line in block.splitlines()] for block in blocks]

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))  # góra, dół, lewo, prawo
INF = float("inf")


# ---------------------------------------------------------------------------
# KROK 1: tablice przejść dla każdego robota
# ---------------------------------------------------------------------------
def build_robot(grid, start):
    """Zamienia sektor jednego robota na mały automat.

    Wolne pola sektora (osiągalne z '@') dostają numery 0..k-1.
    nxt[i][d] = numer pola, na którym robot wyląduje, stojąc na polu i
    i dostając komendę d (jeśli przed nim ściana - zostaje na i).
    Zwraca (nxt, numer_startu, numer_S).
    """
    # Flood fill od '@' - zbiera wszystkie pola sektora i nadaje im numery
    index = {start: 0}
    cells = [start]
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRECTIONS:
            nb = (r + dr, c + dc)
            if grid[nb[0]][nb[1]] != "#" and nb not in index:
                index[nb] = len(cells)
                cells.append(nb)
                queue.append(nb)

    # Tablica przejść: dla każdego pola i każdej komendy - pole docelowe
    nxt = []
    for r, c in cells:
        row = []
        for dr, dc in DIRECTIONS:
            nb = (r + dr, c + dc)
            row.append(index[nb] if nb in index else index[(r, c)])
        nxt.append(tuple(row))

    goal = next(i for i, (r, c) in enumerate(cells) if grid[r][c] == "S")
    return nxt, 0, goal


# ---------------------------------------------------------------------------
# KROK 2a: dokładne odległości dla pojedynczych robotów i par robotów
# ---------------------------------------------------------------------------
def exact_distances(robots_nxt, goals):
    """Rozwiązuje DOKŁADNIE mały problem: kilka robotów (1 lub 2) sterowanych
    wspólnymi komendami. Dla każdej kombinacji ich pozycji zwraca najmniejszą
    liczbę komend, po której wszystkie stoją na swoich S.

    Liczymy to BFS-em WSTECZ od stanu "wszyscy na S": najpierw budujemy
    odwróconą listę krawędzi (skąd można przyjść do danego stanu), potem
    jednym BFS-em dostajemy odległość od każdego stanu do celu naraz.
    Bierzemy pod uwagę WSZYSTKIE sekwencje komend - także takie, gdzie
    jeden robot czeka dociśnięty do ściany, a drugi się ustawia.
    """
    sizes = [len(n) for n in robots_nxt]

    # Stan (p0, p1, ...) kodujemy jako jedną liczbę, żeby trzymać dist w liście
    def encode(pos):
        code = 0
        for p, k in zip(pos, sizes):
            code = code * k + p
        return code

    def all_states():
        states = [()]
        for k in sizes:
            states = [s + (p,) for s in states for p in range(k)]
        return states

    # Odwrócone krawędzie: reverse[cel] = lista stanów, z których jedną komendą trafiamy do cel
    total = 1
    for k in sizes:
        total *= k
    reverse = [[] for _ in range(total)]
    for state in all_states():
        src = encode(state)
        for d in range(4):
            dst = encode(tuple(n[p][d] for n, p in zip(robots_nxt, state)))
            reverse[dst].append(src)

    # BFS wstecz od celu
    dist = [INF] * total
    start = encode(goals)
    dist[start] = 0
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for prev in reverse[cur]:
            if dist[prev] == INF:
                dist[prev] = dist[cur] + 1
                queue.append(prev)
    return dist


# ---------------------------------------------------------------------------
# KROK 2b: A* po stanach wszystkich robotów
# ---------------------------------------------------------------------------
def solve(grid):
    starts = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    robots = [build_robot(grid, s) for s in starts]
    nxts = [r[0] for r in robots]
    start = tuple(r[1] for r in robots)
    goals = tuple(r[2] for r in robots)
    sizes = [len(n) for n in nxts]
    n = len(robots)

    # Heurystyka - tabele dokładnych odległości:
    #  - dla każdego robota osobno (dist_single[i][pole])
    #  - dla każdej pary (dist_pair[(i,j)][pole_i * k_j + pole_j])
    # Każda z tych liczb to dokładny wynik MNIEJSZEGO problemu, więc nigdy
    # nie jest większa niż wynik dla wszystkich robotów (dowolne pełne
    # rozwiązanie jest też rozwiązaniem dla podzbioru robotów).
    dist_single = [exact_distances([nxts[i]], (goals[i],)) for i in range(n)]
    pairs = list(combinations(range(n), 2))
    dist_pair = {(i, j): exact_distances([nxts[i], nxts[j]], (goals[i], goals[j])) for i, j in pairs}

    def heuristic(state):
        """Dolne ograniczenie liczby pozostałych komend:
        maksimum po pojedynczych robotach i po wszystkich parach.
        INF oznacza, że z tego stanu nie da się już dojść do celu."""
        h = max(dist_single[i][state[i]] for i in range(n))
        for i, j in pairs:
            d = dist_pair[(i, j)][state[i] * sizes[j] + state[j]]
            if d > h:
                h = d
        return h

    # A*: kolejka priorytetowa po f = g + h.
    #  g    - liczba komend wykonanych od startu (znana dokładnie)
    #  h    - heurystyka (nigdy nie przeszacowuje)
    # Przy równym f bierzemy stan z większym g (-g w krotce), bo jest
    # "bliżej końca" - to tylko przyspiesza, nie zmienia wyniku.
    # Stany z dużym f NIE są wyrzucane - czekają w kolejce na swoją kolej.
    h0 = heuristic(start)
    if h0 == INF:
        return None
    heap = [(h0, 0, start)]
    best_g = {start: 0}  # najmniejsze znane g dla każdego stanu
    expanded = 0

    while heap:
        _, neg_g, state = heapq.heappop(heap)
        g = -neg_g
        if g > best_g[state]:
            continue  # nieaktualny wpis - do tego stanu znaleźliśmy już krótszą drogę
        if state == goals:
            print(f"    rozwinięto stanów: {expanded}, zapamiętano: {len(best_g)}")
            return g
        expanded += 1

        for d in range(4):
            # Jedna komenda d dla wszystkich robotów naraz - sam odczyt z tablic
            new_state = tuple(nxts[i][state[i]][d] for i in range(n))
            new_g = g + 1
            if new_g < best_g.get(new_state, INF):
                h = heuristic(new_state)
                if h == INF:
                    continue  # z tego stanu nie da się dojść do S dla pewnej pary robotów - odrzucamy
                best_g[new_state] = new_g
                heapq.heappush(heap, (new_g + h, -new_g, new_state))
    return None


total = 1
for i, grid in enumerate(grids, 1):
    steps = solve(grid)
    print(f"Tablica {i}: komend = {steps}")
    total *= steps
print(total)
