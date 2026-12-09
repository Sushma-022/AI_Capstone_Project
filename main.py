
import json

from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from grid import ROWS, COLS, grid, starts, goals
from multi_agent import plan_agent
from conflict_detection import detect_conflicts
from moving_obstacles import (
    MOVING_OBSTACLE_ROUTES,
    get_moving_obstacle_positions,
    validate_routes,
)

app = FastAPI(title="Multi-Agent Path Planning API")
validate_routes()


def parse_position(value: str, name: str):
    try:
        parts = value.split(",")

        if len(parts) != 2:
            raise ValueError

        row, col = map(int, parts)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"{name} must be in row,column format, e.g. 2,3",
        )

    if not (0 <= row < ROWS and 0 <= col < COLS):
        raise HTTPException(
            status_code=400,
            detail=f"{name} is outside the grid.",
        )

    return (row, col)


def build_grid(static_obstacles=None):
    """Build a grid with the requested static-obstacle positions."""
    new_grid = [row[:] for row in grid]

    if static_obstacles is None:
        return new_grid

    # Clear the original static-obstacle cells first.
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] == "#":
                new_grid[r][c] = "."

    for row, col in static_obstacles:
        new_grid[row][col] = "#"

    return new_grid


@app.get("/api/plan")
def get_plan(
    start_A: str = Query(default="0,0"),
    goal_A: str = Query(default="7,7"),
    start_B: str = Query(default="7,0"),
    goal_B: str = Query(default="0,7"),
    static_obstacles: str = Query(default=""),
):
    requested_starts = {
        "A": parse_position(start_A, "Agent A start"),
        "B": parse_position(start_B, "Agent B start"),
    }

    requested_goals = {
        "A": parse_position(goal_A, "Agent A goal"),
        "B": parse_position(goal_B, "Agent B goal"),
    }

    # No parameter means use the original obstacle layout.
    if static_obstacles.strip():
        try:
            raw_obstacles = json.loads(static_obstacles)

            if not isinstance(raw_obstacles, list):
                raise ValueError

            parsed_obstacles = []

            for item in raw_obstacles:
                if (
                    not isinstance(item, list)
                    or len(item) != 2
                    or any(type(value) is not int for value in item)
                ):
                    raise ValueError

                row, col = item

                if not (0 <= row < ROWS and 0 <= col < COLS):
                    raise ValueError

                parsed_obstacles.append((row, col))

            if len(set(parsed_obstacles)) != len(parsed_obstacles):
                raise ValueError

            requested_obstacles = parsed_obstacles

        except (ValueError, TypeError, json.JSONDecodeError):
            raise HTTPException(
                status_code=400,
                detail="static_obstacles must be a JSON list of [row, column] pairs.",
            )
    else:
        requested_obstacles = [
            (r, c)
            for r in range(ROWS)
            for c in range(COLS)
            if grid[r][c] == "#"
        ]

    if len(requested_obstacles) != 5:
        raise HTTPException(
            status_code=400,
            detail="Exactly five static obstacles are required.",
        )

    occupied_by_agents = (
        set(requested_starts.values())
        | set(requested_goals.values())
    )

    if len(requested_starts.values()) != len(set(requested_starts.values())):
        raise HTTPException(
            status_code=400,
            detail="Agents A and B cannot share a starting cell.",
        )

    if len(requested_goals.values()) != len(set(requested_goals.values())):
        raise HTTPException(
            status_code=400,
            detail="Agents A and B cannot share a goal cell.",
        )

    for position in requested_obstacles:
        if position in occupied_by_agents:
            raise HTTPException(
                status_code=400,
                detail=f"Static obstacle at {position} overlaps an agent start or goal.",
            )

    moving_route_cells = {
        position
        for route in MOVING_OBSTACLE_ROUTES.values()
        for position in route
    }

    for position in requested_obstacles:
        if position in moving_route_cells:
            raise HTTPException(
                status_code=400,
                detail=f"Static obstacle at {position} overlaps a moving-obstacle route.",
            )

    requested_grid = build_grid(requested_obstacles)

    paths = {}

    for agent in sorted(requested_starts):
        path = plan_agent(
            requested_starts[agent],
            requested_goals[agent],
            paths,
            obstacle_grid=requested_grid,
        )

        if path is None:
            return {
                "success": False,
                "message": f"Could not find a safe route for Agent {agent}.",
            }

        paths[agent] = path

    conflicts = detect_conflicts(paths)

    if conflicts:
        return {
            "success": False,
            "message": "The planner produced conflicting routes.",
            "conflict_count": len(conflicts),
            "conflicts": conflicts,
        }

    agents = {
        agent: {
            "start": list(requested_starts[agent]),
            "goal": list(requested_goals[agent]),
            "path": [list(position) for position in path],
            "moves": len(path) - 1,
        }
        for agent, path in paths.items()
    }

    obstacle_positions = get_moving_obstacle_positions(0)

    moving_obstacles = {
        name: {
            "route": [list(position) for position in route],
            "position": list(obstacle_positions[name]),
        }
        for name, route in MOVING_OBSTACLE_ROUTES.items()
    }

    return {
        "success": True,
        "grid": requested_grid,
        "rows": ROWS,
        "cols": COLS,
        "agents": agents,
        "static_obstacles": [
            list(position) for position in requested_obstacles
        ],
        "moving_obstacles": moving_obstacles,
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
    }


@app.get("/")
def home():
    return FileResponse("static/index.html")


app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static",
)
