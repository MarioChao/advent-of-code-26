import re

# input_str = input("Paste input: ")
input_str = open("day8/input", "r").read()

## Part 1

# Function for building a pass string using the described algorithm
def get_pass_string(seed: str, desired_length: int):
    # Build pass string
    result = seed
    iteration = 0
    while len(result) < desired_length:
        substr_stop = iteration + iteration + 1
        result += result[iteration:substr_stop][::-1]
        iteration += 1

    # Return result
    return result

# Parse input
lines = input_str.splitlines()
seed = re.match(r'Seed: (.+)', lines[0]).groups()[0]
pass_start = int(re.match(r'.+start: (\d+)', lines[1]).groups()[0])
pass_length = int(re.match(r'.+length: (\d+)', lines[2]).groups()[0])

# Build pass string
desired_length = pass_start + pass_length - 1
pass_string = get_pass_string(seed, desired_length)

# Get password
ans_1 = pass_string[pass_start-1:pass_start+pass_length-1]
print(f'ans_1 = {ans_1}')

## Part 2

# Function for getting the ith character (1-indexed) of the generated pass string recursively
def get_pass_character_recursive(seed: str, index: int):
    # Base case: index is within seed
    if index <= len(seed):
        return seed[index - 1]

    # Get index ignoring seed
    base_index = index - len(seed)

    # Determine from which iteration (1-indexed) the character was copied from
    # Note: arithmetic series (a1=n, d=1): n+(n-1)*n/2 >= base_index
    # ==> binary search for n
    bs_l = 1
    bs_r = base_index
    iteration = None
    while bs_l <= bs_r:
        bs_m = bs_l + (bs_r - bs_l) // 2
        arith_sum = bs_m + (bs_m - 1) * bs_m // 2
        if arith_sum < base_index:
            bs_l = bs_m + 1
        else:
            iteration = bs_m
            bs_r = bs_m - 1

    # Calculate offset of the index after the previous arithmetic series
    # Note: base_index = arithmetic series of previous term + index_offset
    # ==> index_offset = base_index - arith_sum_prev
    it_prev = iteration - 1
    arith_sum_prev = it_prev + (it_prev - 1) * it_prev // 2
    index_offset = base_index - arith_sum_prev

    # Calculate position the index was copied from
    # Note: copied in reversed order
    # ==> copied_from_index = offset from end
    # ==> copied_from_index = iteration + iteration - index_offset
    copied_from_index = iteration + iteration - index_offset

    # Return recursive result
    return get_pass_character_recursive(seed, copied_from_index)

# Modify pass start
pass_start += 100000000000000

# Determine password
ans_2 = ''.join(get_pass_character_recursive(seed, i) for i in range(pass_start, pass_start + pass_length))
print(f'ans_2 = {ans_2}')
