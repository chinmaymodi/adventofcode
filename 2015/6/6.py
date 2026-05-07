import time
timestart = time.time()

file = "6/smallinput.txt"
file = "6/biginput.txt"

ans1 = 0
ans2 = 0
grid1 = [0] * 1000
grid2 = [[0]*1000 for _ in range(1000)]

def make_mask(starty, endy) -> int:
    length = endy - starty + 1
    return ((1 << length) - 1) << starty

with open(file, 'r') as inputfile:
    for line in inputfile:
        a = line.strip().split()
        startx, starty = map(int, a[-3].split(','))
        endx, endy = map(int, a[-1].split(','))
        mask = make_mask(starty, endy)
        if a[0] == 'toggle':
            for i in range(startx, endx+1):
                grid1[i] ^= mask
                grid2[i][starty:endy+1] = [v+2 for v in grid2[i][starty:endy+1]]
        elif a[1] == 'on':
            for i in range(startx, endx+1):
                grid1[i] |= mask
                grid2[i][starty:endy+1] = [v+1 for v in grid2[i][starty:endy+1]]
        elif a[1] == 'off':
            for i in range(startx, endx+1):
                grid1[i] &= ~mask
                grid2[i][starty:endy+1] = [(v-1 if v>0 else 0) for v in grid2[i][starty:endy+1]]
    
ans1 = sum(r.bit_count() for r in grid1)
ans2 = sum(map(sum, grid2))

print('Final answer is:')
print(ans1)
print(ans2)
print('Total duration is', time.time() - timestart)