"""Micromouse simulator entrypoint."""

from __future__ import annotations

from controller import SimulatorController


def main() -> None:
    controller = SimulatorController()
    try:
        controller.run()
    finally:
        controller.save_logs()


if __name__ == "__main__":
    main()
