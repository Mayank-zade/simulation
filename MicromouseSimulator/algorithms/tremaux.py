"""Trémaux maze solving algorithm."""

from __future__ import annotations

from collections import defaultdict

from utils.math_utils import turn_left, turn_right


class Algorithm:
    name = "Tremaux"

    def initialize(self, maze) -> None:
        self.edge_marks = defaultdict(int)

    def _next_options(self, robot, maze):
        x, y = robot.position
        options = []
        for direction, (dx, dy) in {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}.items():
            if maze.has_wall(x, y, direction):
                continue
            nxt = (x + dx, y + dy)
            edge = tuple(sorted([(x, y), nxt]))
            options.append((self.edge_marks[edge], direction, edge))
        return sorted(options, key=lambda item: item[0])

    def next_move(self, robot, maze):
        if robot.position == maze.goal:
            return "STOP"
        options = self._next_options(robot, maze)
        if not options:
            return "BACK"
        _, direction, edge = options[0]
        self.edge_marks[edge] += 1
        if robot.heading == direction:
            return "FORWARD"
        if turn_right(robot.heading) == direction:
            return "RIGHT"
        if turn_left(robot.heading) == direction:
            return "LEFT"
        return "BACK"
