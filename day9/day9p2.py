def print_array(grid):
    for row in grid:
        print("".join(row))

# Wejście = wynik części 1 (pola pewne są już wypełnione)
with open("data/day9p2.txt", "r") as file:
    grid = [list(line.rstrip("\n")) for line in file if line.strip()]

ROWS, COLS = len(grid), len(grid[0])

# Dla każdego symbolu: w których kierunkach ma wyjścia.
# Kierunek to (dr, dc): góra (-1,0), dół (1,0), lewo (0,-1), prawo (0,1).
EXITS = {
    '|': [(-1, 0), (1, 0)],
    '-': [(0, -1), (0, 1)],
    'L': [(-1, 0), (0, 1)],
    'J': [(-1, 0), (0, -1)],
    '7': [(1, 0), (0, -1)],
    'F': [(1, 0), (0, 1)],
}
symbols = list(EXITS)

directions = [
    (-1, 0),  # góra
    (1, 0),   # dół
    (0, -1),  # lewo
    (0, 1)    # prawo
]

# Liczba pól, przez które musi przejść jedna, wspólna pętla (wszystko poza '#')
TOTAL_CELLS = sum(1 for row in grid for ch in row if ch != '#')


def inside(r, c):
    return 0 <= r < ROWS and 0 <= c < COLS


def points_at(r, c, dr, dc):
    """Czy kratka (r, c) ma wyjście w kierunku (dr, dc)?"""
    return grid[r][c] in EXITS and (dr, dc) in EXITS[grid[r][c]]


# Zbieranie współrzędnych '.' dla każdej z wysp
def dfs(r, c, island):
    if (r, c) in visited:
        return

    visited.add((r, c))
    island.append((r, c))

    for dr, dc in directions:
        nr, nc = r + dr, c + dc
        if inside(nr, nc) and grid[nr][nc] == '.' and (nr, nc) not in visited:
            dfs(nr, nc, island)


def get_possible_symbols(r, c):
    """Symbole, które pasują do już ustalonych sąsiadów kratki (r, c).

    Dla każdego z 4 kierunków:
      - sąsiad to '.'                       -> brak ograniczenia (sprawdzi to sąsiad, gdy będzie wypełniany),
      - sąsiad wskazuje na mnie             -> ja MUSZĘ mieć wyjście w jego stronę,
      - sąsiad nie wskazuje na mnie,
        jest '#' albo to brzeg planszy      -> ja NIE MOGĘ mieć wyjścia w jego stronę.
    """
    possible = []
    for s in symbols:
        ok = True
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if inside(nr, nc) and grid[nr][nc] == '.':
                continue
            neighbor_points_back = inside(nr, nc) and points_at(nr, nc, -dr, -dc)
            i_point_there = (dr, dc) in EXITS[s]
            if i_point_there != neighbor_points_back:
                ok = False
                break
        if ok:
            possible.append(s)
    return possible


def loop_length(r, c):
    """Idzie po rurkach od (r, c) jednym z jej wyjść.

    Zwraca długość pętli, jeśli wróci do (r, c), albo None, jeśli ścieżka
    urwie się na kropce (czyli pętla nie jest zamknięta).
    """
    prev = (r, c)
    dr, dc = EXITS[grid[r][c]][0]
    cur = (r + dr, c + dc)
    length = 1
    while cur != (r, c):
        cr, cc = cur
        if grid[cr][cc] not in EXITS:      # trafiliśmy na '.', ścieżka otwarta
            return None
        # z dwóch wyjść bieżącej kratki bierzemy to, które nie prowadzi z powrotem
        nxt = None
        for dr, dc in EXITS[grid[cr][cc]]:
            if (cr + dr, cc + dc) != prev:
                nxt = (cr + dr, cc + dc)
        prev, cur = cur, nxt
        length += 1
    return length


def placement_ok(r, c, dots_left):
    """Czy symbol właśnie wstawiony w (r, c) nie łamie zasady jednej pętli.

    dots_left = ile kropek zostało na CAŁEJ planszy po tym wstawieniu.
      - nie zamyka pętli                    -> OK,
      - zamyka pętlę, a kropki jeszcze są   -> źle (powstałaby druga, mała pętla),
      - zamyka pętlę jako ostatnia kratka   -> OK tylko, gdy pętla obejmuje wszystkie pola.
    """
    length = loop_length(r, c)
    if length is None:
        return True
    return dots_left == 0 and length == TOTAL_CELLS


def count_fillings(island, index, dots_left, found, limit=2):
    """Backtracking po kratkach wyspy. Zlicza pełne, poprawne wypełnienia.

    found = lista znalezionych wypełnień (każde to lista symboli w kolejności `island`).
    Przerywamy po `limit` rozwiązaniach: wystarczy wiedzieć, czy jest dokładnie jedno.
    """
    if len(found) >= limit:
        return
    if index == len(island):
        found.append([grid[r][c] for r, c in island])
        return

    r, c = island[index]
    for symbol in get_possible_symbols(r, c):
        grid[r][c] = symbol
        if placement_ok(r, c, dots_left - 1):
            count_fillings(island, index + 1, dots_left - 1, found, limit)
        grid[r][c] = '.'      # cofnięcie zmiany


# 1. Znajdowanie wysp
visited = set()
islands = []
for r in range(ROWS):
    for c in range(COLS):
        if grid[r][c] == '.' and (r, c) not in visited:
            island = []
            dfs(r, c, island)
            islands.append(island)

dots_left = sum(len(island) for island in islands)
print(f"Wysp: {len(islands)}, kropek: {dots_left}")

# 2. Rundy: wpisujemy tylko wyspy, które mają DOKŁADNIE jedno wypełnienie.
#    Wyspy niejednoznaczne czekają, bo w kolejnej rundzie sąsiednie wyspy
#    będą już wypełnione i loop_length zobaczy więcej gotowych ścieżek.

#dla tych danych nie jest to konieczne ale gdyby w rundzie nie uzupelniono zadnej wyspy,
# trzeba bylo by sprawdzac po kolei kazde mozliwe kombinacje
remaining = islands
round_no = 0
while remaining:
    round_no += 1
    postponed = []
    for island in remaining:
        found = []
        count_fillings(island, 0, dots_left, found)
        if len(found) == 1:
            for (r, c), symbol in zip(island, found[0]):
                grid[r][c] = symbol
            dots_left -= len(island)
        else:
            # 0 opcji oznaczałoby błąd w danych / wcześniejszym wypełnieniu,
            # 2+ opcji: decyzję zostawiamy na kolejną rundę
            postponed.append(island)

    print(f"Runda {round_no}: wypełniono {len(remaining) - len(postponed)}, zostało {len(postponed)}")
    if len(postponed) == len(remaining):
        print("Brak postępu - potrzebny byłby backtracking między wyspami.")
        break
    remaining = postponed

# 3. Kontrola końcowa: jedna pętla przez wszystkie pola poza '#'
start = next((r, c) for r in range(ROWS) for c in range(COLS) if grid[r][c] in EXITS)
ok = dots_left == 0 and loop_length(*start) == TOTAL_CELLS
print("Jedna pętla przez całą planszę:", ok)

# 4. Zapis wypełnionej tablicy do pliku
with open("data/day9p2_wynik.txt", "w") as file:
    for row in grid:
        file.write("".join(row) + "\n")

# 5. Liczenie czasu uzupełnienia (jak w części 1)
base_times = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13
}
total = 0

for r, row in enumerate(grid):
    for c, tile in enumerate(row):
        if tile in base_times:
            factor = 1 + r + 1000 * c
            total += base_times[tile] * factor
print(total)
