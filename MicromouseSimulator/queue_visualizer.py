"""Data structures visualizers."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class QueueVisualizer:
    move_queue: list[str] = field(default_factory=list)
    dfs_stack: list[tuple[int, int]] = field(default_factory=list)
    priority_queue: list[tuple[tuple[int, int], int, int, int]] = field(default_factory=list)

    def set_queue(self, queue: list[str]) -> None:
        self.move_queue = list(queue)

    def set_stack(self, stack: list[tuple[int, int]]) -> None:
        self.dfs_stack = list(stack)

    def set_priority_queue(self, entries: list[tuple[tuple[int, int], int, int, int]]) -> None:
        self.priority_queue = list(entries)
