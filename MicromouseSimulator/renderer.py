"""Pygame rendering helpers."""

from __future__ import annotations

import pygame

from config import CONFIG
from utils.colors import Colors
from utils.math_utils import VECTORS


class Renderer:
    """Draw maze, robot, sensor rays and information panel."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.SysFont("Consolas", 16)
        self.small_font = pygame.font.SysFont("Consolas", 12)

    def draw(self, state) -> None:
        self.screen.fill(CONFIG.background_color)
        self._draw_maze(state)
        self._draw_panel(state)
        self._draw_footer(state)

    def _maze_rect(self):
        return pygame.Rect(16, 16, CONFIG.width - CONFIG.info_panel_width - 32, CONFIG.height - CONFIG.footer_height - 32)

    def _draw_maze(self, state) -> None:
        rect = self._maze_rect()
        pygame.draw.rect(self.screen, Colors.UNKNOWN, rect)
        maze = state.maze
        cell = min(rect.width // maze.size, rect.height // maze.size)
        ox, oy = rect.x, rect.y

        for x in range(maze.size):
            for y in range(maze.size):
                cx = ox + x * cell
                cy = oy + y * cell
                color = Colors.UNKNOWN
                if (x, y) in state.robot.visited:
                    color = Colors.VISITED
                if (x, y) == maze.goal:
                    color = Colors.GOAL
                if (x, y) in state.robot.current_path:
                    color = Colors.SHORTEST_PATH
                if (x, y) == state.robot.position:
                    color = Colors.ROBOT
                pygame.draw.rect(self.screen, color, (cx, cy, cell, cell))

                if state.flood_values:
                    value = state.flood_values[x][y]
                    txt = self.small_font.render(str(value if value < 9999 else "∞"), True, Colors.FLOOD)
                    self.screen.blit(txt, (cx + 2, cy + 2))

                text = self.small_font.render(f"{x},{y}", True, (90, 90, 90))
                self.screen.blit(text, (cx + 2, cy + cell - 12))

                cell_obj = maze.grid[x][y]
                if cell_obj.walls["N"]:
                    pygame.draw.line(self.screen, Colors.WALL, (cx, cy), (cx + cell, cy), 2)
                if cell_obj.walls["E"]:
                    pygame.draw.line(self.screen, Colors.WALL, (cx + cell, cy), (cx + cell, cy + cell), 2)
                if cell_obj.walls["S"]:
                    pygame.draw.line(self.screen, Colors.WALL, (cx, cy + cell), (cx + cell, cy + cell), 2)
                if cell_obj.walls["W"]:
                    pygame.draw.line(self.screen, Colors.WALL, (cx, cy), (cx, cy + cell), 2)

        self._draw_sensors(state, ox, oy, cell)

    def _draw_sensors(self, state, ox, oy, cell):
        rx, ry = state.robot.position
        center = (ox + rx * cell + cell // 2, oy + ry * cell + cell // 2)
        for name, reading in state.sensor_readings.items():
            tx, ty = reading.coordinate
            target = (ox + tx * cell + cell // 2, oy + ty * cell + cell // 2)
            pygame.draw.line(self.screen, Colors.SENSOR, center, target, 2)
            label = self.small_font.render(name[0].upper(), True, Colors.SENSOR)
            self.screen.blit(label, target)

    def _draw_panel(self, state) -> None:
        rect = pygame.Rect(CONFIG.width - CONFIG.info_panel_width, 0, CONFIG.info_panel_width, CONFIG.height - CONFIG.footer_height)
        pygame.draw.rect(self.screen, Colors.PANEL, rect)
        lines = [
            f"Algorithm: {state.algorithm_name}",
            f"Position: {state.robot.position}",
            f"Heading: {state.robot.heading}",
            f"Velocity: {state.robot.velocity:.1f}",
            f"Current Action: {state.current_action}",
            f"Elapsed Time: {state.stats.elapsed_time:.2f}s",
            f"Visited Cells: {len(state.robot.visited)}",
            f"Path Length: {len(state.robot.current_path)}",
            f"Turns: {state.robot.turns}",
            f"Decision Time Avg: {state.stats.avg_decision_time*1000:.2f}ms",
            f"FPS Target: {'Unlimited' if state.current_fps == 0 else state.current_fps}",
            "",
            "Move Queue:",
            *state.queue_visualizer.move_queue[:10],
            "",
            "DFS Stack:",
            *[str(item) for item in state.queue_visualizer.dfs_stack[:8]],
            "",
            "A* Priority Queue:",
            *[f"{n} g:{g} h:{h} f:{f}" for n, g, h, f in state.queue_visualizer.priority_queue[:8]],
        ]
        y = 12
        for line in lines:
            text = self.font.render(line, True, Colors.PANEL_TEXT)
            self.screen.blit(text, (rect.x + 10, y))
            y += 20

    def _draw_footer(self, state) -> None:
        rect = pygame.Rect(0, CONFIG.height - CONFIG.footer_height, CONFIG.width, CONFIG.footer_height)
        pygame.draw.rect(self.screen, (225, 229, 239), rect)
        for button in state.buttons:
            pygame.draw.rect(self.screen, button.color, button.rect, border_radius=6)
            label = self.font.render(button.label, True, Colors.BUTTON_TEXT)
            self.screen.blit(label, label.get_rect(center=button.rect.center))
