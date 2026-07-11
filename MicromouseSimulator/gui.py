"""GUI primitives for pygame controls."""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from utils.colors import Colors


@dataclass(slots=True)
class Button:
    label: str
    rect: pygame.Rect
    action: str
    enabled: bool = True

    @property
    def color(self) -> tuple[int, int, int]:
        return Colors.BUTTON if self.enabled else Colors.BUTTON_DISABLED

    def hit(self, pos: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(pos)


def create_buttons(window_width: int, y: int) -> list[Button]:
    labels = [
        ("Generate Maze", "generate"),
        ("Load Algorithm", "load_algorithm"),
        ("Play", "play"),
        ("Pause", "pause"),
        ("Stop", "stop"),
        ("Reset", "reset"),
        ("Step", "step"),
        ("Speed +", "speed_up"),
        ("Speed -", "speed_down"),
        ("Save Maze", "save_maze"),
        ("Load Maze", "load_maze"),
        ("Export Statistics", "export_stats"),
    ]
    buttons: list[Button] = []
    x = 12
    for label, action in labels:
        rect = pygame.Rect(x, y, 108, 32)
        buttons.append(Button(label, rect, action))
        x += 114
        if x + 108 > window_width:
            x = 12
            y += 36
    return buttons
