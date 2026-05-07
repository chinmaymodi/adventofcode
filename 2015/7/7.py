import time
timestart = time.time()

file = "7/smallinput.txt"
file = "7/biginput.txt"

ans1 = 0
ans2 = 0

with open(file, 'r') as inputfile:
    for line in inputfile:
        a = line.strip().split()

print('Final answer is:')
print(ans1)
print(ans2)
print('Total duration is', time.time() - timestart)