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

# graph peeling, very interesting approach
neighbours = {k: set(v) for k, v in neighbours_map.items()}
while len(neighbours) > 1:
    remove_set = {k for k, v in neighbours.items() if len(v) < 4}
    if not remove_set:
        break  # nic do usunięcia — inaczej nieskończona pętla
    for k in remove_set:
        del neighbours[k]
    for k in neighbours:
        neighbours[k] = neighbours[k] - remove_set

print(neighbours)
