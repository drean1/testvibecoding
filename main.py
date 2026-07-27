"""Entry point: setup logging, rangkai modul, jalankan scheduler."""

from __future__ import annotations

import logging

from executor import TaskExecutor
from scheduler import TaskScheduler
from task import Task
from user_manager import UserManager

RAW_USERS = {
    "alice": {"quota": 3, "executed": 0},
    "bob": {"quota": 5, "executed": 0},
}

# Contoh: alice punya 2 task sekaligus di jam yang sama, plus 1 task
# dengan params kustom untuk menunjukkan konfigurasi via dict.
RAW_TASKS = [
    {"user": "alice", "time": "12:00", "action": "sync", "target": "/data/x"},
    {"user": "bob", "time": "12:00", "action": "backup", "target": "/srv/y"},
    {
        "user": "alice",
        "time": "12:00",
        "action": "delete",
        "target": "/tmp/z",
        "params": {"recursive": True, "dry_run": False},
    },
]


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def build_scheduler() -> TaskScheduler:
    user_manager = UserManager.from_dict(RAW_USERS)
    tasks = [Task.from_dict(t) for t in RAW_TASKS]
    executor = TaskExecutor()
    return TaskScheduler(tasks, user_manager, executor)


def main() -> None:
    configure_logging()
    scheduler = build_scheduler()
    scheduler.run()


if __name__ == "__main__":
    main()
