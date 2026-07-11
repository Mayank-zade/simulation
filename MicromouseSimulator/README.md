# Micromouse Simulator

Professional Micromouse simulator built with Python 3.12 and Pygame.

## Features

- Random perfect maze generation (recursive backtracking)
- Runtime algorithm hot-loading from `algorithms/`
- Built-in algorithms: FloodFill, DFS, BFS, Right Wall, Left Wall, Trémaux, A*, Dijkstra, Example
- Robot movement, heading, virtual sensors (front/left/right)
- Queue/stack/priority queue visualizers
- Statistics and CSV export
- JSON maze save/load
- Event logging
- Keyboard shortcuts and on-screen controls

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Controls

- Space: Play/Pause
- N: Step
- R: Reset
- G: Generate maze
- S: Save maze
- L: Load maze
- ESC: Exit

## Project Architecture

```text
main -> controller -> maze/robot/sensor/statistics/logger
                    -> algorithms/* (dynamic import)
                    -> renderer/gui
```

## Add Custom Algorithm

Create a file in `algorithms/` with:

```python
class Algorithm:
    def initialize(self, maze):
        ...

    def next_move(self, robot, maze):
        return "FORWARD"  # LEFT, RIGHT, BACK, STOP
```

Use **Load Algorithm** in UI to switch while running.

## ESP32 Integration Path

The simulation core (`maze.py`, `robot.py`, `sensor.py`, `algorithms/`) is UI-independent and can be reused in a serial bridge process to feed decisions and wall updates to an ESP32 firmware loop.
