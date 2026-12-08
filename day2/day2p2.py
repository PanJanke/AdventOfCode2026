#roygbv
with open("data/day2.txt", "r") as file:
    letters = list(file.read().strip())
r_count = letters.count('r')
v_count = letters.count('v')
b_count = letters.count('b')
g_count = letters.count('g')
y_count = letters.count('y')
o_count = letters.count('o')

result = 6 * r_count

result += 6 * (v_count-1) + 5
result += 6 * (b_count-1) + 5
result += 6 * (g_count-1) + 5
result += 6 * (y_count-1) + 5
result += 6 * (o_count-1) + 5
print(result)