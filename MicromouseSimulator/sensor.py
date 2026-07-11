"""Virtual wall-distance sensors."""

from __future__ import annotations

from dataclasses import dataclass

from maze import Maze
from utils.math_utils import VECTORS, turn_left, turn_right


@dataclass(slots=True)
class SensorReading:
    wall: bool
    distance: int
    coordinate: tuple[int, int]


class SensorSuite:
    """Front, left, right sensors similar to real micromouse."""

    def _sense_direction(self, robot_pos: tuple[int, int], direction: str, maze: Maze) -> SensorReading:
        x, y = robot_pos
        if maze.has_wall(x, y, direction):
            return SensorReading(True, 0, (x, y))

        distance = 0
        cx, cy = x, y
        while not maze.has_wall(cx, cy, direction):
            dx, dy = VECTORS[direction]
            nx, ny = cx + dx, cy + dy
            if not maze.in_bounds(nx, ny):
                break
            cx, cy = nx, ny
            distance += 1
            if maze.has_wall(cx, cy, direction):
                break

        return SensorReading(False, distance, (cx, cy))

    def read(self, robot_pos: tuple[int, int], heading: str, maze: Maze) -> dict[str, SensorReading]:
        return {
            "front": self._sense_direction(robot_pos, heading, maze),
            "left": self._sense_direction(robot_pos, turn_left(heading), maze),
            "right": self._sense_direction(robot_pos, turn_right(heading), maze),
        }
