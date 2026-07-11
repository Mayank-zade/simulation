"""Statistics collection and export."""

from __future__ import annotations

import csv
import time
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class SimulationStats:
    total_cells: int = 0
    visited_cells: int = 0
    turns: int = 0
    forward_moves: int = 0
    backtracks: int = 0
    elapsed_time: float = 0.0
    optimal_path: int = 0
    current_path: int = 0
    max_queue_size: int = 0
    decision_times: list[float] = field(default_factory=list)
    started_at: float = field(default_factory=time.perf_counter)

    def reset(self, maze_size: int) -> None:
        self.total_cells = maze_size * maze_size
        self.visited_cells = 0
        self.turns = 0
        self.forward_moves = 0
        self.backtracks = 0
        self.elapsed_time = 0.0
        self.optimal_path = 0
        self.current_path = 0
        self.max_queue_size = 0
        self.decision_times.clear()
        self.started_at = time.perf_counter()

    def update_time(self) -> None:
        self.elapsed_time = time.perf_counter() - self.started_at

    @property
    def avg_decision_time(self) -> float:
        if not self.decision_times:
            return 0.0
        return sum(self.decision_times) / len(self.decision_times)

    @property
    def efficiency(self) -> float:
        if not self.current_path or not self.optimal_path:
            return 0.0
        return self.optimal_path / self.current_path

    def export_csv(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as fp:
            writer = csv.writer(fp)
            writer.writerow(["metric", "value"])
            writer.writerow(["total_cells", self.total_cells])
            writer.writerow(["visited_cells", self.visited_cells])
            writer.writerow(["turns", self.turns])
            writer.writerow(["forward_moves", self.forward_moves])
            writer.writerow(["backtracks", self.backtracks])
            writer.writerow(["elapsed_time", self.elapsed_time])
            writer.writerow(["optimal_path", self.optimal_path])
            writer.writerow(["current_path", self.current_path])
            writer.writerow(["efficiency", self.efficiency])
            writer.writerow(["avg_decision_time", self.avg_decision_time])
            writer.writerow(["max_queue_size", self.max_queue_size])
