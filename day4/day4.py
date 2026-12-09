# ??bg?v??

def is_length_correct(code,x):
    groups = [[] for _ in range(x)]
    for i in range (len(code)):
        groups[i%x].append(code[i])
    for g in groups:
        if len(set(g) - {"?"}) > 1:
            return False
    return True

def shortest_barcode(code):
    x = len(set(code) - {"?"})
    if x < 2:
        return 1
    while not is_length_correct(code,x):
        x += 1
    return x


with open("data/day4.txt", "r") as file:
    barcodes = [line.strip() for line in file if line.strip()]

    sum = 0
    for code in barcodes:
        sum += shortest_barcode(code)
    print(sum)