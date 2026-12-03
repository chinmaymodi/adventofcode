import time

start = time.time()

filename = "input.txt"

with open(filename, 'r') as inp:
    grid = [list(i.strip()) for i in inp.readlines()]
    r = len(grid)
    c = len(grid[0])
    n = min(r, c)
    part1 = 0
    for i in range(r):
        for j in range(c):
            topleft = grid[i][j]
            if topleft != '#':
                continue
            for k in range(1, n+1):
                if i+k >= r or j+k >= c:
                    break
                if grid[i+k][j] == grid[i][j+k] == grid[i+k][j+k] == '#':
                    part1 += 1
    trees = set()
    for i in range(r):
        for j in range(c):
            if grid[i][j] == '#':
                trees.add((i, j))
    part2 = 0
    for t1 in trees:
        for t2 in trees:
            if t1 != t2 and t1[1] < t2[1] and t1[0] > t2[0]:
                # assuming t1 as the top tree and t2 as the left tree
                x = t2[0] - t1[0]
                y = t2[1] - t1[1]
                # now i need to do a translation of the movement from t1 to t2, and apply the same to see if
                # similarly i can find t3 and t4 on the grid
                t3 = (t2[0] + y, t2[1] - x)
                t4 = (t1[0] + y, t1[1] - x)
                if t3 in trees and t4 in trees:
                    part2 += 1

    print(part1)
    print(part1 + part2)
print('Total duration is', time.time() - start)