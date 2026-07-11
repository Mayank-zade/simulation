"""Left wall follower."""

from __future__ import annotations

from utils.math_utils import turn_left


class Algorithm:
    name = "Left Wall"

    def initialize(self, maze) -> None:
        pass

    def next_move(self, robot, maze):
        x, y = robot.position
        left = turn_left(robot.heading)
        if not maze.has_wall(x, y, left):
            return "LEFT"
        if not maze.has_wall(x, y, robot.heading):
            return "FORWARD"
        return "RIGHT"
