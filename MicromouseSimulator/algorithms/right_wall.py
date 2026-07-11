"""Right wall follower."""

from __future__ import annotations

from utils.math_utils import turn_right


class Algorithm:
    name = "Right Wall"

    def initialize(self, maze) -> None:
        pass

    def next_move(self, robot, maze):
        x, y = robot.position
        right = turn_right(robot.heading)
        if not maze.has_wall(x, y, right):
            return "RIGHT"
        if not maze.has_wall(x, y, robot.heading):
            return "FORWARD"
        return "LEFT"
