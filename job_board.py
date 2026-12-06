"""Job Board — общая очередь задач для колонистов (непрямое управление)."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Optional, List
import time


@dataclass
class Job:
    """Одна задача в очереди."""
    id: int
    kind: str              # "dig", "haul", "deliver", "idle"
    target_x: int          # глобальный тайл X (для копания/строительства)
    target_y: int          # глобальный тайл Y
    priority: int = 0      # выше = важнее
    created_at: float = field(default_factory=time.time)
    assigned_to: Optional[int] = None  # id колониста
    completed: bool = False
    item_id: Optional[int] = None      # для haul/deliver: id предмета на земле


class JobBoard:
    """Хранит задачи и раздаёт их свободным колонистам."""

    def __init__(self):
        self._jobs: List[Job] = []
        self._next_id = 1

    def add_job(self, kind: str, tx: int, ty: int, priority: int = 0, item_id: Optional[int] = None) -> int:
        job = Job(id=self._next_id, kind=kind, target_x=tx, target_y=ty,
                  priority=priority, item_id=item_id)
        self._jobs.append(job)
        self._next_id += 1
        return job.id

    def remove_job(self, job_id: int) -> bool:
        for i, j in enumerate(self._jobs):
            if j.id == job_id:
                self._jobs.pop(i)
                return True
        return False

    def get_available_jobs(self) -> List[Job]:
        """Возвращает невыполненные и неназначенные задачи, отсортированные по приоритету."""
        return sorted(
            [j for j in self._jobs if not j.completed and j.assigned_to is None],
            key=lambda j: (-j.priority, j.created_at),
        )

    def assign(self, job_id: int, colonist_id: int) -> bool:
        for j in self._jobs:
            if j.id == job_id and not j.completed and j.assigned_to is None:
                j.assigned_to = colonist_id
                return True
        return False

    def complete(self, job_id: int):
        for j in self._jobs:
            if j.id == job_id:
                j.completed = True
                j.assigned_to = None
                break

    def unassign(self, job_id: int):
        for j in self._jobs:
            if j.id == job_id:
                j.assigned_to = None
                break

    def debug_list(self) -> str:
        lines = [f"Jobs: {len(self._jobs)} total"]
        for j in self.get_available_jobs()[:10]:
            lines.append(f"  #{j.id} {j.kind} at ({j.target_x},{j.target_y}) prio={j.priority}")
        return "\n".join(lines)
