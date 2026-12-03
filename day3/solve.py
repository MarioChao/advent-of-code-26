import itertools

# input_str = input("Paste input: ")
input_str = open("day3/input", "r").read()

## Part 1

# Read grid
grid = input_str.split()
height = len(grid)
width = len(grid[0])

# Go through each top-left
ans_1 = 0
for i, j in itertools.product(range(0, height), range(0, width)):
    # Validate tree
    if grid[i][j] != '#':
        continue

    # Go through square dims
    for k in range(1, min(height - i, width - j)):
        # Check trees
        if grid[i][j + k] == '#' and grid[i + k][j] == '#' and grid[i + k][j + k] == '#':
            ans_1 += 1
print(f'{ans_1 = }')

## Part 2

# Go through each top corner
ans_2 = 0
for i, j in itertools.product(range(0, height), range(0, width)):
    # Validate tree
    if grid[i][j] != '#':
        continue

    # Go through each next clockwise point
    stop_k = min(height - i, j + 1)
    for k in range(0, stop_k):
        start_l = max(1, k - j)
        stop_l = min(width - j, height - i - k)
        for l in range(start_l, stop_l):
            # Get square coordinates
            p2 = (i + k, j + l)
            p3 = (i + k + l, j + l - k)
            p4 = (i + l, j - k)

            # Validate square within bound (already handled by the boundary conditions for k and l)
            # if max(x[0] for x in (p2, p3, p4)) >= height:
            #     continue
            # if max(x[1] for x in (p2, p3, p4)) >= width:
            #     continue
            # if min(x[0] for x in (p2, p3, p4)) < 0:
            #     continue
            # if min(x[1] for x in (p2, p3, p4)) < 0:
            #     continue

            # Check trees
            if all(grid[x[0]][x[1]] == '#' for x in (p2, p3, p4)):
                ans_2 += 1
print(f'{ans_2 = }')
