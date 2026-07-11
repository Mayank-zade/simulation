"""A* shortest path algorithm."""

from __future__ import annotations

import heapq

from utils.math_utils import manhattan, turn_left, turn_right


class Algorithm:
    name = "A*"

    def initialize(self, maze) -> None:
        self.plan: list[str] = []
        self.priority_state: list[tuple[tuple[int, int], int, int, int]] = []

    def _heading(self, cur, nxt):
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

    def _path(self, start, goal, maze):
        open_set = [(manhattan(start, goal), 0, start)]
        g = {start: 0}
        parent = {start: None}
        self.priority_state.clear()
        while open_set:
            f, cost, cur = heapq.heappop(open_set)
            if cur == goal:
                break
            x, y = cur
            for direction, (dx, dy) in {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}.items():
                if maze.has_wall(x, y, direction):
                    continue
                nxt = (x + dx, y + dy)
                tentative = cost + 1
                if nxt not in g or tentative < g[nxt]:
                    g[nxt] = tentative
                    h = manhattan(nxt, goal)
                    nf = tentative + h
                    parent[nxt] = cur
                    heapq.heappush(open_set, (nf, tentative, nxt))
                    self.priority_state.append((nxt, tentative, h, nf))
        if goal not in parent:
            return []
        route = []
        cur = goal
        while cur is not None:
            route.append(cur)
            cur = parent[cur]
        return list(reversed(route))

    def next_move(self, robot, maze):
        if robot.position == maze.goal:
            return "STOP"
        if not self.plan:
            route = self._path(robot.position, maze.goal, maze)
            heading = robot.heading
            for i in range(len(route) - 1):
                target = self._heading(route[i], route[i + 1])
                action = self._turn_action(heading, target)
                self.plan.append(action)
                if action != "FORWARD":
                    heading = target
                    self.plan.append("FORWARD")
        return self.plan.pop(0) if self.plan else "STOP"
