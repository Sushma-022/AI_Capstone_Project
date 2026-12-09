
# Multi-Agent Path Planning
# Step 1: Grid Environment

ROWS = 8
COLS = 8

# '#' represents an obstacle.
# '.' represents a free cell.
grid = [
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", "#", ".", ".", ".", "."],
    [".", ".", ".", "#", ".", ".", ".", "."],
    [".", ".", ".", "#", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", "#", ".", "."],
    [".", ".", ".", ".", ".", "#", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
]

# Starting positions: (row, column)
starts = {
    "A": (0, 0),
    "B": (7, 0),
}

# Destination positions: (row, column)
goals = {
    "A": (7, 7),
    "B": (0, 7),
}


def display_grid():
    print("\nGrid Environment\n")

    for r in range(ROWS):
        for c in range(COLS):
            position = (r, c)

            if position in starts.values():
                agent = next(
                    name for name, pos in starts.items()
                    if pos == position
                )
                print(agent, end=" ")
            elif position in goals.values():
                agent = next(
                    name for name, pos in goals.items()
                    if pos == position
                )
                print(agent.lower(), end=" ")
            else:
                print(grid[r][c], end=" ")

        print()


if __name__ == "__main__":
    display_grid()
