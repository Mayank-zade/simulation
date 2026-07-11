"""Competition-style flood fill with unknown wall support."""

from __future__ import annotations

from collections import deque

from utils.math_utils import VECTORS, opposite, turn_left, turn_right


class Algorithm:
    name = "FloodFill"

    def initialize(self, maze) -> None:
        self.size = maze.size
        self.goal = maze.goal
        self.known_walls = {
            (x, y): {"N": None, "E": None, "S": None, "W": None}
            for x in range(self.size)
            for y in range(self.size)
        }
        self.dist = [[9999 for _ in range(self.size)] for _ in range(self.size)]
        self._recalculate_distances(maze)

    def _recalculate_distances(self, maze) -> None:
        for x in range(self.size):
            for y in range(self.size):
                self.dist[x][y] = 9999
        q = deque([self.goal])
        gx, gy = self.goal
        self.dist[gx][gy] = 0
        while q:
            x, y = q.popleft()
            for direction, (dx, dy) in VECTORS.items():
                nx, ny = x + dx, y + dy
                if not maze.in_bounds(nx, ny):
                    continue
                known = self.known_walls[(x, y)][direction]
                blocked = maze.has_wall(x, y, direction) if known is None else known
                if blocked:
                    continue
                if self.dist[nx][ny] > self.dist[x][y] + 1:
                    self.dist[nx][ny] = self.dist[x][y] + 1
                    q.append((nx, ny))

    def _update_known_walls(self, robot, maze) -> None:
        x, y = robot.position
        for direction in ["N", "E", "S", "W"]:
            val = maze.has_wall(x, y, direction)
            self.known_walls[(x, y)][direction] = val
            dx, dy = VECTORS[direction]
            nx, ny = x + dx, y + dy
            if maze.in_bounds(nx, ny):
                self.known_walls[(nx, ny)][opposite(direction)] = val

    def next_move(self, robot, maze):
        if robot.position == maze.goal:
            return "STOP"
        self._update_known_walls(robot, maze)
        self._recalculate_distances(maze)

        x, y = robot.position
        best_dir = robot.heading
        best_dist = self.dist[x][y]
        for direction, (dx, dy) in VECTORS.items():
            nx, ny = x + dx, y + dy
            if not maze.in_bounds(nx, ny) or maze.has_wall(x, y, direction):
                continue
            if self.dist[nx][ny] < best_dist:
                best_dist = self.dist[nx][ny]
                best_dir = direction

        if best_dir == robot.heading:
            return "FORWARD"
        if turn_right(robot.heading) == best_dir:
            return "RIGHT"
        if turn_left(robot.heading) == best_dir:
            return "LEFT"
        return "BACK"
