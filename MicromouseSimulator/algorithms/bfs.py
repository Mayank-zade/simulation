"""Breadth-first exploration algorithm."""

from __future__ import annotations

from collections import deque

from utils.math_utils import turn_left, turn_right


class Algorithm:
    name = "BFS"

    def initialize(self, maze) -> None:
        self.queue = deque([maze.start])
        self.parents = {maze.start: None}
        self.plan = []

    def _heading_for(self, cur, nxt):
        dx = nxt[0] - cur[0]
        dy = nxt[1] - cur[1]
        return {(0, -1): "N", (1, 0): "E", (0, 1): "S", (-1, 0): "W"}[(dx, dy)]

    def _turn_action(self, heading, target):
        if heading == target:
            return "FORWARD"
        if turn_right(heading) == target:
            return "RIGHT"
        if turn_left(heading) == target:
            return "LEFT"
        return "BACK"

    def next_move(self, robot, maze):
        if robot.position == maze.goal:
            return "STOP"
        if self.plan:
            return self.plan.pop(0)

        while self.queue:
            node = self.queue.popleft()
            if node == maze.goal:
                break
            x, y = node
            for direction, (dx, dy) in {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}.items():
                if maze.has_wall(x, y, direction):
                    continue
                nxt = (x + dx, y + dy)
                if nxt in self.parents:
                    continue
                self.parents[nxt] = node
                self.queue.append(nxt)

        if maze.goal not in self.parents:
            return "STOP"

        route = []
        cur = maze.goal
        while cur is not None:
            route.append(cur)
            cur = self.parents[cur]
        route.reverse()

        robot_idx = 0
        if robot.position in route:
            robot_idx = route.index(robot.position)
        route = route[robot_idx:]

        heading = robot.heading
        for i in range(len(route) - 1):
            target_heading = self._heading_for(route[i], route[i + 1])
            action = self._turn_action(heading, target_heading)
            self.plan.append(action)
            if action != "FORWARD":
                heading = target_heading
                self.plan.append("FORWARD")
        return self.plan.pop(0) if self.plan else "STOP"
