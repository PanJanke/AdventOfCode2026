def print_array(grid):
    for row in grid:
        print("".join(row))

with open("data/day9.txt", "r") as file:
#with open("data/test.txt", "r") as file:
    grid = [list(line.rstrip("\n")) for line in file if line.strip()]

# Otoczenie tablicy ramką ze znaków '#'
width = len(grid[0]) + 2
grid = [["#"] * width] + [["#"] + row + ["#"] for row in grid] + [["#"] * width]
print_array(grid)

left = ['F','L','-']
right = ['7','J','-']
up = ['7','F','|']
down = ['L','J','|']

left_dot = ['F','L','-','.']
right_dot = ['7','J','-','.']
up_dot = ['7','F','|','.']
down_dot = ['L','J','|','.']

# Każdy podkwadrat 3x3, którego środkiem jest pole z oryginalnej tablicy
changed = True
while changed:
    changed = False
    for r in range(1, len(grid) - 1):
        for c in range(1, len(grid[0]) - 1):
            square = [row[c - 1:c + 2] for row in grid[r - 1:r + 2]]
            if square[1][1] == '.':
                #First check inserts that I'm 100% sure
                #F
                if((square[2][1] in down and square[1][2] in right) or
                   (square[0][1] not in up_dot and square[1][0] not in left_dot)):
                    grid[r][c] = 'F'
                    changed = True
                    continue
                #7
                if((square[2][1] in down and square[1][0] in left) or
                   (square[0][1] not in up_dot and square[1][2] not in right_dot)):
                    grid[r][c] = '7'
                    changed = True
                    continue
                #J
                if((square[0][1] in up and square[1][0] in left) or
                   (square[2][1] not in down_dot and square[1][2] not in right_dot)):
                    grid[r][c] = 'J'
                    changed = True
                    continue
                #L
                if((square[0][1] in up and square[1][2] in right) or
                   (square[2][1] not in down_dot and square[1][0] not in left_dot)):
                    grid[r][c] = 'L'
                    changed = True
                    continue
                #|
                if(square[0][1] in up and square[2][1] in down):
                    grid[r][c] = '|'
                    changed = True
                    continue
                #-
                if(square[1][2] in right and square[1][0] in left):
                    grid[r][c] = '-'
                    changed = True
                    continue

                #if we dont insert any corner with 100% sure:
                possible = []
                #F
                if(square[2][1] in down_dot and square[1][2] in right_dot and square[0][1] not in up and square[1][0] not in left):
                    possible.append('F')
                #7
                if(square[2][1] in down_dot and square[1][0] in left_dot and square[0][1] not in up and square[1][2] not in right):
                    possible.append('7')
                #J
                if(square[0][1] in up_dot and square[1][0] in left_dot and square[2][1] not in down and square[1][2] not in right):
                    possible.append('J')
                #L
                if(square[0][1] in up_dot and square[1][2] in right_dot and square[2][1] not in down and square[1][0] not in left):
                    possible.append('L')
                #-
                if(square[1][0] in left_dot and square[1][2] in right_dot):
                    possible.append('-')
                #|
                if(square[0][1] in up_dot and square[2][1] in down_dot):
                    possible.append('|')
                if len(possible) == 1:
                    grid[r][c] = possible[0]
                    changed = True

# Usunięcie ramki z '#'
grid = [row[1:-1] for row in grid[1:-1]]
print_array(grid)

# Zapis finalnej tablicy do pliku
with open("day9 p2.txt", "w") as file:
    for row in grid:
        file.write("".join(row) + "\n")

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
