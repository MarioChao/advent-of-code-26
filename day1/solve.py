# input_str = input("Paste input: ")
input_str = open("day1/input", "r").read()

## Part 1
arr = [int(x) for x in input_str.split()]

# Get frequency of each number
num_freq = {}
for x in arr:
    num_freq[x] = num_freq.get(x, 0) + 1

# Get unique numbers sorted by frequency
arr_unique = list(set(arr))
sorted_by_freq = sorted(arr_unique, key=lambda x: num_freq[x], reverse=True)

# Get product of 3 highest-frequency numbers
ans_1 = 1
for x in sorted_by_freq[:3]:
    ans_1 *= x
print(f'{ans_1 = }')

## Part 2

# Get product of 3 lowest-frequency numbers
ans_2 = 1
for x in sorted_by_freq[-3:]:
    ans_2 *= x
print(f'{ans_2 = }')
