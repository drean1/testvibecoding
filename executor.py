"""Task executor.

Extensible: TaskExecutor tidak berisi if/elif per action, melainkan
mendelegasikan ke ActionStrategy yang sesuai lewat action registry.
Menambah action baru tidak mengubah kelas ini (Open-Closed Principle).
"""

from __future__ import annotations

import logging

from actions import ACTION_REGISTRY, ActionStrategy
from task import Task

logger = logging.getLogger(__name__)


class UnknownActionError(Exception):
    """Dilempar saat task.action tidak ada strategy yang terdaftar."""


class TaskExecutor:
    def __init__(self, action_registry: dict[str, ActionStrategy] | None = None):
        self._actions = action_registry if action_registry is not None else ACTION_REGISTRY

    def execute(self, task: Task) -> None:
        strategy = self._actions.get(task.action)
        if strategy is None:
            raise UnknownActionError(f"No strategy registered for action '{task.action}'.")

        logger.info(
            "Executing task: user=%s action=%s target=%s",
            task.user,
            task.action,
            task.target,
        )
        strategy.run(task.target, task.params)
