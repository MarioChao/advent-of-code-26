import itertools
import tqdm

input_str = open("day10/input", "r").read()

## Part 1

# Constants
ADJACENT_DXDYS = [(0, -1), (0, 1), (-1, 0), (1, 0)]
OBSTACLE = '#'
PATH_CHAR = '#'

# Function for getting adjacent in-bound cells in a grid
def get_adjacent_in_bound_xys(xy: tuple[int, int], rows: int, cols: int):
    # Get adjacent cells
    result: list[int, int] = []
    for dx, dy in ADJACENT_DXDYS:
        # Get adjacent cell
        x = xy[0] + dx
        y = xy[1] + dy

        # Store cell if in bound
        if x < 0 or x >= rows or y < 0 or y >= cols:
            continue
        result.append((x, y))

    # Return result
    return result

# Function for running BFS on a grid
def get_bfs_result(grid: list[str], start_xys: list[tuple[int, int]]):
    # Get grid info
    rows = len(grid)
    cols = len(grid[0])

    # Initialize BFS result
    result: list[list[int | None]] = [[None for _ in range(cols)] for _ in range(rows)]
    next_xys = []
    for xy in start_xys:
        result[xy[0]][xy[1]] = 0
        next_xys.append(xy)
    next_distance = 0

    # Perform BFS traversal
    while len(next_xys) > 0:
        # Copy nodes to iterate through
        iteration_xys = next_xys.copy()
        next_xys.clear()

        # BFS traversal on nodes
        next_distance += 1
        for xy in iteration_xys:
            # Go through each adjacent cell
            for x1, y1 in get_adjacent_in_bound_xys(xy, rows, cols):
                # Validate not traversed & not obstacle
                if result[x1][y1] is not None or grid[x1][y1] == OBSTACLE:
                    continue

                # Traverse
                result[x1][y1] = next_distance
                next_xys.append((x1, y1))

    # Return result
    return result

# Function for getting positions of a string in a grid
def get_occurrences_in_grid(grid: list[str], query: str):
    # Get grid info
    rows = len(grid)
    cols = len(grid[0])

    # Find occurrences of string
    result: list[tuple[int, int]] = []
    for x, y in itertools.product(range(rows), range(cols)):
        if grid[x][y] == query:
            result.append((x, y))

    # Return result
    return result

# Function for getting the instructions needed for robots to reach shelters in a region
def get_instruction_count(grid: list[str]):
    # Get robots and shelters
    robot_xys = get_occurrences_in_grid(grid, '@')
    shelter_xys = get_occurrences_in_grid(grid, 'S')

    # Find instructions needed for the robots in each region
    result = 0
    for robot_xy in robot_xys:
        # Perform BFS traversal
        robot_bfs_result = get_bfs_result(grid, [robot_xy])

        # Find shelter for the robot
        shelter_xy = None
        for sx, sy in shelter_xys:
            if robot_bfs_result[sx][sy] is not None:
                shelter_xy = (sx, sy)
                break

        # Add to region instructions
        assert shelter_xy is not None
        result += robot_bfs_result[sx][sy]

    # Return result
    return result

# Parse regions
region_strs = input_str.split('\n\n')
region_grids = [line.splitlines() for line in region_strs]

# Get minimum instruction in each region
region_instruction_counts = [get_instruction_count(grid) for grid in region_grids]

# Get product of instructions
ans_1 = 1
for x in region_instruction_counts:
    ans_1 *= x
print(f'{ans_1 = }')

## Part 2

# Function for getting valid adjacent tuple xys in a grid
def get_adjacent_tuple_xys(grid: list[str], txy: tuple[tuple[int, int]], wall_char: str):
    # Get grid info
    rows = len(grid)
    cols = len(grid[0])

    # Get adjacent txys
    txy_list: list[tuple[tuple[int, int]]] = []
    for dx, dy in ADJACENT_DXDYS:
        iteration_xys: list[tuple[int, int]] = []
        for xy in txy:
            # Get adjacent cell
            x1 = xy[0] + dx
            y1 = xy[1] + dy

            # Validate in bound & path
            is_valid = True
            if x1 < 0 or x1 >= rows or y1 < 0 or y1 >= cols:
                is_valid = False
            elif grid[x1][y1] == wall_char:
                is_valid = False

            # Add xy
            if is_valid:
                iteration_xys.append((x1, y1))
            else:
                iteration_xys.append(xy)

        # Store tuple xy
        txy_list.append(tuple(xy for xy in iteration_xys))

    # Return result
    return tuple(txy for txy in txy_list)

# Function for getting valid reversed adjacent tuple xys in a grid
def get_reversed_adjacent_tuple_xys(grid: list[str], txy: tuple[tuple[int, int]], wall_char: str):
    # Get grid info
    rows = len(grid)
    cols = len(grid[0])

    # Get adjacent txys
    txy_list: list[tuple[tuple[int, int]]] = []
    for dx, dy in ADJACENT_DXDYS:
        # Get possible reverse adjacents for each xy
        reverse_adjacents_list: list[list[tuple[int, int]]] = []
        for xy in txy:
            reverse_adjacents: list[tuple[int, int]] = []
            candidate_reverses = [
                (xy[0] - dx, xy[1] - dy),
                (xy[0], xy[1]),
            ]
            for x0, y0 in candidate_reverses:
                # Validate in bound & path
                if x0 < 0 or x0 >= rows or y0 < 0 or y0 >= cols:
                    continue
                elif grid[x0][y0] == wall_char:
                    continue

                # Get moved cell
                x1 = x0 + dx
                y1 = y0 + dy

                # Resolve blocked
                is_blocked = False
                if x1 < 0 or x1 >= rows or y1 < 0 or y1 >= cols:
                    is_blocked = True
                elif grid[x1][y1] == wall_char:
                    is_blocked = True
                if is_blocked:
                    x1 = x0
                    y1 = y0

                # Check moved to same place
                if (x1, y1) == xy:
                    reverse_adjacents.append((x0, y0))

            # Add to reverse adjacents list
            reverse_adjacents_list.append(reverse_adjacents)

        # Store all combinations of reverse adjacents
        for xys_comb in itertools.product(*reverse_adjacents_list):
            txy_list.append(xys_comb)

    # Return result
    return tuple(txy for txy in txy_list)

# Function for running broadcasted BFS on a grid
def get_broadcasted_bfs_result(grid: list[str], start_xys: list[tuple[int, int]], grid_weight: list[list[int | None]], reverse: bool, max_size: int):
    # Initialize BFS info
    init_txy = tuple(xy for xy in start_xys)
    result = {}
    result[init_txy] = 0
    next_txys = [init_txy]
    next_distance = 0

    # Perform BFS traversal
    while len(next_txys) > 0:
        # Copy nodes to iterate through
        iteration_txys = next_txys.copy()
        next_txys.clear()

        # BFS traversal on nodes
        next_distance += 1
        for txy in tqdm.tqdm(iteration_txys, f'Distance {next_distance}'):
            # Get adjacent tuple xys
            adjacent_tuple_xys = None
            if reverse:
                adjacent_tuple_xys = get_reversed_adjacent_tuple_xys(grid, txy, OBSTACLE)
            else:
                adjacent_tuple_xys = get_adjacent_tuple_xys(grid, txy, OBSTACLE)

            # Go through each adjacent tuple xys
            for txy1 in adjacent_tuple_xys:
                # Validate not traversed
                if result.get(txy1) is not None:
                    continue

                # Validate at least one decreasing weight
                if all(grid_weight[txy1[i][0]][txy1[i][1]] > grid_weight[txy[i][0]][txy[i][1]] for i in range(len(txy))):
                    continue

                # Traverse
                result[txy1] = next_distance
                next_txys.append(txy1)

        # Check max size
        if len(result) > max_size:
            break

    # Return result
    return result

# Function for getting the instructions needed for robots to reach shelters in a region under broadcast mode
def get_broadcasted_instruction_count(grid: list[str]):
    # Get robots and shelters
    robot_xys = get_occurrences_in_grid(grid, '@')
    shelter_xys = get_occurrences_in_grid(grid, 'S')

    # Peform BFS from shelters & broadcasted BFS for robots
    shelters_bfs_result = get_bfs_result(grid, shelter_xys)
    robots_broadcasted_bfs_result = get_broadcasted_bfs_result(grid, robot_xys, shelters_bfs_result, False, 5e6)

    # Peform BFS from robots & reverse broadcasted BFS for shelters
    robots_bfs_result = get_bfs_result(grid, robot_xys)
    shelters_broadcasted_bfs_result = get_broadcasted_bfs_result(grid, shelter_xys, robots_bfs_result, True, 1e6)

    # Get instruction count for region
    result = None
    for txy, count1 in robots_broadcasted_bfs_result.items():
        if count2 := shelters_broadcasted_bfs_result.get(txy):
            print(txy, robots_broadcasted_bfs_result[txy], shelters_broadcasted_bfs_result[txy])
            result = count1 + count2
            break
    # 21, 16, 34
    # 41, 25, 34, 58, 463

    # Return result
    return result

# Get minimum broadcast instruction in each region (~2 minutes)
region_broadcast_instruction_counts = [get_broadcasted_instruction_count(grid) for grid in region_grids]
print(region_broadcast_instruction_counts)

# Get product of instructions
ans_2 = 1
for x in region_broadcast_instruction_counts:
    ans_2 *= x
print(f'{ans_2 = }')
