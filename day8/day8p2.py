import math
SEED = 'tqwjdmvk'
START = 100000000001622
LENGTH = 16


def get_char(index):
    while index >= len(SEED):
        # Znajdujemy iterację, w której powstał znak
        # długość stringa po n iteracjach to L = 8 + n(n+1)/2
        step = math.ceil((-1 + math.sqrt(1 + 8 * (index - len(SEED) + 1))) / 2)

        # Długość stringa przed tą iteracją
        previous_length = len(SEED) + (step - 1) * step // 2

        # Pozycja znaku wewnątrz dopisanego fragmentu
        position = index - previous_length

        # Cofamy się przez odwrócenie fragmentu
        index = step - 1 + step - 1 - position

    return SEED[index]


result = ''.join(get_char(i) for i in range(START - 1, START + LENGTH - 1))

print(result)