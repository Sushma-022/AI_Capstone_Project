
from grid import ROWS, COLS, grid


# Each moving obstacle follows a predefined row of cells.
MOVING_OBSTACLE_ROUTES = {
    "M1": [(0, 2), (0, 3), (0, 4), (0, 5)],
    "M2": [(6, 2), (6, 3), (6, 4), (6, 5)],
}


def validate_routes():
    """Check that moving obstacle routes use valid, free grid cells."""
    for obstacle, route in MOVING_OBSTACLE_ROUTES.items():
        if not route:
            raise ValueError(f"{obstacle} must have a non-empty route.")

        for row, col in route:
            if not (0 <= row < ROWS and 0 <= col < COLS):
                raise ValueError(
                    f"{obstacle} has an out-of-bounds position: {(row, col)}"
                )

            if grid[row][col] == "#":
                raise ValueError(
                    f"{obstacle} route contains a static obstacle: {(row, col)}"
                )


def position_on_route(route, time):
    """
    Return an obstacle's position at a given time.
    The obstacle moves forward, then backward repeatedly.
    """
    if time < 0:
        raise ValueError("Time cannot be negative.")

    if len(route) == 1:
        return route[0]

    period = 2 * len(route) - 2
    step = time % period

    if step >= len(route):
        step = period - step

    return route[step]


def get_moving_obstacle_positions(time):
    """Return each moving obstacle's position at the requested time."""
    return {
        obstacle: position_on_route(route, time)
        for obstacle, route in MOVING_OBSTACLE_ROUTES.items()
    }


if __name__ == "__main__":
    validate_routes()

    for time in range(10):
        positions = get_moving_obstacle_positions(time)
        print(f"Time {time}: {positions}")

    print("\nSUCCESS: Moving obstacle routes are valid.")
