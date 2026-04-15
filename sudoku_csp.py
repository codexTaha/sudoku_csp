# -------------------------------------------------
# counters for board 
# -------------------------------------------------
bt_call = 0
bt_fail = 0


# -------------------------------------------------
# Building  nbr of every cell
# -------------------------------------------------
def build_nbr():
    nbr = {}

    for row in range(9):
        for col in range(9):
            cell = (row, col)
            cell_nbr = set()

            # same row
            for c in range(9):
                if c != col:
                    cell_nbr.add((row, c))

            # same column
            for r in range(9):
                if r != row:
                    cell_nbr.add((r, col))

            # same 3x3 box
            start_row = (row // 3) * 3
            start_col = (col // 3) * 3

            for r in range(start_row, start_row + 3):
                for c in range(start_col, start_col + 3):
                    if (r, c) != cell:
                        cell_nbr.add((r, c))

            nbr[cell] = cell_nbr

    return nbr


nbr = build_nbr()


# -------------------------------------------------
# Read board from file
# -------------------------------------------------
def read_board(file_name):
    board = []

    file = open(file_name, "r")

    for line in file:
        line = line.strip()

        if line != "":
            row = []
            for ch in line:
                row.append(int(ch))
            board.append(row)

    file.close()

    if len(board) != 9:
        return None

    for row in board:
        if len(row) != 9:
            return None

    return board


# -------------------------------------------------
# Print board
# -------------------------------------------------
def print_board(board):
    for row in range(9):
        if row != 0 and row % 3 == 0:
            print("-" * 21)

        for col in range(9):
            if col != 0 and col % 3 == 0:
                print("|", end=" ")

            print(board[row][col], end=" ")

        print()


# -------------------------------------------------
# Check if board is valid
# -------------------------------------------------
def check_board(board):
    # check rows
    for row in range(9):
        seen = set()

        for col in range(9):
            value = board[row][col]

            if value != 0:
                if value in seen:
                    return False
                seen.add(value)

    # check columns
    for col in range(9):
        seen = set()

        for row in range(9):
            value = board[row][col]

            if value != 0:
                if value in seen:
                    return False
                seen.add(value)

    # check 3x3 boxes
    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            seen = set()

            for row in range(box_row, box_row + 3):
                for col in range(box_col, box_col + 3):
                    value = board[row][col]

                    if value != 0:
                        if value in seen:
                            return False
                        seen.add(value)

    return True


# -------------------------------------------------
# Make domain
# -------------------------------------------------
def make_domain(board):
    domain = {}
    all_values = set([1, 2, 3, 4, 5, 6, 7, 8, 9])

    for row in range(9):
        for col in range(9):
            cell = (row, col)

            if board[row][col] != 0:
                domain[cell] = set([board[row][col]])
            else:
                used = set()

                for neighbor in nbr[cell]:
                    r, c = neighbor
                    if board[r][c] != 0:
                        used.add(board[r][c])

                possible = all_values - used

                if len(possible) == 0:
                    return None

                domain[cell] = possible

    return domain


# -------------------------------------------------
# Copy domain
# -------------------------------------------------
def copy_domain(domain):
    new_domain = {}

    for cell in domain:
        new_domain[cell] = set(domain[cell])

    return new_domain


# -------------------------------------------------
# Convert domain to board
# -------------------------------------------------
def domain_to_board(domain):
    board = []

    for row in range(9):
        new_row = []

        for col in range(9):
            cell = (row, col)

            if len(domain[cell]) == 1:
                value = list(domain[cell])[0]
                new_row.append(value)
            else:
                new_row.append(0)

        board.append(new_row)

    return board


# -------------------------------------------------
# Check  all cells are assigned
# -------------------------------------------------
def is_complete(domain):
    for cell in domain:
        if len(domain[cell]) != 1:
            return False

    return True


# -------------------------------------------------
# Select next unassigned cell (MRV)
# -------------------------------------------------
def select_unassigned_cell(domain):
    best_cell = None
    best_size = 10

    for cell in domain:
        size = len(domain[cell])

        if size > 1 and size < best_size:
            best_size = size
            best_cell = cell

    return best_cell


# -------------------------------------------------
# Check if chosen value is safe
# -------------------------------------------------
def is_safe(domain, cell, value):
    for neighbor in nbr[cell]:
        if len(domain[neighbor]) == 1:
            neighbor_value = list(domain[neighbor])[0]

            if neighbor_value == value:
                return False

    return True


# -------------------------------------------------
# Forward checking
# -------------------------------------------------
def forward_check(domain, cell):
    value = list(domain[cell])[0]

    for neighbor in nbr[cell]:
        if value in domain[neighbor]:
            if len(domain[neighbor]) == 1:
                return False

            domain[neighbor].remove(value)

            if len(domain[neighbor]) == 0:
                return False

    return True


# -------------------------------------------------
# AC-3 revise
# -------------------------------------------------
def revise(domain, cell1, cell2):
    revised = False

    if len(domain[cell2]) == 1:
        value2 = list(domain[cell2])[0]

        if value2 in domain[cell1]:
            domain[cell1].remove(value2)
            revised = True

    return revised


# -------------------------------------------------
# AC-3 algorithm
# -------------------------------------------------
def ac3(domain, queue=None):
    if queue is None:
        queue = []

        for cell1 in domain:
            for cell2 in nbr[cell1]:
                queue.append((cell1, cell2))

    index = 0

    while index < len(queue):
        cell1, cell2 = queue[index]
        index = index + 1

        if revise(domain, cell1, cell2):
            if len(domain[cell1]) == 0:
                return False

            for neighbor in nbr[cell1]:
                if neighbor != cell2:
                    queue.append((neighbor, cell1))

    return True


# -------------------------------------------------
# Backtracking
# -------------------------------------------------
def backtrack(domain):
    global bt_call
    global bt_fail

    bt_call = bt_call + 1

    if is_complete(domain):
        final_board = domain_to_board(domain)

        if check_board(final_board):
            return domain
        else:
            bt_fail = bt_fail + 1
            return None

    cell = select_unassigned_cell(domain)

    if cell is None:
        bt_fail = bt_fail + 1
        return None

    values = list(domain[cell])
    values.sort()

    for value in values:
        if not is_safe(domain, cell, value):
            continue

        new_domain = copy_domain(domain)

        # assign value
        new_domain[cell] = set([value])

        # forward checking
        ok = forward_check(new_domain, cell)

        if not ok:
            continue

        # AC-3 after assignment
        queue = []

        for neighbor in nbr[cell]:
            queue.append((neighbor, cell))
            queue.append((cell, neighbor))

        ok = ac3(new_domain, queue)

        if ok:
            result = backtrack(new_domain)

            if result is not None:
                return result

    bt_fail = bt_fail + 1
    return None


# -------------------------------------------------
# Solve one board
# -------------------------------------------------
def solve_board(board):
    if board is None:
        return None

    if not check_board(board):
        return None

    domain = make_domain(board)

    if domain is None:
        return None

    ok = ac3(domain)

    if not ok:
        return None

    result = backtrack(domain)

    if result is None:
        return None

    solved_board = domain_to_board(result)

    if not check_board(solved_board):
        return None

    return solved_board


# -------------------------------------------------
# Solve one file and show statistics
# -------------------------------------------------
def solve_file(file_name):
    global bt_call
    global bt_fail

    bt_call = 0
    bt_fail = 0

    print("=" * 40)
    print("Solving:", file_name)
    print("=" * 40)

    board = read_board(file_name)

    if board is None:
        print("Could not read board.")
        print()
        return

    print("Original Board:")
    print_board(board)
    print()

    solved = solve_board(board)

    if solved is None:
        print("No solution found.")
    else:
        print("Solved Board:")
        print_board(solved)

    print()
    print("BACKTRACK function calls   =", bt_call)
    print("BACKTRACK returned failure =", bt_fail)

    if file_name == "easy.txt":
        print("Comment: Very easy board. Constraint propagation solved it with almost no search.")
    elif file_name == "medium.txt":
        print("Comment: Medium board. Some search was needed, but still very little backtracking.")
    elif file_name == "hard.txt":
        print("Comment: Hard board. Much more search was needed, so calls and failures increased.")
    elif file_name == "veryhard.txt":
        print("Comment: Very hard board. A very large search space caused many calls and many failures.")

    print()
    print()


# -------------------------------------------------
# Main
# -------------------------------------------------
def main():
    files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]

    for file_name in files:
        solve_file(file_name)


main()
