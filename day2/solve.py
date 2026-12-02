# input_str = input("Paste input: ")
input_str = open("day2/input", "r").read()

## Part 1

# Find modulus position of each color
char_pattern = 'roygbv'
pattern_size = len(char_pattern)
char_pos_map = {}
for i, x in enumerate(char_pattern):
    char_pos_map[x] = i

# Calculate traversal distance
ans_1 = 0
for x in input_str:
    mod_dist = char_pos_map[x] - ans_1 % pattern_size
    next_dist = (mod_dist - 1) % pattern_size + 1  # note: (a % b) > 0 when b > 0
    ans_1 += next_dist
print(f'{ans_1 = }')

## Part 2

# Rearrange instructions (biggest to smallest distance)
rearranged_str = "".join(sorted(input_str, key=lambda x: (char_pos_map[x] - 1) % pattern_size, reverse=True))

# Calculate traversal distance
ans_2 = 0
for x in rearranged_str:
    mod_dist = char_pos_map[x] - ans_2 % pattern_size
    next_dist = (mod_dist - 1) % pattern_size + 1
    ans_2 += next_dist
print(f'{ans_2 = }')
