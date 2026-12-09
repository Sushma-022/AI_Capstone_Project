
import heapq

from grid import ROWS, COLS, grid


def heuristic(position, goal):
    """Estimate the distance to the goal."""
    row1, col1 = position
    row2, col2 = goal

    return abs(row1 - row2) + abs(col1 - col2)


def get_neighbors(position):
    """Return valid neighboring cells."""
    row, col = position

    directions = [
        (-1, 0),  # Up
        (1, 0),   # Down
        (0, -1),  # Left
        (0, 1),   # Right
    ]

    neighbors = []

    for dr, dc in directions:
        new_row = row + dr
        new_col = col + dc

        if 0 <= new_row < ROWS and 0 <= new_col < COLS:
            if grid[new_row][new_col] != "#":
                neighbors.append((new_row, new_col))

    return neighbors


def reconstruct_path(came_from, current):
    """Rebuild the path from start to goal."""
    path = [current]

    while current in came_from:
        current = came_from[current]
        path.append(current)

    path.reverse()
    return path


def astar(start, goal):
    """Find a shortest path using A*."""
    priority_queue = []
    heapq.heappush(priority_queue, (heuristic(start, goal), start))

    came_from = {}
    cost_so_far = {start: 0}

    while priority_queue:
        _, current = heapq.heappop(priority_queue)

        if current == goal:
            return reconstruct_path(came_from, current)

        for neighbor in get_neighbors(current):
            new_cost = cost_so_far[current] + 1

            if (
                neighbor not in cost_so_far
                or new_cost < cost_so_far[neighbor]
            ):
                cost_so_far[neighbor] = new_cost
                priority = new_cost + heuristic(neighbor, goal)

                heapq.heappush(
                    priority_queue,
                    (priority, neighbor)
                )

                came_from[neighbor] = current

    return None


if __name__ == "__main__":
    start = (0, 0)
    goal = (7, 7)

    path = astar(start, goal)

    if path is None:
        print("No path found.")
    else:
        print("Start:", start)
        print("Goal:", goal)
        print("Path:", path)
        print("Number of moves:", len(path) - 1)
