"""Колонисты: сущности с ролями, уровнями и простым ИИ."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, Tuple
import math
import random

from config import (
    COLONIST_SPEED, COLONIST_SIZE,
)
from job_board import Job, JobBoard
from world import World


@dataclass
class Role:
    name: str
    level: int = 0  # 0 = не изучена


@dataclass
class Colonist:
    id: int
    x: float
    y: float
    roles: list[Role] = field(default_factory=list)
    target_tx: Optional[int] = None   # целевой тайл X
    target_ty: Optional[int] = None   # целевой тайл Y
    current_job: Optional[Job] = None
    state: str = "idle"               # idle, moving, working
    needs: dict = field(default_factory=lambda: {"sleep": 1.0, "food": 1.0, "safety": 1.0})

    def active_role(self) -> Optional[Role]:
        """Вернуть роль с уровнем > 0, если есть."""
        for r in self.roles:
            if r.level > 0:
                return r
        return None

    def distance_to(self, tx: float, ty: float) -> float:
        return math.hypot(self.x - tx, self.y - ty)

    def move_towards(self, tx: float, ty: float, dt: float):
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 1.0:
            self.x, self.y = tx, ty
            return True
        step = COLONIST_SPEED * dt
        self.x += (dx / dist) * step
        self.y += (dy / dist) * step
        return False

    def update(self, dt: float, world: World, job_board: JobBoard):
        """Базовый цикл ИИ колониста."""
        if self.state == "idle":
            self._pick_job(job_board)
        elif self.state == "moving":
            if self.current_job is not None:
                reached = self.move_towards(
                    self.current_job.target_x * 16 + 8,
                    self.current_job.target_y * 16 + 8,
                    dt,
                )
                if reached:
                    self.state = "working"
            else:
                self.state = "idle"
        elif self.state == "working":
            if self.current_job is not None:
                # имитация работы: "копаем" тайл за несколько тиков
                if not hasattr(self, "_work_timer"):
                    self._work_timer = 0.0
                self._work_timer += dt
                if self._work_timer >= 1.0:
                    self._work_timer = 0.0
                    world.destroy_tile(self.current_job.target_x, self.current_job.target_y)
                    job_board.complete(self.current_job.id)
                    self.current_job = None
                    self.state = "idle"
            else:
                self.state = "idle"

    def _pick_job(self, job_board: JobBoard):
        available = job_board.get_available_jobs()
        if not available:
            return
        # Берём ближайшую доступную задачу
        best = None
        best_dist = float("inf")
        for job in available:
            d = self.distance_to(job.target_x * 16 + 8, job.target_y * 16 + 8)
            if d < best_dist:
                best_dist = d
                best = job
        if best is not None and job_board.assign(best.id, self.id):
            self.current_job = best
            self.state = "moving"
