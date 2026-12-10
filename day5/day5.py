from itertools import product

def append(n, a):
    """Dopisuje liczbę a z prawej strony n: append(12, 34) -> 1234"""
    return int(str(n) + str(a))

def multiply(n, a):
    return n * a

def divide(n, a):
    """Dzielenie z zaokrągleniem w dół."""
    return n // a

def replace_digit(n, old, new):
    """Zamienia każde wystąpienie cyfry old na cyfrę new: replace_digit(1213, 1, 9) -> 9293"""
    return int(str(n).replace(str(old), str(new)))

def to_octal(n):
    """Zapis ósemkowy czytany jako liczba dziesiętna: to_octal(8) -> 10"""
    return int(oct(n)[2:])

def remove_last_digit(n):
    """Usuwa ostatnią cyfrę; dla liczby jednocyfrowej daje 0."""
    return n // 10


# Wywołania z ustalonymi argumentami - tu wpisz swoje wartości
OPERATIONS = [
    lambda n: append(n, 2),
    lambda n: append(n, 9),
    lambda n: multiply(n, 9),
    lambda n: multiply(n, 6),
    lambda n: divide(n, 2),
    lambda n: replace_digit(n, 0, 4),
    lambda n: replace_digit(n, 1, 9),
    to_octal,
    remove_last_digit,
]


results = set()
for k in range(1, 4):
    for combo in product(OPERATIONS, repeat=k):
        n = 0
        for f in combo:
            n = f(n)
        results.add(n)

print(sum(results))
