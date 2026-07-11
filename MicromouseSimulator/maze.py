"""Maze domain model."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from utils.helpers import load_json, save_json
from utils.math_utils import VECTORS, opposite


@dataclass(slots=True)
class Cell:
    """Single maze cell with wall state."""

    x: int
    y: int
    walls: dict[str, bool] = field(
        default_factory=lambda: {"N": True, "E": True, "S": True, "W": True}
    )


class Maze:
    """Grid maze used by simulation and algorithms."""

    def __init__(self, size: int = 16) -> None:
        self.size = size
        self.grid = [[Cell(x, y) for y in range(size)] for x in range(size)]
        self.start = (0, 0)
        self.goal = (size // 2, size // 2)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.size and 0 <= y < self.size

    def neighbors(self, x: int, y: int) -> list[tuple[str, tuple[int, int]]]:
        out: list[tuple[str, tuple[int, int]]] = []
        for direction, (dx, dy) in VECTORS.items():
            nx, ny = x + dx, y + dy
            if self.in_bounds(nx, ny):
                out.append((direction, (nx, ny)))
        return out

    def carve(self, x: int, y: int, direction: str) -> None:
        dx, dy = VECTORS[direction]
        nx, ny = x + dx, y + dy
        if not self.in_bounds(nx, ny):
            return
        self.grid[x][y].walls[direction] = False
        self.grid[nx][ny].walls[opposite(direction)] = False

    def has_wall(self, x: int, y: int, direction: str) -> bool:
        return self.grid[x][y].walls[direction]

    def to_dict(self) -> dict[str, Any]:
        return {
            "size": self.size,
            "start": list(self.start),
            "goal": list(self.goal),
            "cells": [
                [self.grid[x][y].walls for y in range(self.size)]
                for x in range(self.size)
            ],
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Maze":
        maze = cls(payload["size"])
        maze.start = tuple(payload["start"])
        maze.goal = tuple(payload["goal"])
        for x in range(maze.size):
            for y in range(maze.size):
                maze.grid[x][y].walls = dict(payload["cells"][x][y])
        return maze

    def save(self, path: Path) -> None:
        save_json(path, self.to_dict())

    @classmethod
    def load(cls, path: Path) -> "Maze":
        return cls.from_dict(load_json(path))
