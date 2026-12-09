
from moving_obstacles import (
    MOVING_OBSTACLE_ROUTES,
    get_moving_obstacle_positions,
    position_on_route,
)
from multi_agent import (
    blocked_by_moving_obstacle,
    conflicts_with_moving_obstacle,
)


def test_obstacle_moves_forward():
    assert position_on_route(
        MOVING_OBSTACLE_ROUTES["M1"], 0
    ) == (0, 2)

    assert position_on_route(
        MOVING_OBSTACLE_ROUTES["M1"], 3
    ) == (0, 5)


def test_obstacle_moves_backward():
    assert position_on_route(
        MOVING_OBSTACLE_ROUTES["M1"], 4
    ) == (0, 4)

    assert position_on_route(
        MOVING_OBSTACLE_ROUTES["M1"], 6
    ) == (0, 2)


def test_occupied_cell_detection():
    positions = get_moving_obstacle_positions(0)

    for position in positions.values():
        assert blocked_by_moving_obstacle(position, 0)


def test_edge_swap_detection():
    # M1 moves from (0, 2) to (0, 3) between times 0 and 1.
    assert conflicts_with_moving_obstacle(
        (0, 3), (0, 2), 0
    )


def test_safe_move():
    # A move far from both moving obstacles should be allowed.
    assert not conflicts_with_moving_obstacle(
        (7, 0), (7, 1), 0
    )


if __name__ == "__main__":
    tests = [
        test_obstacle_moves_forward,
        test_obstacle_moves_backward,
        test_occupied_cell_detection,
        test_edge_swap_detection,
        test_safe_move,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("\nALL MOVING-OBSTACLE TESTS PASSED!")
