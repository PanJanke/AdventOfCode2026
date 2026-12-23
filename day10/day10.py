from collections import deque


# Wczytanie tablic - kolejne labirynty oddzielone są pustą linią
with open("data/day10.txt", "r") as file:
    blocks = file.read().strip().split("\n\n")
grids = [[list(line) for line in block.splitlines()] for block in blocks]


def bfs(grid, start_r, start_c):
    """BFS na kolejce: pola odwiedzamy warstwami po liczbie kroków,
    więc pierwsze napotkane S jest zawsze najbliższe."""
    queue = deque([(start_r, start_c, 0)])
    visited = {(start_r, start_c)}
    while queue:
        r, c, steps = queue.popleft()
        if grid[r][c] == "S":
            return steps
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if grid[nr][nc] != "#" and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc, steps + 1))
    return None

total = 1
for grid in grids:
    sum = 0
    robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    for r, c in robots:
        steps = bfs(grid, r, c)
        sum += steps
    total *= sum
print(total)
