# input_str = input("Paste input: ")
input_str = open("day4/input", "r").read()

## Part 1

# Define function for solving a single barcode
def get_min_instructions(barcode: str):
    # Go through possible lengths of instruction
    result = 0
    for i in range(1, len(barcode) + 1):
        # Determine if this length is possible
        is_valid = True
        for m in range(0, i):
            # Initialize placeholder char
            temp_char = None
            for n in range(m, len(barcode), i):
                # Update temp char if needed
                if temp_char is None and barcode[n] != '?':
                    temp_char = barcode[n]

                # Check valid
                is_valid = is_valid and (barcode[n] == '?' or barcode[n] == temp_char)
                if not is_valid:
                    break

            # Early exit when invalid
            if not is_valid:
                break

        # If possible, set as result
        if is_valid:
            result = i
            break

    # Return result
    return result

# Go through each barcode
ans_1 = 0
barcode_list = input_str.split()
for barcode in barcode_list:
    ans_1 += get_min_instructions(barcode)
print(f'{ans_1 = }')

## Part 2

# Combine into single barcode
ans_2 = get_min_instructions(''.join(barcode_list))
print(f'{ans_2 = }')
