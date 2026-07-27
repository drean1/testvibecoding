"""(Optional) Versi async dari TaskScheduler.

Berguna kalau ActionStrategy nantinya melakukan I/O sungguhan (network
call, file transfer, dsb) sehingga task-task yang jatuh di waktu yang
sama bisa dijalankan concurrent, bukan berurutan.

TaskExecutor.execute() tetap sync (biar strategy lama tidak perlu
diubah); di sini kita jalankan lewat asyncio.to_thread supaya tidak
memblok event loop.
"""

from __future__ import annotations

import asyncio
import datetime
import logging

from executor import TaskExecutor
from task import Task
from user_manager import QuotaExceededError, UserManager

logger = logging.getLogger(__name__)


class AsyncTaskScheduler:
    def __init__(self, tasks: list[Task], user_manager: UserManager, executor: TaskExecutor):
        self._tasks = tasks
        self._users = user_manager
        self._executor = executor

    async def run(self, now: str | None = None) -> None:
        now = now or datetime.datetime.now().strftime("%H:%M")
        due_tasks = [t for t in self._tasks if t.time == now]

        logger.info("Found %d task(s) due at %s (async)", len(due_tasks), now)
        await asyncio.gather(*(self._run_task(t) for t in due_tasks))

    async def _run_task(self, task: Task) -> None:
        try:
            self._users.check_quota(task.user)
        except QuotaExceededError as e:
            logger.warning(str(e))
            return

        await asyncio.to_thread(self._executor.execute, task)
        self._users.consume_quota(task.user)


# Contoh pemakaian:
#
# from user_manager import UserManager
# from task import Task
# from executor import TaskExecutor
#
# async def main():
#     user_manager = UserManager.from_dict({"alice": {"quota": 3}})
#     tasks = [Task.from_dict({"user": "alice", "time": "12:00",
#                               "action": "sync", "target": "/data/x"})]
#     scheduler = AsyncTaskScheduler(tasks, user_manager, TaskExecutor())
#     await scheduler.run()
#
# asyncio.run(main())
