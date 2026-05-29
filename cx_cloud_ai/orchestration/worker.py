from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Worker:
    worker_id: str
    capacity: int
    current_load: int = 0
    healthy: bool = True
    supported_task_types: List[str] = field(default_factory=list)

    def can_accept(self, task_type: str) -> bool:
        supports_type = not self.supported_task_types or task_type in self.supported_task_types
        return self.healthy and supports_type and self.current_load < self.capacity


class WorkloadOrchestrator:
    """Assigns AI and customer-service tasks across registered workers."""

    def __init__(self, backpressure_threshold: float = 0.9) -> None:
        self.backpressure_threshold = backpressure_threshold
        self._workers: Dict[str, Worker] = {}

    def register_worker(
        self,
        worker_id: str,
        *,
        capacity: int,
        supported_task_types: Optional[List[str]] = None,
    ) -> Worker:
        worker = Worker(
            worker_id=worker_id,
            capacity=capacity,
            supported_task_types=supported_task_types or [],
        )
        self._workers[worker_id] = worker
        return worker

    def mark_health(self, worker_id: str, *, healthy: bool) -> Worker:
        worker = self._workers[worker_id]
        worker.healthy = healthy
        return worker

    def assign_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        task_type = task.get("task_type", "generic")
        candidates = [worker for worker in self._workers.values() if worker.can_accept(task_type)]
        if not candidates:
            return {
                "assigned": False,
                "worker_id": None,
                "reason": "No healthy worker has available capacity.",
                "backpressure": True,
            }

        worker = min(candidates, key=lambda item: (item.current_load / item.capacity, item.worker_id))
        worker.current_load += 1
        utilization = worker.current_load / worker.capacity
        return {
            "assigned": True,
            "worker_id": worker.worker_id,
            "reason": "Assigned to least-utilized healthy worker.",
            "backpressure": utilization >= self.backpressure_threshold,
            "worker_utilization": round(utilization, 3),
        }
