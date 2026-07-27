"""Scheduling system (implementasi sederhana: cocokkan waktu, lalu jalankan).

Satu user boleh punya banyak task pada jam yang sama -- scheduler tidak
membatasi itu, ia hanya menjalankan tiap task satu per satu dan
mengandalkan UserManager untuk menegakkan kuota per user.
"""

from __future__ import annotations

import datetime
import logging

from executor import TaskExecutor, UnknownActionError
from task import Task
from user_manager import QuotaExceededError, UserManager

logger = logging.getLogger(__name__)


class TaskScheduler:
    def __init__(self, tasks: list[Task], user_manager: UserManager, executor: TaskExecutor):
        self._tasks = tasks
        self._users = user_manager
        self._executor = executor

    def run(self, now: str | None = None) -> None:
        """Jalankan semua task yang jadwalnya cocok dengan waktu sekarang.

        `now` opsional (format "HH:MM") supaya method ini mudah
        di-unit-test tanpa bergantung pada jam sistem.
        """
        now = now or datetime.datetime.now().strftime("%H:%M")
        due_tasks = [t for t in self._tasks if t.time == now]

        logger.info("Found %d task(s) due at %s", len(due_tasks), now)
        for task in due_tasks:
            self._run_task(task)

    def _run_task(self, task: Task) -> None:
        try:
            self._users.check_quota(task.user)
        except QuotaExceededError as e:
            logger.warning(str(e))
            return
        except KeyError as e:
            # User tidak terdaftar sama sekali -- data task korup/typo.
            logger.error("Skipping task for unknown user: %s", e)
            return

        try:
            self._executor.execute(task)
        except UnknownActionError as e:
            logger.error("Skipping task, unknown action: %s", e)
            return
        except Exception:
            # Kegagalan action (mis. I/O error saat action sudah nyata)
            # tidak boleh menghentikan task lain di batch ini, dan kuota
            # tidak dikonsumsi karena task gagal, bukan berhasil.
            logger.exception(
                "Task execution failed: user=%s action=%s target=%s",
                task.user, task.action, task.target,
            )
            return

        self._users.consume_quota(task.user)
