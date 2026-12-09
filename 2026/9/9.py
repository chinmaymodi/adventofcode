import time
from collections import deque

start = time.time()

filename = 'input.txt'

UP, DOWN, LEFT, RIGHT = range(4)
STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))
OPPOSITE = (DOWN, UP, RIGHT, LEFT)
BITS = (1, 2, 4, 8)
POW3 = (1, 3, 9, 27)
ALL_SIX = 0b111111

SHAPES = {
    '|': (1, 1, 0, 0),
    '-': (0, 0, 1, 1),
    'F': (0, 1, 0, 1),
    '7': (0, 1, 1, 0),
    'L': (1, 0, 0, 1),
    'J': (1, 0, 1, 0),
}
BASE_TIME = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}

NAMES = list(SHAPES)
MASKS = [sum(BITS[d] for d in range(4) if SHAPES[name][d]) for name in NAMES]
MASK_OF_BIT = {1 << i: MASKS[i] for i in range(len(NAMES))}
NAME_OF_BIT = {1 << i: NAMES[i] for i in range(len(NAMES))}
MASK_OF_MASK = {MASKS[i]: NAMES[i] for i in range(len(NAMES))}
BIT_OF_NAME = {NAMES[i]: 1 << i for i in range(len(NAMES))}

LINK = tuple(sum(1 << i for i in range(6) if SHAPES[NAMES[i]][d]) for d in range(4))
NO_LINK = tuple(ALL_SIX & ~LINK[d] for d in range(4))


def build_shape_table():
    table = {}
    for sig in range(81):
        digits = [(sig // POW3[d]) % 3 for d in range(4)]
        options = 0
        for i, mask in enumerate(MASKS):
            for d in range(4):
                if mask & BITS[d] and digits[d] == 0:
                    break
                if not mask & BITS[d] and digits[d] == 1:
                    break
            else:
                options |= 1 << i
        table[sig] = options
    return table


ALLOWED = build_shape_table()


def signature(grid, r, c, x, y):
    sig = 0
    for d in range(4):
        nx, ny = x + STEPS[d][0], y + STEPS[d][1]
        if 0 <= nx < r and 0 <= ny < c:
            tile = grid[nx][ny]
            if tile == '.':
                sig += 2 * POW3[d]
            elif tile != '#' and SHAPES[tile][OPPOSITE[d]]:
                sig += POW3[d]
    return sig


def deduce(grid, r, c):
    todo = deque((x, y) for x in range(r) for y in range(c) if grid[x][y] == '.')
    queued = set(todo)
    while todo:
        x, y = todo.popleft()
        queued.discard((x, y))
        if grid[x][y] != '.':
            continue
        options = ALLOWED[signature(grid, r, c, x, y)]
        if options & (options - 1):
            continue
        if not options:
            raise RuntimeError('no shape')
        grid[x][y] = NAME_OF_BIT[options]
        for dx, dy in STEPS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < r and 0 <= ny < c and grid[nx][ny] == '.' and (nx, ny) not in queued:
                todo.append((nx, ny))
                queued.add((nx, ny))


def domains(grid, r, c):
    dom = {}
    for x in range(r):
        for y in range(c):
            tile = grid[x][y]
            if tile == '#':
                continue
            if tile == '.':
                dom[(x, y)] = ALLOWED[signature(grid, r, c, x, y)]
            else:
                dom[(x, y)] = BIT_OF_NAME[tile]
    return dom


def damaged_regions(grid, r, c):
    seen = set()
    regions = []
    for x in range(r):
        for y in range(c):
            if grid[x][y] != '.' or (x, y) in seen:
                continue
            seen.add((x, y))
            stack = [(x, y)]
            region = []
            while stack:
                qx, qy = stack.pop()
                region.append((qx, qy))
                for dx, dy in STEPS:
                    nq = (qx + dx, qy + dy)
                    if 0 <= nq[0] < r and 0 <= nq[1] < c and grid[nq[0]][nq[1]] == '.' and nq not in seen:
                        seen.add(nq)
                        stack.append(nq)
            regions.append(region)
    return regions


def propagate(dom, nbr):
    n = len(dom)
    changed = True
    link = LINK
    no_link = NO_LINK
    opposite = OPPOSITE
    while changed:
        changed = False
        for i in range(n):
            di = dom[i]
            for d in range(4):
                j = nbr[i][d]
                if j is None:
                    continue
                if di & link[d]:
                    if di & no_link[d]:
                        continue
                    value = dom[j] & link[opposite[d]]
                else:
                    value = dom[j] & no_link[opposite[d]]
                if value != dom[j]:
                    if not value:
                        return False
                    dom[j] = value
                    changed = True
    return True


def closes_loop(assign, nbr):
    parent = list(range(len(assign)))
    for i in range(len(assign)):
        ai = assign[i]
        nbri = nbr[i]
        for d in range(4):
            j = nbri[d]
            if j is None or j < i or not (ai & BITS[d]):
                continue
            if not (assign[j] & BITS[OPPOSITE[d]]):
                continue
            a = i
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            b = j
            while parent[b] != b:
                parent[b] = parent[parent[b]]
                b = parent[b]
            if a == b:
                return True
            parent[a] = b
    return False


def completions(region, nbr, dom):
    found = []
    n = len(region)

    def rec(current):
        if not propagate(current, nbr):
            return
        best = -1
        fewest = 99
        for i in range(n):
            count = current[i].bit_count()
            if 1 < count < fewest:
                best, fewest = i, count
        if best < 0:
            assign = [MASK_OF_BIT[option] for option in current]
            if not closes_loop(assign, nbr):
                found.append(assign)
            return
        options = current[best]
        for i in range(6):
            bit = 1 << i
            if options & bit:
                nxt = current[:]
                nxt[best] = bit
                rec(nxt)

    rec([dom[pos] for pos in region])
    return found


def links_inside(region, nbr, assign):
    out = []
    for i in range(len(region)):
        ai = assign[i]
        nbri = nbr[i]
        for d in range(4):
            j = nbri[d]
            if j is None or j < i or not (ai & BITS[d]):
                continue
            if assign[j] & BITS[OPPOSITE[d]]:
                out.append((region[i], region[j]))
    return out


def repair(grid, r, c):
    dom = domains(grid, r, c)
    cells = list(dom)
    index = {pos: i for i, pos in enumerate(cells)}
    total = len(cells)

    parent = list(range(total))
    size = [1] * total
    log = []

    for (x, y) in cells:
        tile = grid[x][y]
        if tile == '.':
            continue
        for d in range(4):
            if not SHAPES[tile][d]:
                continue
            q = (x + STEPS[d][0], y + STEPS[d][1])
            if grid[q[0]][q[1]] != '.' and q < (x, y):
                continue
            a = index[(x, y)]
            b = index[q]
            while parent[a] != a:
                a = parent[a]
            while parent[b] != b:
                b = parent[b]
            if a != b:
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
                log.append((b, a))

    plans = []
    for region in damaged_regions(grid, r, c):
        idx = {pos: i for i, pos in enumerate(region)}
        nbr = [[idx.get((x + STEPS[d][0], y + STEPS[d][1])) for d in range(4)] for (x, y) in region]
        options = completions(region, nbr, dom)
        if not options:
            raise RuntimeError('no repair')
        plans.append((region, options, [links_inside(region, nbr, a) for a in options]))

    tail_links = [False] * (len(plans) + 1)
    for k in range(len(plans) - 1, -1, -1):
        tail_links[k] = tail_links[k + 1] or any(plans[k][2])

    choice = [None] * len(plans)

    def search(k):
        if k == len(plans):
            a = 0
            while parent[a] != a:
                a = parent[a]
            return size[a] == total
        for option, links in enumerate(plans[k][2]):
            mark = len(log)
            ok = True
            for a_pos, b_pos in links:
                a = index[a_pos]
                while parent[a] != a:
                    a = parent[a]
                b = index[b_pos]
                while parent[b] != b:
                    b = parent[b]
                if a == b:
                    ok = size[a] == total and not tail_links[k + 1]
                    break
                else:
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a
                    size[a] += size[b]
                    log.append((b, a))
            if ok:
                choice[k] = option
                if search(k + 1):
                    return True
            while len(log) > mark:
                b, a = log.pop()
                parent[b] = b
                size[a] -= size[b]
        return False

    if not search(0):
        raise RuntimeError('no single loop')
    for k, (region, options, links) in enumerate(plans):
        assign = options[choice[k]]
        for i, (x, y) in enumerate(region):
            grid[x][y] = MASK_OF_MASK[assign[i]]


def total_print_time(grid, r, c):
    total = 0
    for x in range(r):
        row = grid[x]
        for y in range(c):
            tile = row[y]
            if tile in BASE_TIME:
                total += BASE_TIME[tile] * (1 + x + 1000 * y)
    return total


with open(filename, 'r', encoding='utf-8') as inp:
    grid = [list(line.strip()) for line in inp if line.strip()]
r = len(grid)
c = len(grid[0])

deduce(grid, r, c)
print('Part 1:', total_print_time(grid, r, c), 'microseconds')

repair(grid, r, c)
print('Part 2:', total_print_time(grid, r, c), 'microseconds')

print('Total duration is', time.time() - start)
