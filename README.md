# 🤖 Multi-Agent Path Planning (AI Capstone Project)

An interactive **Multi-Agent Path Finding (MAPF)** simulator and REST API built with **Python** and **FastAPI**. It computes collision-free paths on a 2D grid using **A\* Search**, handles dynamic **moving obstacles**, and detects **agent-to-agent and obstacle conflicts** in real time.

---

## ✨ Features
* **A\* Pathfinding (`astar.py`):** Optimal shortest-path calculation across grid environments.
* **Multi-Agent Coordination (`multi_agent.py`):** Plans trajectories for multiple agents between configurable start and goal coordinates.
* **Conflict Detection (`conflict_detection.py`):** Identifies vertex and edge collisions across agent paths.
* **Dynamic Moving Obstacles (`moving_obstacles.py`):** Simulates predictable moving obstacles with route validation and time-step position tracking.
* **Interactive Web UI (`static/`):** Browser-based visualization served directly by FastAPI.
* **Automated Test Suite:** Includes unit and edge-case tests (`test_astar.py`, `test_moving_obstacles.py`, `test_edge_cases.py`, `test_targeted_cases.py`).

---

## 🛠️ Tech Stack
* **Backend:** Python, FastAPI, Uvicorn
* **Frontend:** HTML, CSS, JavaScript (`static/`)
* **Algorithms:** A* Search, Space-Time Conflict Detection

---

## 🚀 Setup & Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com

   cd multi-agent-path-planning
