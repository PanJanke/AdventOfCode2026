with open("data/day3.txt", "r") as file:
    grid = [list(line.strip()) for line in file if line.strip()]

def square_counter(x,y):
    counter = 0
    max_side = min(len(grid) - 1 - x, len(grid[x]) - 1 - y)

    for side in range(1, max_side + 1):
        if (
            grid[x][y] == '#'
            and grid[x + side][y] == '#'
            and grid[x][y + side] == '#'
            and grid[x + side][y + side] == '#'
        ):
            counter += 1

    return counter


counter = 0
for x in range(len(grid)):
    for y in range(len(grid[x])):
        counter += square_counter(x, y)

print(counter)


