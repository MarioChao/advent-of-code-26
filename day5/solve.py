import itertools
import re

# input_str = input("Paste input: ")
input_str = open("day5/input", "r").read()

## Part 1

# Function for running a single instruction on a number
def run_instruction(instruction: str, number: int) -> int:
    if instruction == '[bksp]':
        return number // 10
    elif instruction == '[oct]':
        return int(oct(number)[2:])
    elif m := re.match(r'\[(\d+)->(\d+)\]', instruction):
        a, b = m.groups()
        return int(re.sub(a, b, str(number)))
    elif m := re.match(r'\[/(\d+)\]', instruction):
        a = int(m.groups()[0])
        return number // a
    elif m := re.match(r'\[\*(\d+)\]', instruction):
        a = int(m.groups()[0])
        return number * a
    elif m := re.match(r'\[(\d+)\]', instruction):
        a = m.groups()[0]
        return int(str(number) + a)
    return 0

# Function for running cartesian product of instructions
def get_all_results_of_cartesian_product(instruction_set: list[str], repeat: int):
    result = set()
    for comb in itertools.product(instruction_set, repeat=repeat):
        num = 0
        for x in comb:
            num = run_instruction(x, num)
        result.add(num)
    return result


# Parse instruction list
instruction_set = input_str.split()

# Run cartesian products of up to 3 instructions
total_result = set()
for i in range(0, 4):
    iteration_result = get_all_results_of_cartesian_product(instruction_set, i)
    total_result = total_result.union(iteration_result)

# Compute sum of all results
ans_1 = sum(total_result)
print(f'{ans_1 = }')

## Part 2

# Run all instrutions over possible results for up to 9999 times
total_result = set([0])
for _ in range(9999):
    # Get new numbers
    iteration_result = set()
    for x, instruction in itertools.product(total_result, instruction_set):
        num = run_instruction(instruction, x)
        if len(str(num)) <= 4 and (num not in total_result) and (num not in iteration_result):
            iteration_result.add(num)

    # Early exit if no new numbers
    if len(iteration_result) == 0:
        print(f'* Stopped at {_} iterations')
        break

    # Union the new numbers
    total_result = total_result.union(iteration_result)

# Compute sum of all results
ans_2 = sum(total_result)
print(f'{ans_2 = }')
