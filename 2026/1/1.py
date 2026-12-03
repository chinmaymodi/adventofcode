import math
import time

start = time.time()

from collections import Counter

smallfilename = "1/input.txt"

with open(smallfilename, 'r') as inp:
    data = Counter(map(int, inp.readlines())).most_common()
    print(math.prod([m[0] for m in data[:3]]))
    print(math.prod([m[0] for m in data[:-4:-1]]))

print('Total duration is', time.time() - start)