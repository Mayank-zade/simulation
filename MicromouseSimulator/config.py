"""Global simulator configuration."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from utils.colors import Colors


@dataclass(slots=True)
class SimConfig:
    """Runtime configuration for simulator systems."""

    width: int = 1400
    height: int = 900
    maze_panel_ratio: float = 0.7
    info_panel_width: int = 360
    footer_height: int = 100
    title: str = "Micromouse Simulator"
    default_maze_size: int = 16
    cell_sizes: dict[int, int] = field(
        default_factory=lambda: {
            8: 70,
            16: 36,
            32: 18,
            64: 9,
        }
    )
    fps_options: list[int] = field(default_factory=lambda: [1, 5, 10, 20, 60, 0])
    algorithm_folder: Path = field(default_factory=lambda: Path(__file__).parent / "algorithms")
    data_folder: Path = field(default_factory=lambda: Path(__file__).parent / "assets")
    background_color: tuple[int, int, int] = Colors.BACKGROUND


CONFIG = SimConfig()
