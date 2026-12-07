base = "roygbvroygbv"


def steps_calculator(curr, next):
    curr_pos = base.find(curr)
    curr_next = base.find(next, curr_pos+1)
    return curr_next - curr_pos

if __name__ == "__main__":
    with open("data/day2.txt", "r") as file:
        letters = list(file.read().strip())

    result = 0
    curr = 'r'
    for letter in letters:
        steps = steps_calculator(curr, letter)
        result += steps
        curr = letter
    print(result)


