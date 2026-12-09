
def position_at(path, time):
    """Return the position occupied at a given time."""
    if not path:
        raise ValueError("Every agent must have a non-empty path.")

    if time < len(path):
        return path[time]

    # Agents remain at their final positions after finishing.
    return path[-1]


def detect_conflicts(paths):
    """
    Detect vertex conflicts and opposite-direction edge conflicts.

    A vertex conflict occurs when two agents occupy the same cell
    at the same time.

    An edge conflict occurs when two agents swap cells in one step.

    Agents remain at their final positions after their paths end.
    """
    for agent, path in paths.items():
        if not path:
            raise ValueError(
                f"Agent {agent} must have a non-empty path."
            )

    agents = list(paths.keys())
    conflicts = []

    if len(agents) < 2:
        return conflicts

    max_length = max(len(path) for path in paths.values())

    # Check occupied cells at every relevant time.
    for time in range(max_length):
        for i in range(len(agents)):
            for j in range(i + 1, len(agents)):
                a = agents[i]
                b = agents[j]

                pos_a = position_at(paths[a], time)
                pos_b = position_at(paths[b], time)

                if pos_a == pos_b:
                    conflicts.append({
                        "type": "vertex",
                        "time": time,
                        "agents": (a, b),
                        "position": pos_a
                    })

        # Check movement conflicts between consecutive time steps.
        if time + 1 < max_length:
            for i in range(len(agents)):
                for j in range(i + 1, len(agents)):
                    a = agents[i]
                    b = agents[j]

                    a_now = position_at(paths[a], time)
                    a_next = position_at(paths[a], time + 1)
                    b_now = position_at(paths[b], time)
                    b_next = position_at(paths[b], time + 1)

                    if (
                        a_now == b_next
                        and b_now == a_next
                        and a_now != a_next
                    ):
                        conflicts.append({
                            "type": "edge",
                            "time": time,
                            "agents": (a, b),
                            "edge": (a_now, a_next)
                        })

    return conflicts


if __name__ == "__main__":
    vertex_test = {
        "A": [(0, 0), (0, 1), (0, 2)],
        "B": [(1, 1), (0, 1), (0, 0)]
    }

    edge_test = {
        "A": [(0, 0), (0, 1)],
        "B": [(0, 1), (0, 0)]
    }

    goal_test = {
        "A": [(0, 0), (0, 1)],
        "B": [(1, 1), (1, 0), (0, 1)]
    }

    print("Vertex test:", detect_conflicts(vertex_test))
    print("Edge test:", detect_conflicts(edge_test))
    print("Goal occupancy test:", detect_conflicts(goal_test))
