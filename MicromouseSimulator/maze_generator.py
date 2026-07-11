"""Maze generation logic."""

from __future__ import annotations

import random

from maze import Maze


class MazeGenerator:
    """Recursive backtracking (DFS) maze generator."""

    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)

    def generate(self, size: int) -> Maze:
        maze = Maze(size)
        visited = [[False] * size for _ in range(size)]

        def visit(cx: int, cy: int) -> None:
            visited[cx][cy] = True
            dirs = maze.neighbors(cx, cy)
            self.rng.shuffle(dirs)
            for direction, (nx, ny) in dirs:
                if not visited[nx][ny]:
                    maze.carve(cx, cy, direction)
                    visit(nx, ny)

        visit(0, 0)
        maze.goal = (size // 2, size // 2)
        return maze
