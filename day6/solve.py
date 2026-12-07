import itertools
import re

# input_str = input("Paste input: ")
input_str = open("day6/input", "r").read()

## Part 1

# Function for running BFS on a graph from a starting point
def get_bfs_result(graph: dict[int, set[int]], start_node: int):
    # Initialize BFS result
    result: dict[int, int] = {}
    result[start_node] = 0

    # Perform BFS traversal
    next_nodes = [start_node]
    next_distance = 0
    while len(next_nodes) > 0:
        # Copy nodes to iterate through
        iteration_nodes = next_nodes.copy()
        next_nodes.clear()

        # BFS traversal on nodes
        next_distance += 1
        for x in iteration_nodes:
            # Go through each connection
            for y in graph[x]:
                # Validate not traversed already
                if result.get(y) is not None:
                    continue

                # Traverse
                result[y] = next_distance
                next_nodes.append(y)

    # Return result
    return result

# Parse graph
node_connections: dict[int, set[int]] = {}
for line in input_str.split():
    # Parse line
    m = re.match(r'(\d+)-([0-9,]+)', line)
    base_str, connections = m.groups()
    base = int(base_str)

    # Append connections
    node_connections.setdefault(base, set())
    for x_str in connections.split(','):
        x = int(x_str)
        node_connections.setdefault(x, set())
        node_connections[base].add(x)
        node_connections[x].add(base)

# Find corner nodes
corner_nodes = []
for x, connections in node_connections.items():
    if len(connections) == 2:
        corner_nodes.append(x)

# Perform BFS traversal on corner nodes
bfs_results_corners = []
for x in corner_nodes:
    bfs_results_corners.append(get_bfs_result(node_connections, x))

# Middle of the grid will have a common distance to 3+ corners
ans_1 = None
for x in node_connections.keys():
    distance = bfs_results_corners[0][x]
    if all(result[x] == distance for result in bfs_results_corners):
        ans_1 = x
        break
print(f'{ans_1 = }')

## Part 2

# Function for finding intersecting points through trilateration between 2 points
def get_intersections_trilateration_2_points(xy1: tuple[int, int], l1_norm_1: int, xy2: tuple[int, int], l1_norm_2: int):
    # Ensure norms are nonnegative
    l1_norm_1 = abs(l1_norm_1)
    l1_norm_2 = abs(l1_norm_2)

    # Swap parameters if second norm is smaller
    if l1_norm_2 < l1_norm_1:
        xy1, xy2 = xy2, xy1
        l1_norm_1, l1_norm_2 = l1_norm_2, l1_norm_1

    # Go through possible points for first coordinate
    result = []
    for dx in range(-l1_norm_1, l1_norm_1 + 1):
        dy_mag = l1_norm_1 - abs(dx)
        dy_candidates = (dy_mag,) if dy_mag == 0 else (-dy_mag, dy_mag)
        for dy in dy_candidates:
            # Get point
            xy = (xy1[0] + dx, xy1[1] + dy)

            # Validate l1 norm to second coordinate
            l1_norm_3 = sum(abs(xy[i] - xy2[i]) for i in range(2))
            if l1_norm_3 != l1_norm_2:
                continue

            # Store point
            result.append(xy)

    # Return result
    return result

# Function for finding intersecting points through trilateration between 3 points
def get_intersections_trilateration_3_points(xy123: tuple[tuple[int, int], tuple[int, int], tuple[int, int]], l1_norms: tuple[int, int, int]):
    # Partial trilateration for possible coordinates
    partial_trilateration_results = []
    for comb in itertools.combinations(range(3), 2):
        partial_trilateration_results.append(
            get_intersections_trilateration_2_points(
                xy123[comb[0]], l1_norms[comb[0]],
                xy123[comb[1]], l1_norms[comb[1]],
            )
        )

    # Find intersection of partial trilateration to 'trilaterate' the coordinate
    result = []
    for xy in partial_trilateration_results[0]:
        if all(xy in result for result in partial_trilateration_results):
            result.append(xy)

    # Return result
    return result

# Define coordinates of lights 1 to 3
light_coordinates = [
    (47, 30),
    (29, 59),
    (56, 35),
    # (11, 20),
    # (10, 22),
    # (12, 20),
]

# Define target light id
target_light = 2026
# target_light = 7

# Run BFS traversal on lights 1 to 3
bfs_results_123 = []
for x in (1, 2, 3):
    bfs_result = get_bfs_result(node_connections, x)
    bfs_results_123.append(bfs_result)

# Trilaterate for candidate corner coordinates
corner_coordinate_candidates = []
for x in corner_nodes:
    light_123_distances = [result[x] for result in bfs_results_123]
    corner_coordinate_candidates.append(get_intersections_trilateration_3_points(light_coordinates, light_123_distances))

# Determine proper corners that form a square
corner_coordinates = []
for comb in itertools.product(*corner_coordinate_candidates):
    # Sort coordinates
    sorted_coordinates = sorted(comb)

    # Check aligned edges
    if sorted_coordinates[0][0] != sorted_coordinates[1][0]:
        continue
    if sorted_coordinates[2][0] != sorted_coordinates[3][0]:
        continue
    if sorted_coordinates[0][1] != sorted_coordinates[2][1]:
        continue
    if sorted_coordinates[1][1] != sorted_coordinates[3][1]:
        continue

    # Check same edge lengths
    width = sorted_coordinates[2][0] - sorted_coordinates[0][0]
    height = sorted_coordinates[1][1] - sorted_coordinates[0][1]
    if width != height:
        continue

    # Store square
    for xy in comb:
        corner_coordinates.append(xy)

# Trilaterate for target light coordinate using corners
light_corner_distances = [result[target_light] for result in bfs_results_corners]
target_coordinates = get_intersections_trilateration_3_points(corner_coordinates, light_corner_distances)

# Print the target coordinate
assert len(target_coordinates) == 1
ans_2 = ','.join(str(x) for x in target_coordinates[0])
print(f'ans_2 = {ans_2}')
