"""User management & quota control module.

Digabung jadi satu modul karena keduanya mengelola aggregate yang sama:
kapasitas eksekusi milik seorang User. Satu user bisa punya banyak task
sekaligus -- yang dibatasi hanyalah total task yang boleh dieksekusi
(quota), bukan jumlah task yang boleh terdaftar.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class QuotaExceededError(Exception):
    """Dilempar saat user mencoba mengeksekusi task melebihi kuotanya."""


@dataclass
class User:
    """Data seorang user beserta kuota eksekusi task-nya."""

    name: str
    quota: int
    executed: int = 0

    def has_quota_left(self) -> bool:
        return self.executed < self.quota


class UserManager:
    """Registry user sekaligus penegak aturan kuota (quota control)."""

    def __init__(self, users: dict[str, User] | None = None):
        self._users: dict[str, User] = users or {}

    @classmethod
    def from_dict(cls, raw_users: dict) -> "UserManager":
        """Bangun UserManager dari dict konfigurasi, mis. hasil load JSON."""
        users = {
            name: User(name=name, quota=data["quota"], executed=data.get("executed", 0))
            for name, data in raw_users.items()
        }
        return cls(users)

    def get(self, name: str) -> User:
        if name not in self._users:
            raise KeyError(f"User '{name}' is not registered.")
        return self._users[name]

    def add_user(self, user: User) -> None:
        self._users[user.name] = user

    def all_users(self) -> list[User]:
        return list(self._users.values())

    # --- quota control -----------------------------------------------

    def check_quota(self, name: str) -> None:
        """Raise QuotaExceededError jika user sudah kehabisan kuota."""
        user = self.get(name)
        if not user.has_quota_left():
            raise QuotaExceededError(
                f"{name} has exceeded quota ({user.executed}/{user.quota})."
            )

    def consume_quota(self, name: str) -> None:
        """Pakai satu slot kuota, dipanggil setelah task berhasil dieksekusi."""
        user = self.get(name)
        user.executed += 1
        logger.debug("Quota consumed for %s: %d/%d", name, user.executed, user.quota)
