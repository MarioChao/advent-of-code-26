import itertools

input_str = open("day9/input", "r").read()

## Part 1

# Trace information and constants
TRACE_MAP_DXDYS = {
    '|': [(-1, 0), (1, 0)],
    '-': [(0, -1), (0, 1)],
    'F': [(0, 1), (1, 0)],
    '7': [(0, -1), (1, 0)],
    'L': [(0, 1), (-1, 0)],
    'J': [(0, -1), (-1, 0)],
}
ADJACENT_DXDYS = [(0, -1), (0, 1), (-1, 0), (1, 0)]
DAMAGED_TRACE = '.'
OBSTRUCTION = '#'
CHAR_PRINT_TIMES = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}
CHAR_POSITION_TIME_MULTIPLIER_XY = (1, 1000)

# Function to get a copy of a board
def get_board_copy(board: list[list[str]]):
    return [[x for x in row] for row in board]

# Function to get adjacent cell xys
def get_adjacent_xys(x: int, y: int):
    return [(x + dx, y + dy, dx, dy) for dx, dy in ADJACENT_DXDYS]

# Function to get deduced trace candidates of one cell
def get_deduced_candidates_at(board: list[list[str]], x: int, y: int):
    # Get board info
    rows = len(board)
    cols = len(board[0])

    # Get possible trace candidates
    result = []
    for test_trace, test_trace_dxdys in TRACE_MAP_DXDYS.items():
        # Check if adjacent information matches present board
        is_matching = True
        for x1, y1, dx, dy in get_adjacent_xys(x, y):
            # Check connection with adjacent
            is_connected_to_adjacent = (dx, dy) in test_trace_dxdys
            is_connected_from_adjacent = None
            if x1 < 0 or x1 >= cols or y1 < 0 or y1 >= rows:
                is_connected_from_adjacent = False
            elif board[x1][y1] == DAMAGED_TRACE:
                pass
            elif board[x1][y1] == OBSTRUCTION:
                is_connected_from_adjacent = False
            else:
                is_connected_from_adjacent = (-dx, -dy) in TRACE_MAP_DXDYS[board[x1][y1]]

            # Resolve matching connection
            if is_connected_from_adjacent is not None and is_connected_to_adjacent != is_connected_from_adjacent:
                is_matching = False
                break

        # Add to candidates if matched
        if is_matching:
            result.append(test_trace)

    # Return result
    return result

# Function to deduce the trace of one cell
def get_deduced_trace_at(board: list[list[str]], x: int, y: int):
    # Get trace candidates
    trace_candidates = get_deduced_candidates_at(board, x, y)

    # Set result if only one candidate
    result = None
    if len(trace_candidates) == 1:
        result = trace_candidates[0]

    # Return result
    return result

# Function to fill out deducible traces of a board
def get_deduced_board(board: list[list[str]]):
    # Get board info
    rows = len(board)
    cols = len(board[0])

    # Get initial deduced cells
    deduced_cells: list[tuple[int, int]] = []
    result = get_board_copy(board)
    for x, y in itertools.product(range(rows), range(cols)):
        if result[x][y] == DAMAGED_TRACE and (trace := get_deduced_trace_at(board, x, y)):
            result[x][y] = trace
            deduced_cells.append((x, y))

    # Deduce cells repeatedly
    while len(deduced_cells) > 0:
        # Copy cells to queue
        cells_queue = deduced_cells.copy()
        deduced_cells.clear()

        # Go through queue
        for x, y in cells_queue:
            # Check adjacent cells
            for x1, y1, _, _ in get_adjacent_xys(x, y):
                # Validate within bounds
                if x1 < 0 or x1 >= cols or y1 < 0 or y1 >= rows:
                    continue

                # Check deducible
                if result[x1][y1] == DAMAGED_TRACE and (trace := get_deduced_trace_at(result, x1, y1)):
                    result[x1][y1] = trace
                    deduced_cells.append((x1, y1))

    # Return result
    return result

# Function for printing a board
def print_board(board: list[list[str]]):
    print('\n'.join(''.join(x for x in row) for row in board))

# Function to get the printing time of a board (without deducing)
def get_board_print_time(board: list[list[str]]):
    # Get board info
    rows = len(board)
    cols = len(board[0])

    # Count print time
    result = 0
    for x, y in itertools.product(range(rows), range(cols)):
        if CHAR_PRINT_TIMES.get(board[x][y]):
            position_multiplier = 1 + x * CHAR_POSITION_TIME_MULTIPLIER_XY[0] + y * CHAR_POSITION_TIME_MULTIPLIER_XY[1]
            result += CHAR_PRINT_TIMES[board[x][y]] * position_multiplier

    # Return result
    return result

# Read original mainboard
board_original = [[x for x in line] for line in input_str.splitlines()]

# Get deduced board
deduced_board = get_deduced_board(board_original)

# Get print time
ans_1 = get_board_print_time(deduced_board)
print(f'{ans_1 = }')

## Part 2

# Function to count number of damaged traces
def get_damaged_traces_count(board: list[list[str]]):
    # Get board info
    rows = len(board)
    cols = len(board[0])

    # Count damaged traces
    result = 0
    for x, y in itertools.product(range(rows), range(cols)):
        result += 1 if board[x][y] == DAMAGED_TRACE else 0

    # Return result
    return result

# Function to get adjacent cells of from a known trace
def get_adjacent_xys_from_trace(trace: str, x: int, y: int):
    return [(x + dx, y + dy) for dx, dy in TRACE_MAP_DXDYS[trace]]

# Function to find the other chain endpoint from a damaged trace, or None if no unique single chain
def get_other_chain_endpoint_from(board: list[list[str]], x: int, y: int):
    # Get board info
    rows = len(board)
    cols = len(board[0])

    # Find connected chain
    cxys: list[tuple[int, int]] = []
    for x1, y1, dx, dy in get_adjacent_xys(x, y):
        # Validate in bounds
        if x1 < 0 or x1 >= cols or y1 < 0 or y1 >= rows:
            continue

        # Check connected trace
        is_connected_from_adjacent = False
        if TRACE_MAP_DXDYS.get(board[x1][y1]) is not None:
            is_connected_from_adjacent = (-dx, -dy) in TRACE_MAP_DXDYS[board[x1][y1]]

        # Resolve connected
        if is_connected_from_adjacent:
            cxys.append((x1, y1))
            break

    # Validate one connected
    if len(cxys) != 1:
        return None

    # Find other chain endpoint
    prev_xy = (x, y)
    cx, cy = cxys[0]
    while board[cx][cy] != DAMAGED_TRACE:
        # Get a different adjacent
        for x, y in get_adjacent_xys_from_trace(board[cx][cy], cx, cy):
            # Validate different
            if (x, y) == prev_xy:
                continue

            # Traverse
            prev_xy = (cx, cy)
            cx, cy = x, y
            break

    # Return endpoint
    return (cx, cy)

## Function to partially repair a deduced board for one iteration
def get_repaired_board_after_one_iteration(board: list[list[str]]):
    # Get board info
    rows = len(board)
    cols = len(board[0])

    # Store each damaged trace as an isolated node or a chained endpoint
    # note: after deducing, each damaged cell has 0-1 undetermined edges
    damaged_xy_groups: list[list[tuple[int, int]]] = []
    looked_xys: set[tuple[int, int]] = set()
    result = get_board_copy(board)
    for x, y in itertools.product(range(rows), range(cols)):
        # Validate damaged trace
        if board[x][y] != DAMAGED_TRACE:
            continue

        # Validate not looked
        if (x, y) in looked_xys:
            continue

        # Try getting other endpoint
        other_endpoint = get_other_chain_endpoint_from(result, x, y)
        if other_endpoint:
            damaged_xy_groups.append([(x, y), other_endpoint])
            looked_xys.add((x, y))
            looked_xys.add(other_endpoint)
        else:
            damaged_xy_groups.append([(x, y)])
            looked_xys.add((x, y))

    # Repair nodes when possible
    for xy_group in damaged_xy_groups:
        # Case 1: single point (skip repair)
        if len(xy_group) == 1:
            continue

        # Case 2: endpoints next to each other
        l1_norm = sum(abs(xy_group[0][i] - xy_group[1][i]) for i in range(2))
        if l1_norm == 1:
            # Deduce each trace
            x1, y1 = xy_group[0]
            x2, y2 = xy_group[1]
            result[x2][y2] = '#'
            trace_1 = get_deduced_trace_at(result, x1, y1)
            result[x2][y2] = '.'
            result[x1][y1] = '#'
            trace_2 = get_deduced_trace_at(result, x2, y2)
            result[x1][y1] = '.'

            # Set trace
            if trace_1 is not None:
                result[x1][y1] = trace_1
            if trace_2 is not None:
                result[x2][y2] = trace_2

    # Return result
    return result

## Function to repair a deduced board to form a single closed loop
def get_repaired_board(board: list[list[str]]):
    # Repair until no more change in number of damaged traces
    result = None
    prev_damaged_count = get_damaged_traces_count(board)
    result = get_board_copy(board)
    while True:
        # Repair & deduce & count damage
        result = get_repaired_board_after_one_iteration(result)
        result = get_deduced_board(result)
        damaged_count = get_damaged_traces_count(result)

        # Exit if same
        if prev_damaged_count == damaged_count:
            break
        prev_damaged_count = damaged_count

    # Return result
    return result

# Get repaired board
repaired_board = get_repaired_board(deduced_board)

# Get print time
ans_2 = get_board_print_time(repaired_board)
print(f'{ans_2 = }')

# print_board(deduced_board)
# print_board(repaired_board)
print(get_damaged_traces_count(deduced_board))
print(get_damaged_traces_count(repaired_board))
