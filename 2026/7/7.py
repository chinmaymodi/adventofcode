import time

start = time.time()

from collections import deque
from fractions import Fraction


def read_equations(filename):
    # same three shapes as below, but commas split too so int() sees plain numbers
    eqs = []
    with open(filename) as inp:
        for line in inp:
            l = line.strip()
            if not l:
                continue
            t = l.replace(',', ' ').split()
            if t[2] == 'at':
                eqs.append(('at', t[0], int(t[3]), int(t[4])))
            elif t[2] == 'between':
                eqs.append(('between', t[0], t[3], t[5]))
            else:
                eqs.append(('from', t[0], int(t[2]), int(t[3]), t[5]))
    return eqs


def solve_for(target, filename, known):
    # whatever the propagation could not pin is still a linear system:
    #   'A is at x,y'           ->  A = (x, y)
    #   'A is dx,dy from B'     ->  A - B = (dx, dy)
    #   'A is between B and C'  ->  2A - B - C = 0
    # gaussian elimination over the leftover names answers target exactly.
    eqs = read_equations(filename)

    unknown = []
    seen = set()
    for e in eqs:
        for v in e[1:]:
            if type(v) is str and v not in known and v not in seen:
                seen.add(v)
                unknown.append(v)
    col = {n: i for i, n in enumerate(unknown)}

    # one matrix, two right hand sides: the coefficients do not depend on axis
    rows = []
    for e in eqs:
        row = {}
        rx = Fraction(0)
        ry = Fraction(0)
        if e[0] == 'at':
            _, n, x, y = e
            if n in known:
                continue
            row[col[n]] = Fraction(1)
            rx = Fraction(x)
            ry = Fraction(y)
        elif e[0] == 'from':
            _, n, dx, dy, s = e
            if n in known and s in known:
                continue
            for v in (n, s):
                sign = 1 if v == n else -1
                if v in known:
                    rx += sign * known[v][0]
                    ry += sign * known[v][1]
                else:
                    row[col[v]] = sign
            rx = dx - rx
            ry = dy - ry
        else:
            _, n, a, b = e
            if n in known:
                rx -= 2 * known[n][0]
                ry -= 2 * known[n][1]
            else:
                row[col[n]] = 2
            for v in (a, b):
                if v in known:
                    rx += known[v][0]
                    ry += known[v][1]
                else:
                    row[col[v]] = row.get(col[v], 0) - 1
        if not row and (rx or ry):
            raise SystemExit('contradiction at ' + str(e))
        if row:
            rows.append([row, rx, ry])

    # jordan elimination, taking the shortest row that still has the column free
    used = [False] * len(rows)
    pivot = dict()
    for c in range(len(unknown)):
        best = -1
        for i, r in enumerate(rows):
            if not used[i] and c in r[0]:
                if best < 0 or len(r[0]) < len(rows[best][0]):
                    best = i
        if best < 0:
            continue
        used[best] = True
        row, rx, ry = rows[best]
        p = Fraction(row[c])
        row = {k: v / p for k, v in row.items()}
        rx, ry = rx / p, ry / p
        for r in rows:
            if c not in r[0]:
                continue
            f = r[0][c]
            for k, v in row.items():
                nv = r[0].get(k, Fraction(0)) - f * v
                if nv:
                    r[0][k] = nv
                else:
                    r[0].pop(k, None)
            r[1] -= f * rx
            r[2] -= f * ry
        rows[best] = [row, rx, ry]
        pivot[c] = best

    if col[target] not in pivot:
        return None
    row, rx, ry = rows[pivot[col[target]]]
    if len(row) > 1:
        return None          # still slides with a free variable
    if rx.denominator != 1 or ry.denominator != 1:
        return None
    return int(rx), int(ry)


filename = 'input.txt'

with open(filename, 'r') as inp:
    data = inp.readlines()
    known = dict()
    rely1 = dict()
    rely2 = dict()
    for line in data:
        l = line.strip()
        if 'SHOVEL' in l:
            print(l)
        if 'at' in l:
            tokens = l.split()
            coords = tuple(map(int, tokens[-1].split(',')))
            known[tokens[0]] = coords
        elif 'from' in l:
            tokens = l.split()
            measurement = tuple(map(int, tokens[2].split(',')))
            if tokens[-1] not in rely1:
                rely1[tokens[-1]] = set()
            rely1[tokens[-1]].add((measurement, tokens[0]))
        else:
            tokens = l.split()
            a = tokens[3]
            b = tokens[5]
            tp = (min(a, b), max(a, b))
            if tp not in rely2:
                rely2[tp] = set()
            rely2[tp].add(tokens[0])
    if 'SHOVEL' in known:
        print('SHOVEL is known')
        exit()
    q = deque()
    q.extend(list(rely1.keys()))
    q.extend(list(rely2.keys()))
    print(q)
    progress = True
    while q and progress:
        progress = False
        for _ in range(len(q)):
            n = q.popleft()
            if isinstance(n, tuple):
                a, b = n
                if a in known and b in known:
                    print('dequed!', n, 'remaining q', len(q))
                    x1, y1 = known[a]
                    x2, y2 = known[b]
                    dest = ((x1 + x2)//2, (y1 + y2)//2)
                    for i in rely2[n]:
                        if i not in known:
                            known[i] = dest
                    progress = True
                else:
                    q.append(n)
            else:
                if n in known:
                    print('dequed!', n, 'remaining q', len(q))
                    z = rely1[n]
                    x, y = known[n]
                    for (mx, my), i in z:
                        if i not in known:
                            known[i] = (x + mx, y + my)
                    progress = True
                else:
                    q.append(n)
    print('part 1:', '%d,%d' % known['SHOVEL'])
    print('part 2:', '%d,%d' % solve_for('X', filename, known))

print('Total duration is', time.time() - start)
