import re
import tqdm

input_str = open("day11/input", "r").read()

## Part 1

# Class representing a single instruction of the logistics software
class LogisticsInstruction:
    def __init__(self):
        self.type = None
        self.has_condition = False
        self.x = None
        self.y = None
        self.is_greater_than = None

    def set_add(self, x: int):
        self.type = 'add'
        self.x = x

    def set_minus(self, x: int):
        self.type = 'minus'
        self.x = x

    def set_condition(self, is_greater_than: bool, y: int):
        self.has_condition = True
        self.is_greater_than = is_greater_than
        self.y = y

    def __repr__(self):
        result = ''
        if self.type == 'add':
            result += f'acc = acc + {self.x}'
        elif self.type == 'minus':
            result += f'acc = {self.x} - acc'
        if self.has_condition:
            result += f' if acc {'>' if self.is_greater_than else '<'} {self.y}'
        return result

# Class representing a number line with interval operations
class NumberLine:
    POS_INF = int(1e99)
    NEG_INF = int(-1e99)

    def __init__(self):
        self.interval_starts = [NumberLine.NEG_INF]
        self.interval_values = [0]

    def get_copy(self):
        result = NumberLine()
        result.interval_starts = self.interval_starts.copy()
        result.interval_values = self.interval_values.copy()

    def add_number_line(self, number_line: NumberLine):
        for i in range(0, len(number_line.interval_starts)):
            interval_end = number_line.interval_starts[i + 1] if i + 1 < len(number_line.interval_starts) else None
            self.add_value_to_interval(number_line.interval_starts[i], interval_end, number_line.interval_values[i])

    def get_extracted_interval(self, interval_start: int | None, interval_end_excluded: int | None):
        # Add portion of number line included in given interval
        result = NumberLine()
        for i in range(0, len(self.interval_starts)):
            # Get iteration interval info
            it_interval_start = self.interval_starts[i]
            it_interval_end = self.interval_starts[i + 1] if i + 1 < len(self.interval_starts) else NumberLine.POS_INF
            it_interval_value = self.interval_values[i]

            # Get intersected
            intersect_start = max(interval_start, it_interval_start) if interval_start else it_interval_start
            intersect_end = min(interval_end_excluded, it_interval_end) if interval_end_excluded and it_interval_end else it_interval_end
            is_intersected = intersect_start < intersect_end

            # Add intersected
            if is_intersected:
                if intersect_end == NumberLine.POS_INF:
                    intersect_end = None
                result.add_value_to_interval(intersect_start, intersect_end, it_interval_value)

        # Return result
        return result

    def get_value_at_point(self, point: int):
        return self.get_extracted_interval(point, point + 1).interval_values[1]

    def get_is_point_in_interval_static(point: int, interval_start: int | None, interval_end_excluded: int | None):
        # Exclude before & after
        result = True
        if interval_start and point < interval_start:
            result = False
        elif interval_end_excluded and interval_end_excluded <= point:
            result = False

        # Return result
        return result

    def add_value_to_interval(self, interval_start: int | None, interval_end_excluded: int | None, delta: int):
        # Get new interval starts
        new_interval_starts_set = set(self.interval_starts)
        if interval_start:
            new_interval_starts_set.add(interval_start)
        if interval_end_excluded:
            new_interval_starts_set.add(interval_end_excluded)
        new_interval_starts = sorted(list(new_interval_starts_set))

        # Fill up new interval values
        new_interval_values: list[int] = []
        orig_idx = 0
        new_idx = 0
        orig_size = len(self.interval_starts)
        new_size = len(new_interval_starts)
        while new_idx < new_size:
            # Update orig index
            while orig_idx + 1 < orig_size and self.interval_starts[orig_idx + 1] <= new_interval_starts[new_idx]:
                orig_idx += 1

            # Add interval
            is_in_interval = NumberLine.get_is_point_in_interval_static(new_interval_starts[new_idx], interval_start, interval_end_excluded)
            new_interval_values.append(self.interval_values[orig_idx] + (delta if is_in_interval else 0))
            new_idx += 1

        # Update stored intervals
        self.interval_starts = new_interval_starts
        self.interval_values = new_interval_values

    def apply_transform(self, will_flip: bool, offset_after: int):
        new_interval_starts: list[int] = []

        # Flip
        if will_flip:
            new_interval_starts.append(NumberLine.NEG_INF)
            for x in self.interval_starts[:0:-1]:
                new_interval_starts.append(-x + 1)
            self.interval_values = self.interval_values[::-1]
        else:
            new_interval_starts = self.interval_starts.copy()

        # Offset
        for i in range(1, len(new_interval_starts)):
            new_interval_starts[i] += offset_after

        # Update interval
        self.interval_starts = new_interval_starts

    def __repr__(self):
        result = ''
        for i in range(len(self.interval_starts)):
            interval_start = str(self.interval_starts[i]) if self.interval_starts[i] != NumberLine.NEG_INF else '-inf'
            interval_value = str(self.interval_values[i])
            if result:
                result += '\n'
            result += interval_start + ' : ' + interval_value
        return result

# Function to parse a single instruction of the logistics software
def get_parsed_logistics_instruction(line: str):
    # Go through each cases
    result = LogisticsInstruction()
    condition_str = None
    if m := re.match(r'acc = acc \+ (-?\d+)(.*)', line):
        a, condition_str = m.groups()
        result.set_add(int(a))
    elif m := re.match(r'acc = (-?\d+) - acc(.*)', line):
        a, condition_str = m.groups()
        result.set_minus(int(a))
    
    # Parse condition
    if condition_str:
        if m := re.match(r' if acc ([><]) (-?\d+)', condition_str):
            c, d = m.groups()
            result.set_condition(c == '>', int(d))

    # Return result
    return result

# Function to determine whether a value satisfies an instruction's condition
def get_is_satisfy_instruction_condition(instruction: LogisticsInstruction, value: int):
    is_satisfy = True
    if instruction.has_condition:
        is_satisfy = False
        if instruction.is_greater_than and value > instruction.y:
            is_satisfy = True
        elif not instruction.is_greater_than and value < instruction.y:
            is_satisfy = True
    return is_satisfy

# Function to compute the result of the logistics software
def get_logistics_software_result(instructions: list[LogisticsInstruction], start_value: int):
    # Execute lines
    result = start_value
    for line in instructions:
        # Check satisfying condition
        if not get_is_satisfy_instruction_condition(line, result):
            continue

        # Modify value
        if line.type == 'add':
            result += line.x
        elif line.type == 'minus':
            result = line.x - result

    # Return result
    return result

# Parse instructions
instructions = [get_parsed_logistics_instruction(line) for line in input_str.splitlines()]

# Get result of running algorithm with 2026
ans_1 = get_logistics_software_result(instructions, 2026)
print(f'{ans_1 = }')

## Part 2

# Function to compute possible inputs for a given output (exponential time)
# note: used to verify results for small inputs
def get_logistics_software_possible_inputs(instructions: list[LogisticsInstruction], output_value: int):
    # Execute reversed instructions
    inputs = set()
    inputs.add(output_value)
    for line in instructions[::-1]:
        # Get possible inputs for this instruction
        next_inputs = set()
        for value_2 in inputs:
            # Get inversed number
            value_1 = value_2
            if line.type == 'add':
                value_1 = value_2 - line.x
            elif line.type == 'minus':
                value_1 = line.x - value_2

            # Resolve condition
            if line.has_condition:
                # Case 1: no change (condition fails for value_2)
                if not get_is_satisfy_instruction_condition(line, value_2):
                    next_inputs.add(value_2)
                # Case 2: changed (condition satisfies for value_1)
                if get_is_satisfy_instruction_condition(line, value_1):
                    next_inputs.add(value_1)
            else:
                next_inputs.add(value_1)
        inputs = next_inputs

    # Return result
    return inputs

# Function to.reduce instructions (not needed)
def get_reduced_instructions(instructions: list[LogisticsInstruction]):
    pass

# Function to compute number of possible inputs over output ranges
def get_logisitcs_software_input_count_ranges(instructions: list[LogisticsInstruction]):
    # Count possible inputs over intervals
    # note: if no condition --> domain shifts
    # note: for each condition --> domain changes
    result = NumberLine()
    result.add_value_to_interval(None, None, 1)
    for line in instructions:
        # Validate instruction
        if line.type != 'add' and line.type != 'minus':
            continue

        # Determine shifts & flips
        will_flip = (line.type == 'minus')
        offset_after = line.x

        # Divide case based on having condition or not
        if line.has_condition:
            # Determine original & flipped portion
            original_portion: NumberLine
            flipped_portion: NumberLine
            if line.is_greater_than:
                original_portion = result.get_extracted_interval(None, line.y + 1)
                flipped_portion = result.get_extracted_interval(line.y + 1, None)
            else:
                original_portion = result.get_extracted_interval(line.y, None)
                flipped_portion = result.get_extracted_interval(None, line.y)

            # Transform flipped portion
            flipped_portion.apply_transform(will_flip, offset_after)

            # Combine to result
            original_portion.add_number_line(flipped_portion)
            result = original_portion
        else:
            # Apply transform
            result.apply_transform(will_flip, offset_after)

    # Return result
    return result

# Get number of possible inputs over output ranges
input_count_ranges = get_logisitcs_software_input_count_ranges(instructions)

# Get number of possible inputs for 2026
ans_2 = input_count_ranges.get_value_at_point(2026)
print(f'{ans_2 = }')
