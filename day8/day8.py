SEED = 'tqwjdmvk'
START = 1622
LENGTH = 16

word = SEED
step = 1
while len(word) < START + LENGTH:
    start = step - 1
    substring = word[start:start+step]
    #print(substring)
    word += substring[::-1]
    #print(word)
    step += 1
print(word[START-1:START+LENGTH-1])


