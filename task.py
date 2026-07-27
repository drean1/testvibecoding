"""Task data model.

Task hanya menyimpan data -- tidak tahu cara eksekusinya (itu tanggung
jawab TaskExecutor di executor.py). `params` menampung konfigurasi bebas
per action (mis. flag, opsi retry, dsb) sehingga task baru dengan
kebutuhan parameter berbeda tidak perlu mengubah struktur Task.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Task:
    user: str
    time: str  # format "HH:MM"
    action: str
    target: str
    params: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Bangun Task dari dict, misal dari config file / API payload."""
        return cls(
            user=data["user"],
            time=data["time"],
            action=data["action"],
            target=data["target"],
            params=data.get("params", {}),
        )
