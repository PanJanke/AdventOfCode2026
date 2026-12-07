from collections import Counter

with open("data/day1.txt", "r") as file:
    ids = [int(line.strip()) for line in file if line.strip()]

# Znajdź 3 najczęściej i 3 najrzadziej występujące ID
counts = Counter(ids)
top_three = counts.most_common(3)
bottom_three = sorted(counts.items(), key=lambda item: item[1])[:3]

# Pomnóż wartości ID z obu list
top_result = 1
bottom_result = 1

for identifier, _ in top_three:
    top_result *= identifier

for identifier, _ in bottom_three:
    bottom_result *= identifier

print(f"Iloczyn 3 najczęstszych ID: {top_result}")
print(f"Iloczyn 3 najrzadszych ID: {bottom_result}")
