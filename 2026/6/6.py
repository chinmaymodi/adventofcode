import time

start = time.time()

from collections import defaultdict, deque

filename = 'input.txt'


def bfs(adj, source):
    dist = {source: 0}
    q = deque([source])
    while q:
        node = q.popleft()
        for nb in adj[node]:
            if nb not in dist:
                dist[nb] = dist[node] + 1
                q.append(nb)
    return dist


with open(filename, 'r') as inp:
    data = inp.readlines()
    adj = defaultdict(set)
    for line in data:
        l = line.strip()
        starter, csv = l.split('-')
        starter = int(starter)
        for i in csv.split(','):
            p = int(i)
            adj[starter].add(p)
            adj[p].add(starter)

    # part 1: the middle light is the one furthest from all four corners at once
    corners = [i for i in adj if len(adj[i]) == 2]
    mindist = dict()
    q = deque([[i, 0] for i in corners])
    while q:
        node, dist = q.popleft()
        if node in mindist:
            continue
        mindist[node] = dist
        for nb in adj[node]:
            if nb not in mindist:
                q.append([nb, dist + 1])
    far = max(mindist.values())
    print('part 1:', next(i for i in mindist if mindist[i] == far))

    # part 2: put every light on coordinates using one corner as the origin
    a = corners[0]
    da = bfs(adj, a)
    side = max(da.values()) // 2                 # grid is (side+1) x (side+1)
    c = next(i for i in corners if i != a and da[i] == side)
    dc = bfs(adj, c)
    # a -> (0,0), c -> (0,side), so da = x+y and dc = x+(side-y)
    pos = {i: ((da[i] + dc[i] - side) // 2, (da[i] - dc[i] + side) // 2) for i in adj}

    # the orientation is a rotation/reflection plus a shift; fit it to lights 1, 2, 3
    fixed = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    part2 = None
    for swap in (0, 1):
        for fx in (1, -1):
            for fy in (1, -1):
                def turn(p, swap=swap, fx=fx, fy=fy):
                    x, y = (p[1], p[0]) if swap else p
                    return fx * x, fy * y
                x, y = turn(pos[1])
                dx, dy = fixed[1][0] - x, fixed[1][1] - y
                if all(turn(pos[i]) == (fixed[i][0] - dx, fixed[i][1] - dy) for i in fixed):
                    x, y = turn(pos[2026])
                    part2 = (x + dx, y + dy)
    print('part 2:', part2)

print('Total duration is', time.time() - start)
