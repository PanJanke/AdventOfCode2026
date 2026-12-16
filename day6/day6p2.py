from collections import deque

def shortest_path(graph, start, end):
    queue = deque([(start, [start])])
    visited = {start}

    while queue:
        node, path = queue.popleft()

        if node == end:
            return path

        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))

    return None


def read_data(path="data/day6.txt"):
    data = []
    with open(path, "r") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            a, rest = line.split("-", 1)
            numbers = [int(x) for x in rest.split(",")]
            data.append((int(a), numbers))
    return data

data = read_data()

neighbours_map = {}

for a, numbers in data:
    if a not in neighbours_map:
        neighbours_map[a] = []
    neighbours_map[a] += numbers
    for num in numbers:
        if num not in neighbours_map:
            neighbours_map[num] = []
        neighbours_map[num] += [a]

x = 2026
A = 1
B = 2
C = 3
A_ = (47,30)
B_ = (29,59)
C_ = (56,35)

path_A_x = len(shortest_path(neighbours_map,A,x)) - 1
path_B_x = len(shortest_path(neighbours_map,B,x)) - 1
path_C_x = len(shortest_path(neighbours_map,C,x)) - 1

print(path_A_x)
print(path_B_x)
print(path_C_x)

dists = [path_A_x, path_B_x, path_C_x]
points = [A_, B_, C_]

result = []
# szukany punkt jest w odległości path_A_x od A, więc nie może być dalej w żadnej osi
for x in range(A_[0] - path_A_x, A_[0] + path_A_x + 1):
    for y in range(A_[1] - path_A_x, A_[1] + path_A_x + 1):
        if all(abs(px - x) + abs(py - y) == d for (px, py), d in zip(points, dists)):
            result.append((x, y))

print(result)
# it gets 13 points of possible solution ,these points are on a line which 3 rombs meets (in manhatan distnace from point is romb not circle)
