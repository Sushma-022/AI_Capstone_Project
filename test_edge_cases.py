
from grid import grid, starts, goals, ROWS, COLS
from astar import astar
from conflict_detection import detect_conflicts
from multi_agent import plan_all_agents


def test_astar_route():
    path = astar(starts["A"], goals["A"])

    assert path is not None, "A* should find a route"
    assert path[0] == starts["A"]
    assert path[-1] == goals["A"]

    for row, col in path:
        assert grid[row][col] != "#", "Route crosses an obstacle"

    for first, second in zip(path, path[1:]):
        distance = (
            abs(first[0] - second[0])
            + abs(first[1] - second[1])
        )
        assert distance == 1, "Invalid movement"

    print("PASS: A* route is valid")


def test_blocked_destination():
    # Temporarily block every neighbor of the destination.
    goal = (0, 0)
    original_grid = [row[:] for row in grid]

    try:
        for row in range(ROWS):
            for col in range(COLS):
                grid[row][col] = "#"

        grid[goal[0]][goal[1]] = "."
        grid[0][1] = "."
        grid[1][0] = "."

        # The destination is surrounded by obstacles.
        grid[0][1] = "#"
        grid[1][0] = "#"

        path = astar((7, 7), goal)

        assert path is None, "A* should report no route"
        print("PASS: Unreachable destination handled")
    finally:
        grid[:] = [row[:] for row in original_grid]


def test_vertex_conflict():
    paths = {
        "A": [(0, 0), (0, 1)],
        "B": [(1, 1), (0, 1)]
    }

    conflicts = detect_conflicts(paths)

    assert any(c["type"] == "vertex" for c in conflicts)
    print("PASS: Vertex conflict detected")


def test_edge_conflict():
    paths = {
        "A": [(0, 0), (0, 1)],
        "B": [(0, 1), (0, 0)]
    }

    conflicts = detect_conflicts(paths)

    assert any(c["type"] == "edge" for c in conflicts)
    print("PASS: Edge conflict detected")


def test_multi_agent_plan():
    paths = plan_all_agents()

    assert paths is not None, "Planner should find routes"
    assert set(paths.keys()) == set(starts.keys())

    conflicts = detect_conflicts(paths)
    assert not conflicts, f"Unexpected conflicts: {conflicts}"

    print("PASS: Multi-agent plan is conflict-free")


if __name__ == "__main__":
    test_astar_route()
    test_blocked_destination()
    test_vertex_conflict()
    test_edge_conflict()
    test_multi_agent_plan()

    print("\nAll edge-case tests passed!")
