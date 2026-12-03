import time

start = time.time()
from collections import Counter

smallfilename = "input.txt"

with open(smallfilename, 'r') as inp:
    base = 'roygbv'
    nxt = dict()
    for i in range(6):
        nxt[base[i]] = dict()
        for j in range(6):
            t = j + 6
            nxt[base[i]][base[j]] = (t - i) if j == i else (t - i) % 6
    for i in nxt:
        print(i, nxt[i])
    testcase = 'r' + inp.readline().strip()
    cost = sum(nxt[testcase[i]][testcase[i+1]] for i in range(len(testcase)-1))
    print(cost)
    c = Counter(testcase)
    ans = ''
    for l in 'rvbgyo':
        ans += l * c[l]
    print(ans)
    cost2 = sum(nxt[ans[i]][ans[i+1]] for i in range(len(ans)-1))
    print(cost2)

print('Total duration is', time.time() - start)