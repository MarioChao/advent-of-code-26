# new solution using SymPy
# `pip install sympy`

import sympy
import re

# input_str = input("Paste input: ")
input_str = open("day7/input", "r").read()

## Part 1

# Parse instructions as a system of equations
system_x = []
system_y = []
for line in input_str.splitlines():
    # Extract location & instruction
    m = re.match(r'([A-Za-z]+) is (.+)', line)
    location, instruction_str = m.groups()

    # Parse instruction
    if m := re.match(r'at (-?\d+),(-?\d+)', instruction_str):
        x, y = [int(i) for i in m.groups()]
        system_x.append(sympy.parse_expr(f'{x} - {location}_'))
        system_y.append(sympy.parse_expr(f'{y} - {location}_'))
    elif m := re.match(r'([+-]\d+),([+-]\d+) from ([A-Za-z]+)', instruction_str):
        # Relative from A -> B
        dx_str, dy_str, location_ref = m.groups()
        system_x.append(sympy.parse_expr(f'{location_ref}_ {dx_str} - {location}_'))
        system_y.append(sympy.parse_expr(f'{location_ref}_ {dy_str} - {location}_'))
    elif m := re.match(r'between ([A-Za-z]+) and ([A-Za-z]+)', instruction_str):
        location_1, location_2 = m.groups()

        # Make the first location smaller
        if location_2 < location_1:
            location_1, location_2 = location_2, location_1

        # Store instruction
        system_x.append(sympy.parse_expr(f'{location_1}_ + {location_2}_ - 2 * {location}_'))
        system_y.append(sympy.parse_expr(f'{location_1}_ + {location_2}_ - 2 * {location}_'))
    else:
        print(f'Failed to parse instruction of line: {line}')

# Solve linear equations (<1 second)
all_symbols = list({sym for eq in system_x for sym in eq.free_symbols})
solution_x, = sympy.linsolve(system_x, all_symbols)
solution_y, = sympy.linsolve(system_y, all_symbols)

# Get coordinate of SHOVEL
shovel_symbol = sympy.Symbol('SHOVEL_')
shovel_index = all_symbols.index(sympy.Symbol('SHOVEL_'))
shovel_x = solution_x[shovel_index]
shovel_y = solution_y[shovel_index]
shovel_coordinate = (shovel_x, shovel_y)
ans_1 = ','.join(str(x) for x in shovel_coordinate)
print(f'ans_1 = {ans_1}')

## Part 2

# Get coordinate of X
X_symbol = sympy.Symbol('X_')
X_index = all_symbols.index(X_symbol)
X_x = solution_x[X_index]
X_y = solution_y[X_index]
X_coordinate = (X_x, X_y)
ans_2 = ','.join(str(x) for x in X_coordinate)
print(f'ans_2 = {ans_2}')
