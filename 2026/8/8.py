import time

start = time.time()

filename = 'input.txt'


def read_at(seed, start, length):
    base = len(seed)
    need = start - 1 + length
    lo, hi = 0, 1
    while base + hi * (hi + 1) // 2 < need:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if base + mid * (mid + 1) // 2 >= need:
            hi = mid
        else:
            lo = mid + 1
    blocks = lo
    out = []
    for k in range(start - 1, start - 1 + length):
        n = blocks
        while k >= base:
            lo, hi = 1, n
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if base + mid * (mid - 1) // 2 <= k:
                    lo = mid
                else:
                    hi = mid - 1
            m = lo
            k = 2 * m - 2 - (k - (base + m * (m - 1) // 2))
            n = m - 1
        out.append(seed[k])
    return ''.join(out)

with open(filename, 'r') as inp:
    line = inp.readline().strip()
    _, seed = line.split()
    seed2 = seed
    line = inp.readline().strip().split()
    startindex = int(line[-1])
    line = inp.readline().strip().split()
    passwordlength = int(line[-1])
    i = 0
    while len(seed) < startindex + passwordlength + 1:
        seed = seed + seed[i:i+(i+1)][::-1]
        i += 1
    part1 = seed[startindex-1:startindex+passwordlength-1]
    print(part1)
    startindex += 100000000000000
    part2 = read_at(seed2, startindex, passwordlength)
    print(part2)


print('Total duration is', time.time() - start)
