# old solution (part 1 only)

import re

# input_str = input("Paste input: ")
input_str = open("day7/input", "r").read()

## Part 1

# Verbose flag
verbose = 0

# Class representing an instruction
class Instruction:
    def set_coordinate(self, x: int, y: int):
        self.type = 'coordinate'
        self.x = x
        self.y = y

    def set_relative(self, dx: int, dy: int, location_ref: str):
        self.type = 'relative'
        self.dx = dx
        self.dy = dy
        self.location_ref = location_ref

    def set_between(self, location_1: str, location_2: str):
        self.type = 'between'
        self.location_1 = location_1
        self.location_2 = location_2

    def set_equal(self, location_other: str):
        self.type = 'equal'
        self.location_other = location_other

    def set_extrapolate(self, location_double: str, location_subtract: str):
        self.type = 'extrapolate'
        self.location_double = location_double
        self.location_subtract = location_subtract

# Function for finding coordinate of a location recursively with memoization
def get_coordinate_recursive(
    known_coordinates: dict[str, tuple[int, int]],
    walked_locations: set[str],
    location_instruction: dict[str, list[Instruction]],
    location: str,
):
    # Base case: known location
    if known_coordinates.get(location):
        return known_coordinates[location]

    # Set walked
    walked_locations.add(location)
    if verbose >= 2:
        print(location)

    # Validate instruction exists
    instruction_list = location_instruction.get(location)
    if instruction_list is None:
        if verbose >= 1:
            print(f'Instruction missing for "{location}"!')
        return (None, None)

    # Go through instructions
    for instruction in instruction_list:
        # Case 1: instruction is a coordinate
        if instruction.type == 'coordinate':
            known_coordinates[location] = (instruction.x, instruction.y)
            if verbose >= 1:
                print(f'Found "{location}" at {known_coordinates[location]}.')
            return known_coordinates[location]

        # Case 2: location is relative to another location
        if instruction.type == 'relative':
            # Ensure no looping
            if known_coordinates.get(instruction.location_ref) is None and instruction.location_ref in walked_locations:
                continue

            # Get relative coordinate
            base_coordinate = get_coordinate_recursive(known_coordinates, walked_locations, location_instruction, instruction.location_ref)
            if base_coordinate[0] is None:
                continue
            known_coordinates[location] = (base_coordinate[0] + instruction.dx, base_coordinate[1] + instruction.dy)
            if verbose >= 1:
                print(f'Found "{location}" at {known_coordinates[location]}.')
            return known_coordinates[location]

        # Case 3: location is halfway between two other locations
        if instruction.type == 'between':
            # Ensure no looping
            if known_coordinates.get(instruction.location_1) is None and instruction.location_1 in walked_locations:
                continue
            if known_coordinates.get(instruction.location_2) is None and instruction.location_2 in walked_locations:
                continue

            # Get coordinates recursively
            coordinate_1 = get_coordinate_recursive(known_coordinates, walked_locations, location_instruction, instruction.location_1)
            if coordinate_1[0] is None:
                continue
            coordinate_2 = get_coordinate_recursive(known_coordinates, walked_locations, location_instruction, instruction.location_2)
            if coordinate_2[0] is None:
                continue

            # Get midway coordinate
            known_coordinates[location] = tuple((coordinate_1[i] + coordinate_2[i]) // 2 for i in range(2))
            if verbose >= 1:
                print(f'Found "{location}" at {known_coordinates[location]}.')
            return known_coordinates[location]

        # Case 4: location is equal to another location
        if instruction.type == 'equal':
            # Ensure no looping
            if known_coordinates.get(instruction.location_other) is None and instruction.location_other in walked_locations:
                continue

            # Get coordinate recurisvely
            coordinate = get_coordinate_recursive(known_coordinates, walked_locations, location_instruction, instruction.location_other)
            if coordinate[0] is None:
                continue
            known_coordinates[location] = coordinate
            if verbose >= 1:
                print(f'Found "{location}" at {known_coordinates[location]}.')
            return coordinate

        # Case 5: location is extrapolated from two other location
        if instruction.type == 'extrapolate':
            # Ensure no looping
            if known_coordinates.get(instruction.location_double) is None and instruction.location_double in walked_locations:
                continue
            if known_coordinates.get(instruction.location_subtract) is None and instruction.location_subtract in walked_locations:
                continue

            # Get coordinates recursively
            coordinate_double = get_coordinate_recursive(known_coordinates, walked_locations, location_instruction, instruction.location_double)
            if coordinate_double[0] is None:
                continue
            coordinate_subtract = get_coordinate_recursive(known_coordinates, walked_locations, location_instruction, instruction.location_subtract)
            if coordinate_subtract[0] is None:
                continue

            # Get extrapolated coordinate
            known_coordinates[location] = tuple(2 * coordinate_double[i] - coordinate_subtract[i] for i in range(2))
            if verbose >= 1:
                print(f'Found "{location}" at {known_coordinates[location]}.')
            return known_coordinates[location]

        # No other case
        if verbose >= 1:
            print(f'Invalid case "{instruction.type}"!')

    # No coordinate found
    if verbose >= 1:
        print(f'Failed to find coordinate for "{location}".')
    return (None, None)

# Parse instructions
location_instruction: dict[str, list[Instruction]] = {}
between_pairs: dict[tuple[str, str], list[str]] = {}
extrapolate_pairs: dict[tuple[str, str], list[str]] = {}
for line in input_str.splitlines():
    # Extract location & instruction
    m = re.match(r'([A-Z]+) is (.+)', line)
    location, instruction_str = m.groups()
    instruction = Instruction()
    location_instruction.setdefault(location, [])
    location_instruction[location].append(instruction)

    # Parse instruction
    if m := re.match(r'at (-?\d+),(-?\d+)', instruction_str):
        x, y = [int(i) for i in m.groups()]
        instruction.set_coordinate(x, y)
    elif m := re.match(r'([+-]\d+),([+-]\d+) from ([A-Z]+)', instruction_str):
        # Relative from A -> B
        dx_str, dy_str, location_ref = m.groups()
        dx = int(dx_str)
        dy = int(dy_str)
        instruction.set_relative(dx, dy, location_ref)

        # Relative from B -> A
        instruction_ref = Instruction()
        location_instruction.setdefault(location_ref, [])
        location_instruction[location_ref].append(instruction_ref)
        instruction_ref.set_relative(-dx, -dy, location)
    elif m := re.match(r'between ([A-Z]+) and ([A-Z]+)', instruction_str):
        location_1, location_2 = m.groups()

        # Make the first location smaller
        if location_2 < location_1:
            location_1, location_2 = location_2, location_1

        # Store as a between pair
        pair = (location_1, location_2)
        between_pairs.setdefault(pair, [])
        between_pairs[pair].append(location)

        # Store instruction
        instruction.set_between(location_1, location_2)

        # Extrapolation: C between A & B means C = (A+B)/2, or A = 2*C-B, or B = 2*C-A
        instruction_extrapolate_a = Instruction()
        instruction_extrapolate_b = Instruction()
        location_instruction.setdefault(location_1, [])
        location_instruction.setdefault(location_2, [])
        location_instruction[location_1].append(instruction_extrapolate_a)
        location_instruction[location_2].append(instruction_extrapolate_b)
        instruction_extrapolate_a.set_extrapolate(location, location_2)
        instruction_extrapolate_b.set_extrapolate(location, location_1)

        # Store as extrapolation pairs
        pair_1 = (location, location_1)
        pair_2 = (location, location_2)
        extrapolate_pairs.setdefault(pair_1, [])
        extrapolate_pairs.setdefault(pair_2, [])
        extrapolate_pairs[pair_1].append(location_2)
        extrapolate_pairs[pair_2].append(location_1)
    else:
        print(f'Failed to parse instruction of line: {line}')

# Set equal locations based on between pairs
for pair, locations in between_pairs.items():
    for location in locations:
        location_instruction.setdefault(location, [])
        for location_other in locations:
            if location != location_other:
                instruction = Instruction()
                location_instruction[location].append(instruction)
                instruction.set_equal(location_other)

# Set equal locations based on extrpolate pairs
for pair, locations in extrapolate_pairs.items():
    for location in locations:
        location_instruction.setdefault(location, [])
        for location_other in locations:
            if location != location_other:
                instruction = Instruction()
                location_instruction[location].append(instruction)
                instruction.set_equal(location_other)

# Find coordinate of SHOVEL recursively
known_coordinates: dict[str, tuple[int, int]] = {}
shovel_coordinate = get_coordinate_recursive(known_coordinates, set(), location_instruction, 'SHOVEL')
ans_1 = ','.join(str(x) for x in shovel_coordinate)
print(f'ans_1 = {ans_1}')

## Part 2

# Find coordinate of X recursively
X_coordinate = get_coordinate_recursive(known_coordinates, set(), location_instruction, 'X')
ans_2 = ','.join(str(x) for x in X_coordinate)
print(f'ans_2 = {ans_2}')

# Result: failed to find solution (complicated linear equations)

# PPBCWC is between BCKMW and GKF
# FQFBDM is -9,+69 from GKF
# HQNCN is -9,+69 from BCKMW
# VFJTG is between HQNCN and FQFBDM
