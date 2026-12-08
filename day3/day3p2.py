with open("data/day3.txt", "r") as file:
    grid = [list(line.strip()) for line in file if line.strip()]

squares = set()

def rotated_square_counter(x, y):
    Ax = x
    Ay = y

    for x in range(Ax, len(grid)):
        for y in range(Ay + 1, len(grid[x])):
            if grid[x][y] == '#':
                dx = x - Ax
                dy = y - Ay

                x3 = x - dy
                y3 = y + dx

                x4 = Ax - dy
                y4 = Ay + dx

                if (0 <= x3 < len(grid)
                    and 0 <= x4 < len(grid)
                    and 0 <= y3 < len(grid[x3])
                    and 0 <= y4 < len(grid[x4])):

                    if grid[x3][y3] == '#' and grid[x4][y4] == '#':
                        square = frozenset([
                            (Ax, Ay), (x, y), (x3, y3), (x4, y4)
                        ])
                        squares.add(square)


for x in range(len(grid)):
    for y in range(len(grid[x])):
        if grid[x][y] == '#':
            rotated_square_counter(x, y)

print(len(squares))