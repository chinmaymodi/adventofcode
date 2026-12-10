import time

start = time.time()

from collections import deque

filename = 'input.txt'

def solvepart1(grid):
    ans = 0
    d = [[0, 1], [0, -1], [1, 0], [-1, 0]]
    r = len(grid)
    c = len(grid[0])
    robots = deque()
    for i in range(r):
        for j in range(c):
            if grid[i][j] == '@':
                robots.append((i, j, 0))
    dists = dict()
    dests = dict()
    while robots:
        x, y, dsofar = robots.popleft()
        if (x,y) in dists:
            continue
        dists[(x, y)] = dsofar
        if grid[x][y] == 'S':
            ans += dsofar
            dests[(x, y)] = dsofar
            continue
        for nb in d:
            i = x + nb[0]
            j = y + nb[1]
            if 0 <= i < r and 0 <= j < c and grid[i][j] != '#' and (i, j) not in dists:
                robots.append((i, j, dsofar+1))
    return ans

def solvepart2(grid):
    w = len(grid[0]) + 2
    cells = ['#'] * w
    for row in grid:
        cells += ['#'] + row + ['#']
    cells += ['#'] * (2 * w)
    n = len(cells) - w
    step = [[k + o if cells[k + o] != '#' else k for o in (-w, w, -1, 1)] for k in range(n)]
    far = [None] * n
    q = deque()
    for k in range(n):
        if cells[k] == 'S':
            far[k] = 0
            q.append(k)
    while q:
        k = q.popleft()
        for v in step[k]:
            if far[v] is None:
                far[v] = far[k] + 1
                q.append(v)
    start = tuple(k for k in range(n) if cells[k] == '@')
    get = far.__getitem__
    seen = {start: 0}
    f = max(map(get, start))
    buckets = [deque() for _ in range(f + 1)]
    buckets[f].append((0, f, start))
    while f < len(buckets):
        if not buckets[f]:
            f += 1
            continue
        g, h, state = buckets[f].pop()
        if seen[state] != g:
            continue
        if h == 0:
            return g
        ng = g + 1
        for nxt in zip(*[step[k] for k in state]):
            if nxt == state:
                continue
            if ng < seen.get(nxt, 1 << 30):
                seen[nxt] = ng
                nh = max(map(get, nxt))
                nf = ng + nh
                while len(buckets) <= nf:
                    buckets.append(deque())
                buckets[nf].append((ng, nh, nxt))

with open(filename, 'r', encoding='utf-8') as inp:
    part1 = 1
    part2 = 1
    g = []
    for line in inp.readlines():
        if not line.strip():
            part1 *= solvepart1(g)
            part2 *= solvepart2(g)
            g = []
            continue
        g.append(list(line.strip()))
    part1 *= solvepart1(g)
    print("Part 1:", part1)
    part2 *= solvepart2(g)
    print("Part 2:", part2)

print('Total duration is', time.time() - start)
