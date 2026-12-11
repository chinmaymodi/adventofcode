import time

start = time.time()

filename = 'input.txt'

def solvepart1(instructions, acc):
    instructions = [i.strip().split() for i in instructions]
    for line in instructions:
        if line[-4] == 'if':
            comparator = line[-2]
            value = int(line[-1])
            if (comparator == '>' and acc <= value) or (comparator == '<' and acc >= value):
                continue
        operator = line[3]
        if operator == '+':
            acc += int(line[4])
        else:
            acc = int(line[2]) - acc
    return acc

def merge(intervals):
    if not intervals:
        return []
    intervals.sort()
    merged = [list(intervals[0])]
    for lo, hi in intervals[1:]:
        if lo <= merged[-1][1] + 1:
            if hi > merged[-1][1]:
                merged[-1][1] = hi
        else:
            merged.append([lo, hi])
    return [(lo, hi) for lo, hi in merged]


def clip(intervals, low=None, high=None):
    out = []
    for lo, hi in intervals:
        if low is not None and lo < low:
            lo = low
        if high is not None and hi > high:
            hi = high
        if lo <= hi:
            out.append((lo, hi))
    return out


def solvepart2(instructions):
    newInstructions = [i.strip().split() for i in instructions]
    values = [(2026, 2026)]
    for index in range(len(newInstructions) - 1, -1, -1):
        line = newInstructions[index]
        operator = line[3]
        if operator == '+':
            const = int(line[4])
            # acc = acc + const, so acc = newAcc - const
            inverted = [(lo - const, hi - const) for lo, hi in values]
        else:
            const = int(line[2])
            inverted = [(const - hi, const - lo) for lo, hi in values]
        if line[-4] == 'if':
            comparator = line[-2]
            compValue = int(line[-1])
            if comparator == '>':
                values = merge(clip(values, high=compValue) + clip(inverted, low=compValue + 1))
            else:
                values = merge(clip(values, low=compValue) + clip(inverted, high=compValue - 1))
        else:
            values = merge(inverted)
    return sum(hi - lo + 1 for lo, hi in values)



with open(filename, 'r', encoding='utf-8') as inp:
    data = inp.readlines()
    initial = 2026
    part1 = solvepart1(data, initial)
    print("Part 1:", part1)
    part2 = solvepart2(data)
    print("Part 2:", part2)
print('Total duration is', time.time() - start)
