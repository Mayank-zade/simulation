"""Main simulation controller and event loop state."""

from __future__ import annotations

import importlib
import pkgutil
import time
from dataclasses import dataclass
from pathlib import Path

import pygame

from config import CONFIG
from gui import Button, create_buttons
from logger import SimulationLogger
from maze import Maze
from maze_generator import MazeGenerator
from queue_visualizer import QueueVisualizer
from renderer import Renderer
from robot import Robot
from sensor import SensorSuite
from statistics import SimulationStats


@dataclass(slots=True)
class AppState:
    maze: Maze
    robot: Robot
    stats: SimulationStats
    queue_visualizer: QueueVisualizer
    buttons: list[Button]
    algorithm_name: str = "FloodFill"
    current_action: str = "IDLE"
    running: bool = False
    stopped: bool = False
    current_fps: int = 20
    flood_values: list[list[int]] | None = None
    sensor_readings: dict = None


class SimulatorController:
    """Coordinate algorithms, physics, visualization and controls."""

    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((CONFIG.width, CONFIG.height))
        pygame.display.set_caption(CONFIG.title)
        self.clock = pygame.time.Clock()

        self.generator = MazeGenerator()
        maze = self.generator.generate(CONFIG.default_maze_size)
        robot = Robot(position=maze.start)

        self.state = AppState(
            maze=maze,
            robot=robot,
            stats=SimulationStats(),
            queue_visualizer=QueueVisualizer(),
            buttons=create_buttons(CONFIG.width, CONFIG.height - CONFIG.footer_height + 10),
            sensor_readings={},
        )
        self.stats = self.state.stats
        self.stats.reset(maze.size)
        self.logger = SimulationLogger()
        self.sensors = SensorSuite()
        self.renderer = Renderer(self.screen)
        self.algorithm = self._load_algorithm(self.state.algorithm_name)

    def _load_algorithm(self, name: str):
        module_name = name.lower().replace(" ", "_").replace("*", "astar")
        module = importlib.import_module(f"algorithms.{module_name}")
        algo = module.Algorithm()
        algo.initialize(self.state.maze)
        return algo

    def available_algorithms(self) -> list[str]:
        names = []
        pkg = importlib.import_module("algorithms")
        for module_info in pkgutil.iter_modules(pkg.__path__):
            if module_info.name == "__init__":
                continue
            names.append(module_info.name)
        return sorted(names)

    def _cycle_algorithm(self) -> None:
        names = self.available_algorithms()
        if not names:
            return
        current_key = self.state.algorithm_name.lower().replace(" ", "_").replace("*", "astar")
        idx = names.index(current_key) if current_key in names else -1
        nxt = names[(idx + 1) % len(names)]
        self.state.algorithm_name = nxt.replace("_", " ").title().replace("Astar", "A*")
        self.algorithm = self._load_algorithm(self.state.algorithm_name)
        self.logger.log(f"Algorithm loaded: {self.state.algorithm_name}")

    def _generate_maze(self, size: int | None = None) -> None:
        size = size or self.state.maze.size
        self.state.maze = self.generator.generate(size)
        self.state.robot.reset(self.state.maze.start)
        self.algorithm.initialize(self.state.maze)
        self.stats.reset(size)
        self.state.running = False
        self.state.stopped = False
        self.logger.log("Generate Maze")

    def _save_maze(self) -> None:
        path = CONFIG.data_folder / "maze.json"
        self.state.maze.save(path)
        self.logger.log(f"Save Maze: {path}")

    def _load_maze(self) -> None:
        path = CONFIG.data_folder / "maze.json"
        if path.exists():
            self.state.maze = Maze.load(path)
            self.state.robot.reset(self.state.maze.start)
            self.algorithm.initialize(self.state.maze)
            self.stats.reset(self.state.maze.size)
            self.logger.log(f"Load Maze: {path}")

    def _export_stats(self) -> None:
        path = CONFIG.data_folder / "stats.csv"
        self.stats.export_csv(path)
        self.logger.log(f"Export Statistics: {path}")

    def _handle_action(self, action: str) -> None:
        if action == "generate":
            self._generate_maze()
        elif action == "load_algorithm":
            self._cycle_algorithm()
        elif action == "play":
            self.state.running = True
        elif action == "pause":
            self.state.running = False
        elif action == "stop":
            self.state.running = False
            self.state.stopped = True
        elif action == "reset":
            self.state.robot.reset(self.state.maze.start)
            self.algorithm.initialize(self.state.maze)
            self.state.running = False
            self.stats.reset(self.state.maze.size)
        elif action == "step":
            self._step_once()
        elif action == "speed_up":
            idx = CONFIG.fps_options.index(self.state.current_fps)
            self.state.current_fps = CONFIG.fps_options[min(idx + 1, len(CONFIG.fps_options) - 1)]
        elif action == "speed_down":
            idx = CONFIG.fps_options.index(self.state.current_fps)
            self.state.current_fps = CONFIG.fps_options[max(idx - 1, 0)]
        elif action == "save_maze":
            self._save_maze()
        elif action == "load_maze":
            self._load_maze()
        elif action == "export_stats":
            self._export_stats()

    def _step_once(self) -> None:
        start = time.perf_counter()
        action = self.algorithm.next_move(self.state.robot, self.state.maze)
        self.state.current_action = action
        if action == "STOP":
            self.state.running = False
            self.logger.log("Goal Reached")
            return
        moved = self.state.robot.apply_action(action, self.state.maze)
        self.logger.log(f"Action: {action}")
        if moved:
            self.logger.log(f"Move to {self.state.robot.position}")
        if hasattr(self.algorithm, "dist"):
            self.state.flood_values = self.algorithm.dist
        self.state.sensor_readings = self.sensors.read(
            self.state.robot.position,
            self.state.robot.heading,
            self.state.maze,
        )
        self.stats.visited_cells = len(self.state.robot.visited)
        self.stats.turns = self.state.robot.turns
        self.stats.forward_moves = self.state.robot.forward_moves
        self.stats.backtracks = self.state.robot.backtracks
        self.stats.current_path = len(self.state.robot.current_path)
        self.stats.decision_times.append(time.perf_counter() - start)
        self.stats.update_time()

        if hasattr(self.algorithm, "queue"):
            self.state.queue_visualizer.set_queue([str(q) for q in list(self.algorithm.queue)])
            self.stats.max_queue_size = max(self.stats.max_queue_size, len(self.algorithm.queue))
        if hasattr(self.algorithm, "stack"):
            self.state.queue_visualizer.set_stack(list(self.algorithm.stack))
        if hasattr(self.algorithm, "priority_state"):
            self.state.queue_visualizer.set_priority_queue(list(self.algorithm.priority_state))

    def _handle_keyboard(self, key: int) -> None:
        mapping = {
            pygame.K_SPACE: "pause" if self.state.running else "play",
            pygame.K_n: "step",
            pygame.K_r: "reset",
            pygame.K_g: "generate",
            pygame.K_s: "save_maze",
            pygame.K_l: "load_maze",
        }
        if key == pygame.K_ESCAPE:
            raise SystemExit
        action = mapping.get(key)
        if action:
            self._handle_action(action)

    def run(self) -> None:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self._handle_keyboard(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for button in self.state.buttons:
                        if button.hit(event.pos):
                            self._handle_action(button.action)
                            break

            if self.state.running:
                self._step_once()

            self.renderer.draw(self.state)
            pygame.display.flip()
            if self.state.current_fps == 0:
                self.clock.tick()
            else:
                self.clock.tick(self.state.current_fps)

        pygame.quit()

    def save_logs(self) -> None:
        self.logger.save(CONFIG.data_folder / "simulator.log")
