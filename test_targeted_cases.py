
from conflict_detection import detect_conflicts
from multi_agent import plan_agent


def test_same_cell_vertex_conflict():
    paths = {
        "A": [(0, 0), (0, 1)],
        "B": [(1, 1), (0, 1)]
    }

    conflicts = detect_conflicts(paths)
    assert any(c["type"] == "vertex" for c in conflicts)

    print("PASS: Same-cell vertex conflict detected")


def test_edge_swap_conflict():
    paths = {
        "A": [(0, 0), (0, 1)],
        "B": [(0, 1), (0, 0)]
    }

    conflicts = detect_conflicts(paths)
    assert any(c["type"] == "edge" for c in conflicts)

    print("PASS: Edge-swap conflict detected")


def test_agents_start_in_same_cell():
    paths = {
        "A": [(2, 2), (2, 3)],
        "B": [(2, 2), (3, 2)]
    }

    conflicts = detect_conflicts(paths)
    assert any(
        c["type"] == "vertex" and c["time"] == 0
        for c in conflicts
    )

    print("PASS: Shared starting cell detected")


def test_agent_crosses_vacated_start_cell():
    # B starts at (0, 0), leaves it, and A enters it later.
    paths = {
        "A": [(1, 0), (0, 0), (0, 1)],
        "B": [(0, 0), (1, 0), (1, 1)]
    }

    conflicts = detect_conflicts(paths)

    # At time 1, A and B would both occupy (0, 0) and (1, 0)
    # in swapped positions. The edge swap should be detected.
    assert any(c["type"] == "edge" for c in conflicts)

    print("PASS: Crossing conflict detected")


def test_empty_path_rejected():
    try:
        detect_conflicts({
            "A": [(0, 0)],
            "B": []
        })
    except ValueError:
        print("PASS: Empty path rejected")
    else:
        raise AssertionError("Empty path should raise ValueError")


def test_planner_rejects_blocked_goal():
    from grid import grid, starts

    start = starts["A"]
    blocked_goal = (1, 3)  # Obstacle in the current grid.

    result = plan_agent(start, blocked_goal, {})
    assert result is None

    print("PASS: Blocked goal cannot be reached")


if __name__ == "__main__":
    test_same_cell_vertex_conflict()
    test_edge_swap_conflict()
    test_agents_start_in_same_cell()
    test_agent_crosses_vacated_start_cell()
    test_empty_path_rejected()
    test_planner_rejects_blocked_goal()

    print("\nAll targeted tests passed!")
