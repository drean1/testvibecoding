"""Action strategies -- strategy pattern untuk tiap jenis action task.

Ini adalah bagian yang membuat TaskExecutor "extensible": menambah
action baru cukup dengan subclass ActionStrategy dan register_action(),
tanpa menyentuh executor.py atau scheduler.py sama sekali.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class ActionStrategy(ABC):
    """Base class untuk satu jenis action. Subclass ini untuk action baru."""

    @abstractmethod
    def run(self, target: str, params: dict[str, Any]) -> None:
        ...


class SyncAction(ActionStrategy):
    def run(self, target: str, params: dict[str, Any]) -> None:
        logger.info("Sync -> target=%s params=%s", target, params)


class BackupAction(ActionStrategy):
    def run(self, target: str, params: dict[str, Any]) -> None:
        logger.info("Backup -> target=%s params=%s", target, params)


class DeleteAction(ActionStrategy):
    def run(self, target: str, params: dict[str, Any]) -> None:
        logger.info("Delete -> target=%s params=%s", target, params)


ACTION_REGISTRY: dict[str, ActionStrategy] = {
    "sync": SyncAction(),
    "backup": BackupAction(),
    "delete": DeleteAction(),
}


def register_action(name: str, strategy: ActionStrategy) -> None:
    """Daftarkan action baru dari luar modul ini, contoh:

        register_action("notify", NotifyAction())
    """
    ACTION_REGISTRY[name] = strategy
