"""Simulation event logger."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


class SimulationLogger:
    """Small in-memory event log with save support."""

    def __init__(self) -> None:
        self.events: list[str] = []

    def log(self, message: str) -> None:
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.events.append(f"[{ts}] {message}")

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(self.events), encoding="utf-8")
