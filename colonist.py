"""Колонисты: сущности с ролями, уровнями и простым ИИ."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
import math

from config import (
    COLONIST_SPEED, COLONIST_SIZE,
    STOCKPILE_TX, STOCKPILE_TY, TILE_SIZE,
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
    inventory: dict = field(default_factory=lambda: {"wood": 0, "stone": 0, "dirt": 0, "grass": 0})
    carried_item_id: Optional[int] = None
    carried_item_kind: Optional[int] = None
    _work_timer: float = field(default_factory=lambda: 0.0, init=False)

    def active_role(self) -> Optional[Role]:
        """Вернуть роль с уровнем > 0, если есть."""
        for r in self.roles:
            if r.level > 0:
                return r
        return None

    def distance_to(self, tx: float, ty: float) -> float:
        return math.hypot(self.x - tx, self.y - ty)

    def move_towards(self, tx: float, ty: float, dt: float) -> bool:
        """Движение к точке. Возвращает True, если достигли."""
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

    def _target_for_job_point(self, job: Job, world: World) -> Optional[tuple[float, float]]:
        """Вернуть целевую точку (пиксели) для задания."""
        if job.kind == "dig":
            return (job.target_x * TILE_SIZE + TILE_SIZE // 2,
                    job.target_y * TILE_SIZE + TILE_SIZE // 2)

        if job.kind == "haul":
            item = world.find_item(job.item_id) if job.item_id else None
            if item is None:
                return None
            return (item.x, item.y)

        if job.kind == "deliver":
            return (STOCKPILE_TX * TILE_SIZE + TILE_SIZE // 2,
                    STOCKPILE_TY * TILE_SIZE + TILE_SIZE // 2)

        return None

    def update(self, dt: float, world: World, job_board: JobBoard):
        """Базовый цикл ИИ колониста."""
        if self.state == "idle":
            self._pick_job(world, job_board)
        elif self.state == "moving":
            self._do_moving(dt, world, job_board)
        elif self.state == "working":
            self._do_working(dt, world, job_board)

    def _pick_job(self, world: World, job_board: JobBoard):
        """Взять подходящую задачу из доски."""
        # Если уже несем что-то, не берем новое задание
        if self.carried_item_id is not None:
            return

        available = job_board.get_available_jobs()
        if not available:
            return

        # Ближайшее подходящее задание
        best = None
        best_dist = float("inf")
        for job in available:
            target = self._target_for_job_point(job, world)
            if target is None:
                continue
            d = self.distance_to(target[0], target[1])
            if d < best_dist:
                best_dist = d
                best = job

        if best is not None and job_board.assign(best.id, self.id):
            self.current_job = best
            self.state = "moving"

    def _do_moving(self, dt: float, world: World, job_board: JobBoard):
        job = self.current_job
        if job is None:
            self.state = "idle"
            return

        target = self._target_for_job_point(job, world)
        if target is None:
            # цель исчезла (предмет подобран другим)
            job_board.unassign(job.id)
            self.current_job = None
            self.state = "idle"
            return

        reached = self.move_towards(target[0], target[1], dt)
        if reached:
            if job.kind == "dig":
                self.state = "working"
            elif job.kind == "haul":
                self.state = "working"  # подбираем предмет
            elif job.kind == "deliver":
                self.state = "working"  # складываем на склад

    def _do_working(self, dt: float, world: World, job_board: JobBoard):
        job = self.current_job
        if job is None:
            self.state = "idle"
            return

        self._work_timer += dt
        if self._work_timer < 1.0:
            return
        self._work_timer = 0.0

        if job.kind == "dig":
            world.destroy_tile(job.target_x, job.target_y)
            job_board.complete(job.id)
            self.current_job = None
            self.state = "idle"

        elif job.kind == "haul":
            item = world.find_item(job.item_id) if job.item_id else None
            if item is not None and not item.picked_up:
                item.picked_up = True
                self.carried_item_id = item.id
                self.carried_item_kind = item.kind
            # Переделываем текущее задание на доставку на склад
            job.kind = "deliver"
            job.target_x = STOCKPILE_TX
            job.target_y = STOCKPILE_TY
            job.item_id = self.carried_item_id
            self.state = "moving"

        elif job.kind == "deliver":
            if self.carried_item_id is not None and self.carried_item_kind is not None:
                world.remove_item(self.carried_item_id)
                kind_name = world.item_kind_name(self.carried_item_kind)
                self.inventory[kind_name] = self.inventory.get(kind_name, 0) + 1
                self.carried_item_id = None
                self.carried_item_kind = None
            job_board.complete(job.id)
            self.current_job = None
            self.state = "idle"

        else:
            self.state = "idle"
