from __future__ import annotations

from dataclasses import dataclass, field
from itertools import count
from queue import Empty, PriorityQueue
from typing import Any, Dict, Optional

_task_counter = count()


@dataclass(frozen=True)
class Task:
    task_type: str
    priority: str = "normal"
    payload: Dict[str, Any] = field(default_factory=dict)
    task_id: str = field(default_factory=lambda: f"task-{next(_task_counter)}")
    attempts: int = 0
    max_attempts: int = 3


class TaskQueue:
    def __init__(self) -> None:
        self._queue: PriorityQueue[tuple[int, int, Task]] = PriorityQueue()

    def enqueue(self, task: Task) -> None:
        priority_rank = {"high": 0, "normal": 1, "low": 2}.get(task.priority, 1)
        self._queue.put((priority_rank, next(_task_counter), task))

    def dequeue(self) -> Optional[Task]:
        try:
            return self._queue.get_nowait()[2]
        except Empty:
            return None

    def __len__(self) -> int:
        return self._queue.qsize()
