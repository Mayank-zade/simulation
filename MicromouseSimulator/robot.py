"""Robot state and movement model."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from maze import Maze
from utils.math_utils import VECTORS, opposite, turn_left, turn_right


@dataclass(slots=True)
class Robot:
    """Robot state used by algorithms and renderer."""

    position: tuple[int, int] = (0, 0)
    heading: str = "N"
    velocity: float = 1.0
    action_queue: deque[str] = field(default_factory=deque)
    visited: set[tuple[int, int]] = field(default_factory=set)
    current_path: list[tuple[int, int]] = field(default_factory=list)
    decision_history: list[str] = field(default_factory=list)
    turns: int = 0
    forward_moves: int = 0
    backtracks: int = 0

    def __post_init__(self) -> None:
        self.visited.add(self.position)
        self.current_path.append(self.position)

    def reset(self, start: tuple[int, int] = (0, 0)) -> None:
        self.position = start
        self.heading = "N"
        self.action_queue.clear()
        self.visited = {start}
        self.current_path = [start]
        self.decision_history.clear()
        self.turns = 0
        self.forward_moves = 0
        self.backtracks = 0

    def enqueue(self, action: str) -> None:
        self.action_queue.append(action)

    def apply_action(self, action: str, maze: Maze) -> bool:
        self.decision_history.append(action)
        if action == "LEFT":
            self.heading = turn_left(self.heading)
            self.turns += 1
            return True
        if action == "RIGHT":
            self.heading = turn_right(self.heading)
            self.turns += 1
            return True
        if action == "BACK":
            self.heading = opposite(self.heading)
            self.turns += 2
            self.backtracks += 1
            return True
        if action != "FORWARD":
            return False
        x, y = self.position
        if maze.has_wall(x, y, self.heading):
            return False
        dx, dy = VECTORS[self.heading]
        nx, ny = x + dx, y + dy
        if not maze.in_bounds(nx, ny):
            return False
        self.position = (nx, ny)
        self.visited.add(self.position)
        self.current_path.append(self.position)
        self.forward_moves += 1
        return True
