
from grid import grid, starts, goals
from astar import astar


def verify_path(path, start, goal):
    if path is None:
        return False

    if path[0] != start or path[-1] != goal:
        return False

    for row, col in path:
        if grid[row][col] == "#":
            return False

    for i in range(1, len(path)):
        previous = path[i - 1]
        current = path[i]

        distance = (
            abs(previous[0] - current[0])
            + abs(previous[1] - current[1])
        )

        if distance != 1:
            return False

    return True


if __name__ == "__main__":
    start = starts["A"]
    goal = goals["A"]

    path = astar(start, goal)

    print("Route:", path)
    print("Valid route:", verify_path(path, start, goal))
    print("Number of moves:", len(path) - 1 if path else "No path")
