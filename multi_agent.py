
import heapq
from math import lcm

from grid import ROWS, COLS, grid, starts, goals
from conflict_detection import detect_conflicts, position_at
from moving_obstacles import (
    MOVING_OBSTACLE_ROUTES,
    get_moving_obstacle_positions,
)


def heuristic(position, goal):
    return (
        abs(position[0] - goal[0])
        + abs(position[1] - goal[1])
    )


def get_neighbors(position, obstacle_grid=None):
    """Return valid moves, including waiting, for the supplied grid."""
    if obstacle_grid is None:
        obstacle_grid = grid

    row, col = position
    directions = [
        (0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)
    ]

    neighbors = []

    for dr, dc in directions:
        nr, nc = row + dr, col + dc

        if (
            0 <= nr < ROWS
            and 0 <= nc < COLS
            and obstacle_grid[nr][nc] != "#"
        ):
            neighbors.append((nr, nc))

    return neighbors


def blocked_by_moving_obstacle(position, time):
    obstacle_positions = get_moving_obstacle_positions(time)
    return position in obstacle_positions.values()


def conflicts_with_moving_obstacle(current, next_position, time):
    obstacles_now = get_moving_obstacle_positions(time)
    obstacles_next = get_moving_obstacle_positions(time + 1)

    for name in MOVING_OBSTACLE_ROUTES:
        obstacle_now = obstacles_now[name]
        obstacle_next = obstacles_next[name]

        if next_position == obstacle_next:
            return True

        if (
            current == obstacle_next
            and next_position == obstacle_now
            and current != next_position
        ):
            return True

    return False


def conflicts_with_planned_agents(
    current, next_position, time, planned_paths
):
    for path in planned_paths.values():
        other_now = position_at(path, time)
        other_next = position_at(path, time + 1)

        if next_position == other_next:
            return True

        if (
            current == other_next
            and next_position == other_now
            and current != next_position
        ):
            return True

    return False


def moving_obstacle_cycle_length():
    periods = [
        1 if len(route) <= 1 else 2 * len(route) - 2
        for route in MOVING_OBSTACLE_ROUTES.values()
    ]
    return lcm(*periods) if periods else 1


def goal_is_safe(goal, time, planned_paths):
    for path in planned_paths.values():
        last_time = len(path) - 1

        for future_time in range(time, last_time + 1):
            if position_at(path, future_time) == goal:
                return False

        if path[-1] == goal:
            return False

    cycle_length = moving_obstacle_cycle_length()

    for future_time in range(time, time + cycle_length):
        if blocked_by_moving_obstacle(goal, future_time):
            return False

    return True


def plan_agent(
    start,
    goal,
    planned_paths,
    max_time=256,
    obstacle_grid=None,
):
    """Plan a safe route using the supplied static-obstacle layout."""
    if obstacle_grid is None:
        obstacle_grid = grid

    for row, col in (start, goal):
        if not (0 <= row < ROWS and 0 <= col < COLS):
            return None

        if obstacle_grid[row][col] == "#":
            return None

    if blocked_by_moving_obstacle(start, 0):
        return None

    for path in planned_paths.values():
        if position_at(path, 0) == start:
            return None

    start_state = (start, 0)
    queue = [(heuristic(start, goal), 0, start)]
    came_from = {}
    visited = {start_state}

    while queue:
        _, time, current = heapq.heappop(queue)
        current_state = (current, time)

        if current == goal and goal_is_safe(
            goal, time, planned_paths
        ):
            path = []
            state = current_state

            while True:
                path.append(state[0])
                if state not in came_from:
                    break
                state = came_from[state]

            path.reverse()
            return path

        if time >= max_time:
            continue

        for neighbor in get_neighbors(current, obstacle_grid):
            next_time = time + 1
            next_state = (neighbor, next_time)

            if next_state in visited:
                continue

            if blocked_by_moving_obstacle(neighbor, next_time):
                continue

            if conflicts_with_moving_obstacle(
                current, neighbor, time
            ):
                continue

            if conflicts_with_planned_agents(
                current, neighbor, time, planned_paths
            ):
                continue

            visited.add(next_state)
            came_from[next_state] = current_state

            priority = next_time + heuristic(neighbor, goal)
            heapq.heappush(
                queue, (priority, next_time, neighbor)
            )

    return None


def plan_all_agents(obstacle_grid=None):
    """Plan and validate all agents against a supplied grid."""
    if obstacle_grid is None:
        obstacle_grid = grid

    planned_paths = {}

    for agent in sorted(starts):
        if agent not in goals:
            print(f"Missing goal for Agent {agent}.")
            return None

        start = starts[agent]
        goal = goals[agent]

        for row, col in (start, goal):
            if not (0 <= row < ROWS and 0 <= col < COLS):
                print(f"Invalid position for Agent {agent}.")
                return None

            if obstacle_grid[row][col] == "#":
                print(
                    f"Position blocked by a static obstacle "
                    f"for Agent {agent}."
                )
                return None

        path = plan_agent(
            start,
            goal,
            planned_paths,
            obstacle_grid=obstacle_grid,
        )

        if path is None:
            print(f"Could not find a safe route for Agent {agent}.")
            return None

        planned_paths[agent] = path

    if detect_conflicts(planned_paths):
        print("Agent-to-agent conflicts detected.")
        return None

    for agent, path in planned_paths.items():
        for time, position in enumerate(path):
            if blocked_by_moving_obstacle(position, time):
                print(
                    f"Moving-obstacle conflict for Agent {agent} "
                    f"at time {time}, position {position}."
                )
                return None

            if time > 0 and conflicts_with_moving_obstacle(
                path[time - 1], position, time - 1
            ):
                print(
                    f"Moving-obstacle edge conflict for Agent {agent} "
                    f"at time {time}."
                )
                return None

        cycle_length = moving_obstacle_cycle_length()

        for time in range(len(path), len(path) + cycle_length):
            if blocked_by_moving_obstacle(path[-1], time):
                print(
                    f"Agent {agent}'s goal is unsafe at time {time}."
                )
                return None

    return planned_paths


if __name__ == "__main__":
    paths = plan_all_agents()

    if paths is None:
        print("\nCould not find a valid plan for all agents.")
    else:
        print("\nMULTI-AGENT PATH PLANNING RESULTS\n")

        for agent, path in paths.items():
            print(f"Agent {agent}")
            print("Route:", path)
            print("Moves:", len(path) - 1)
            print()

        conflicts = detect_conflicts(paths)
        print("Detected agent-to-agent conflicts:", len(conflicts))

        if not conflicts:
            print("SUCCESS: Planned routes passed the agent conflict check.")
            print("Moving-obstacle checks also passed.")
