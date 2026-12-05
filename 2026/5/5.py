import time

start = time.time()

from collections import deque

filename = 'input.txt'

target_depth = 0
values = dict()
buttons = []

def reach(cap=None):
    global values
    values = {'0': 0}
    queue = deque(['0'])
    depth = 0
    while queue and (cap is None or depth < cap):
        for _ in range(len(queue)):
            strsofar = queue.popleft()
            for token in buttons:
                if token == 'bksp':
                    nxt = None if strsofar == '0' else (strsofar[:-1] or '0')
                elif token == 'oct':
                    nxt = oct(int(strsofar))[2:]
                elif '-' in token:
                    orig, tar = token.split('->')
                    nxt = strsofar.replace(orig, tar)
                elif '/' in token:
                    nxt = str(int(strsofar)//int(token[1:]))
                elif '*' in token:
                    nxt = str(int(strsofar) * int(token[1:]))
                else:
                    nxt = strsofar + token if strsofar != '0' else token
                if nxt is None or len(nxt) > 4 or nxt in values:
                    continue
                values[nxt] = depth + 1
                queue.append(nxt)
        depth += 1

with open(filename, 'r') as inp:
    buttons = [i[1:-1] for i in inp.readline().strip().split()]
    target_depth = 3
    reach(target_depth)
    print('Part 1:', sum(int(i) for i in values))
    reach()
    print('Part 2:', sum(int(i) for i in values))

print('Total duration is', time.time() - start)
