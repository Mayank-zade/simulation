"""Simple deterministic example algorithm."""

from __future__ import annotations


class Algorithm:
    name = "Example"

    def initialize(self, maze) -> None:
        self._toggle = False

    def next_move(self, robot, maze):
        self._toggle = not self._toggle
        return "FORWARD" if self._toggle else "RIGHT"
