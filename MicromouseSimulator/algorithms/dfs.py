"""Depth-first search algorithm."""

from __future__ import annotations

from utils.math_utils import DIRECTIONS, turn_left, turn_right


class Algorithm:
    name = "DFS"

    def initialize(self, maze) -> None:
        self.stack = [maze.start]
        self.parents = {maze.start: None}

    def _direction_to(self, cur, nxt):
        dx = nxt[0] - cur[0]
        dy = nxt[1] - cur[1]
        mapping = {(0, -1): "N", (1, 0): "E", (0, 1): "S", (-1, 0): "W"}
        return mapping[(dx, dy)]

    def _turn_action(self, heading, target):
        if heading == target:
            return "FORWARD"
        if turn_right(heading) == target:
            return "RIGHT"
        if turn_left(heading) == target:
            return "LEFT"
        return "BACK"

    def next_move(self, robot, maze):
        current = robot.position
        if current == maze.goal:
            return "STOP"
        if current not in self.parents:
            self.parents[current] = self.stack[-1] if self.stack else None
        self.stack = [n for n in self.stack if n != current]
        for direction in DIRECTIONS:
            if maze.has_wall(current[0], current[1], direction):
                continue
            dx, dy = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}[direction]
            nxt = (current[0] + dx, current[1] + dy)
            if nxt not in self.parents:
                self.parents[nxt] = current
                self.stack.append(nxt)
                return self._turn_action(robot.heading, direction)
        parent = self.parents.get(current)
        if parent is None:
            return "STOP"
        return self._turn_action(robot.heading, self._direction_to(current, parent))
