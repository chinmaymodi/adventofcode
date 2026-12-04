import time

start = time.time()

filename = "input.txt"
def checkequal(s, d):
    for i in range(d):
        c = None
        for j in range(i, len(s), d):
            x = s[j]
            if x == '?':
                continue
            if c is None:
                c = x
            elif c != x:
                return False
    return True
with open(filename, 'r') as inp:
    inp = [i.strip() for i in inp.readlines()]
    part1 = 0
    for line in inp:
        attempt = 1
        while attempt < len(line):
            if checkequal(line, attempt):
                break
            attempt += 1
        part1 += attempt
    inp = ''.join(inp)
    attempt = 1
    while attempt < len(inp):
        if checkequal(inp, attempt):
            break
        attempt += 1
    part2 = attempt
    print(part1)
    print(part2)
print('Total duration is', time.time() - start)