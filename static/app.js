
const gridElement = document.getElementById("grid");
const messageElement = document.getElementById("message");
const instructionElement = document.getElementById("selection-instruction");

const planButton = document.getElementById("plan-btn");
const playButton = document.getElementById("play-btn");
const resetButton = document.getElementById("reset-btn");

const agentSelect = document.getElementById("agent-select");
const positionSelect = document.getElementById("position-select");

const DEFAULT_OBSTACLES = [
    [1, 3],
    [2, 3],
    [3, 3],
    [4, 5],
    [5, 5]
];

let planningData = null;
let animationTimer = null;
let currentStep = 0;
let isPlaying = false;
let isLoading = false;

let selectedAgent = "A";
let selectedPosition = "start";

// A selected black obstacle will be moved on the next free-cell click.
let selectedObstacle = null;

let staticObstacles = DEFAULT_OBSTACLES.map(position => [...position]);

let positions = {
    A: { start: [0, 0], goal: [7, 7] },
    B: { start: [7, 0], goal: [0, 7] }
};

function sameCell(first, second) {
    return first[0] === second[0] && first[1] === second[1];
}

function isStaticObstacle(position) {
    return staticObstacles.some(obstacle => sameCell(obstacle, position));
}

function updateInstruction() {
    if (selectedObstacle) {
        instructionElement.textContent =
            `Moving obstacle at (${selectedObstacle.join(", ")}): click a free cell to relocate it.`;
    } else {
        instructionElement.textContent =
            `Select Agent ${selectedAgent}'s ${selectedPosition}, then click a free grid cell. To move a black obstacle, click it first.`;
    }
}

agentSelect.addEventListener("change", () => {
    selectedAgent = agentSelect.value;
    selectedObstacle = null;
    updateInstruction();
    renderGrid();
});

positionSelect.addEventListener("change", () => {
    selectedPosition = positionSelect.value;
    selectedObstacle = null;
    updateInstruction();
    renderGrid();
});

async function loadPlan() {
    if (isLoading) return;

    stopAnimation();
    isLoading = true;

    planButton.disabled = true;
    playButton.disabled = true;
    resetButton.disabled = true;

    messageElement.textContent = "Planning routes...";

    const params = new URLSearchParams({
        start_A: positions.A.start.join(","),
        goal_A: positions.A.goal.join(","),
        start_B: positions.B.start.join(","),
        goal_B: positions.B.goal.join(","),
        static_obstacles: JSON.stringify(staticObstacles)
    });

    try {
        const response = await fetch(`/api/plan?${params.toString()}`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Invalid position selection.");
        }

        if (!data.success) {
            throw new Error(data.message || "Could not find safe routes.");
        }

        planningData = data;
        currentStep = 0;
        selectedObstacle = null;

        for (const agent of ["A", "B"]) {
            positions[agent].start = [...data.agents[agent].start];
            positions[agent].goal = [...data.agents[agent].goal];
        }

        if (Array.isArray(data.static_obstacles)) {
            staticObstacles = data.static_obstacles.map(
                position => [...position]
            );
        }

        renderGrid();
        updateSummary();
        renderAgentDetails();
        updateInstruction();

        messageElement.textContent =
            "Safe routes generated! Press Play to animate agents and moving obstacles.";

        playButton.disabled = false;
        resetButton.disabled = false;
    } catch (error) {
        console.error("Planning API error:", error);
        messageElement.textContent = `Planning failed: ${error.message}`;
        document.getElementById("planning-status").textContent = "Error";

        renderGrid();
        updateSummary();
        renderAgentDetails();
    } finally {
        isLoading = false;
        planButton.disabled = false;
    }
}

function getAgentAt(position, step) {
    if (!planningData) return null;

    for (const [agent, details] of Object.entries(planningData.agents)) {
        const index = Math.min(step, details.path.length - 1);

        if (sameCell(details.path[index], position)) {
            return agent;
        }
    }

    return null;
}

function getMovingObstaclePosition(route, time) {
    if (!route || route.length === 0) return null;
    if (route.length === 1) return route[0];

    const period = 2 * route.length - 2;
    let step = time % period;

    if (step >= route.length) {
        step = period - step;
    }

    return route[step];
}

function getMovingObstacleAt(position, time) {
    if (!planningData?.moving_obstacles) return null;

    for (const [name, obstacle] of Object.entries(
        planningData.moving_obstacles
    )) {
        const obstaclePosition = getMovingObstaclePosition(
            obstacle.route,
            time
        );

        if (obstaclePosition && sameCell(obstaclePosition, position)) {
            return name;
        }
    }

    return null;
}

function isMovingObstacleRouteCell(position) {
    if (!planningData?.moving_obstacles) return false;

    return Object.values(planningData.moving_obstacles).some(obstacle =>
        obstacle.route.some(routePosition => sameCell(routePosition, position))
    );
}

function renderGrid() {
    const currentGrid = planningData?.grid;
    const rows = planningData?.rows ?? 8;
    const cols = planningData?.cols ?? 8;

    gridElement.innerHTML = "";
    gridElement.style.gridTemplateColumns =
        `repeat(${cols}, minmax(0, 1fr))`;

    for (let row = 0; row < rows; row++) {
        for (let col = 0; col < cols; col++) {
            const position = [row, col];
            const cell = document.createElement("div");

            cell.classList.add("cell");
            cell.tabIndex = 0;

            const isObstacle = isStaticObstacle(position);

            if (isObstacle) {
                cell.classList.add("obstacle");
                cell.textContent = "■";
                cell.title =
                    `Static obstacle at (${row}, ${col}). Click to select and relocate.`;

                cell.setAttribute(
                    "aria-label",
                    `Static obstacle at ${row}, ${col}. Click to move it.`
                );

                if (
                    selectedObstacle &&
                    sameCell(selectedObstacle, position)
                ) {
                    cell.classList.add("selected-obstacle");
                    cell.textContent = "↗";
                }

                cell.addEventListener("click", () => {
                    selectObstacle(row, col);
                });

                cell.addEventListener("keydown", event => {
                    if (event.key === "Enter" || event.key === " ") {
                        event.preventDefault();
                        selectObstacle(row, col);
                    }
                });
            } else {
                // Draw the planned paths.
                const routeAgents = planningData?.agents ?? {};

                for (const [agent, details] of Object.entries(routeAgents)) {
                    if (
                        details.path.some(pathPosition =>
                            sameCell(pathPosition, position)
                        )
                    ) {
                        cell.classList.add(
                            agent === "A" ? "path-a" : "path-b"
                        );
                    }
                }

                for (const agent of ["A", "B"]) {
                    if (sameCell(positions[agent].start, position)) {
                        cell.classList.add("start");
                    }

                    if (sameCell(positions[agent].goal, position)) {
                        cell.classList.add("goal");
                    }
                }

                const movingObstacle = getMovingObstacleAt(
                    position,
                    currentStep
                );

                const occupyingAgent = getAgentAt(position, currentStep);

                if (movingObstacle) {
                    const marker = document.createElement("span");
                    marker.classList.add("moving-obstacle");
                    marker.textContent = movingObstacle;
                    marker.title = `${movingObstacle} — moving obstacle`;
                    cell.appendChild(marker);
                } else if (occupyingAgent) {
                    const robot = document.createElement("span");
                    robot.classList.add(
                        occupyingAgent === "A" ? "agent-a" : "agent-b"
                    );
                    robot.textContent = occupyingAgent;
                    cell.appendChild(robot);
                } else {
                    const labels = [];

                    for (const agent of ["A", "B"]) {
                        if (sameCell(positions[agent].start, position)) {
                            labels.push(`${agent} start`);
                        }

                        if (sameCell(positions[agent].goal, position)) {
                            labels.push(`${agent} goal`);
                        }
                    }

                    if (labels.length) {
                        cell.textContent = labels.join(" / ");
                    }
                }

                cell.title =
                    `Row ${row}, Column ${col}. Click to set ${selectedPosition} for Agent ${selectedAgent}.`;

                cell.setAttribute(
                    "aria-label",
                    `Row ${row}, column ${col}; click to set ${selectedPosition} for Agent ${selectedAgent}`
                );

                cell.addEventListener("click", () => {
                    selectCell(row, col);
                });

                cell.addEventListener("keydown", event => {
                    if (event.key === "Enter" || event.key === " ") {
                        event.preventDefault();
                        selectCell(row, col);
                    }
                });
            }

            gridElement.appendChild(cell);
        }
    }
}

function selectObstacle(row, col) {
    stopAnimation();

    selectedObstacle = [row, col];
    currentStep = 0;

    renderGrid();
    updateInstruction();

    messageElement.textContent =
        `Obstacle selected at (${row}, ${col}). Now click a free cell to move it.`;
}

function selectCell(row, col) {
    const newPosition = [row, col];

    // If an obstacle is selected, this click relocates that obstacle.
    if (selectedObstacle) {
        if (isStaticObstacle(newPosition)) {
            messageElement.textContent =
                "That cell already contains a static obstacle. Choose a free cell.";
            return;
        }

        for (const agent of ["A", "B"]) {
            if (
                sameCell(newPosition, positions[agent].start) ||
                sameCell(newPosition, positions[agent].goal)
            ) {
                messageElement.textContent =
                    `That cell belongs to Agent ${agent}'s start or goal. Choose another cell.`;
                return;
            }
        }

        if (isMovingObstacleRouteCell(newPosition)) {
            messageElement.textContent =
                "That cell is part of a moving obstacle's route. Choose another cell.";
            return;
        }

        stopAnimation();

        const oldPosition = [...selectedObstacle];

        staticObstacles = staticObstacles.map(obstacle =>
            sameCell(obstacle, oldPosition)
                ? [...newPosition]
                : obstacle
        );

        selectedObstacle = null;
        currentStep = 0;
        planningData = null;

        renderGrid();
        updateSummary();
        renderAgentDetails();
        updateInstruction();

        playButton.disabled = true;
        resetButton.disabled = true;

        messageElement.textContent =
            `Static obstacle moved from (${oldPosition.join(", ")}) to (${row}, ${col}). Click Generate Routes to replan.`;

        return;
    }

    if (isStaticObstacle(newPosition)) {
        messageElement.textContent =
            "That cell contains a static obstacle. Click the obstacle first if you want to move it.";
        return;
    }

    if (isMovingObstacleRouteCell(newPosition)) {
        messageElement.textContent =
            "That cell belongs to a moving obstacle's route. Choose another cell.";
        return;
    }

    const otherAgent = selectedAgent === "A" ? "B" : "A";

    if (
        sameCell(newPosition, positions[otherAgent].start) ||
        sameCell(newPosition, positions[otherAgent].goal)
    ) {
        messageElement.textContent =
            `That cell is already assigned to Agent ${otherAgent}. Choose another cell.`;
        return;
    }

    const otherPositionType =
        selectedPosition === "start" ? "goal" : "start";

    if (sameCell(newPosition, positions[selectedAgent][otherPositionType])) {
        messageElement.textContent =
            "An agent's start and goal must be different cells. Choose another cell.";
        return;
    }

    stopAnimation();

    positions[selectedAgent][selectedPosition] = newPosition;
    currentStep = 0;
    planningData = null;

    renderGrid();
    updateSummary();
    renderAgentDetails();

    playButton.disabled = true;
    resetButton.disabled = true;

    messageElement.textContent =
        `Agent ${selectedAgent}'s ${selectedPosition} set to (${row}, ${col}). Generate Routes to plan again.`;

    updateInstruction();
}

function updateSummary() {
    if (!planningData) {
        document.getElementById("conflict-count").textContent = "—";
        document.getElementById("total-moves").textContent = "—";
        document.getElementById("planning-status").textContent =
            "Awaiting routes";
        return;
    }

    const agents = Object.values(planningData.agents);

    document.getElementById("agent-count").textContent = agents.length;
    document.getElementById("total-moves").textContent =
        agents.reduce((total, agent) => total + agent.moves, 0);
    document.getElementById("conflict-count").textContent =
        planningData.conflict_count;
    document.getElementById("planning-status").textContent =
        planningData.conflict_count === 0
            ? "Routes generated"
            : "Conflicts found";
}

function renderAgentDetails() {
    const container = document.getElementById("agent-details");
    container.innerHTML = "";

    for (const agent of ["A", "B"]) {
        const card = document.createElement("div");
        card.classList.add("agent-card");

        const heading = document.createElement("h3");
        heading.classList.add(
            agent === "A" ? "agent-a-text" : "agent-b-text"
        );
        heading.textContent = `Agent ${agent}`;

        const start = document.createElement("p");
        start.textContent =
            `Start: (${positions[agent].start.join(", ")})`;

        const goal = document.createElement("p");
        goal.textContent =
            `Goal: (${positions[agent].goal.join(", ")})`;

        card.append(heading, start, goal);

        if (planningData?.agents?.[agent]) {
            const moves = document.createElement("p");
            moves.textContent =
                `Moves: ${planningData.agents[agent].moves}`;
            card.appendChild(moves);
        } else {
            const status = document.createElement("p");
            status.textContent = "Route pending";
            card.appendChild(status);
        }

        container.appendChild(card);
    }
}

function playAnimation() {
    if (!planningData || isPlaying) return;

    const maxSteps = Math.max(
        ...Object.values(planningData.agents).map(
            agent => agent.path.length
        )
    );

    if (currentStep >= maxSteps - 1) {
        currentStep = 0;
        renderGrid();
    }

    isPlaying = true;
    playButton.textContent = "❚❚ Pause";

    animationTimer = setInterval(() => {
        if (currentStep >= maxSteps - 1) {
            stopAnimation();
            messageElement.textContent =
                "Animation complete! Press Play to replay.";
            return;
        }

        currentStep++;
        renderGrid();

        messageElement.textContent =
            `Simulation step: ${currentStep}`;
    }, 500);
}

function stopAnimation() {
    if (animationTimer !== null) {
        clearInterval(animationTimer);
        animationTimer = null;
    }

    isPlaying = false;
    playButton.textContent = "▶ Play";
}

function resetAnimation() {
    stopAnimation();
    currentStep = 0;
    renderGrid();

    messageElement.textContent = planningData
        ? "Simulation reset. Press Play to run again."
        : "Positions updated. Generate Routes to calculate new paths.";
}

playButton.addEventListener("click", () => {
    if (isPlaying) {
        stopAnimation();
        messageElement.textContent = `Paused at step ${currentStep}.`;
    } else {
        playAnimation();
    }
});

resetButton.addEventListener("click", resetAnimation);
planButton.addEventListener("click", loadPlan);

// Initialize the dashboard.
updateInstruction();
renderGrid();
renderAgentDetails();
updateSummary();
loadPlan();
