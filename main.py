"""Steam Dwarf — прототип colony base builder на pygame-ce.

Управление:
- WASD / стрелочки — перемещение камеры
- ЛКМ на тайле — добавить задачу «разрушить тайл»
- ESC — выход
"""

import sys
import pygame

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, COLOR_BG, COLOR_UI_TEXT,
    COLOR_COLONIST, COLOR_JOB, TILE_SIZE, TILE_AIR, TILE_GRASS,
    TILE_DIRT, TILE_STONE, TILE_TREE, TILE_WATER, TILE_COLORS,
    COLONIST_SIZE, STOCKPILE_TX, STOCKPILE_TY,
)
from world import World, chunk_of
from colonist import Colonist, Role
from job_board import JobBoard


def draw_tile(surface, tx, ty, tile, ox, oy):
    px = tx * TILE_SIZE - ox
    py = ty * TILE_SIZE - oy
    if -TILE_SIZE <= px <= SCREEN_WIDTH and -TILE_SIZE <= py <= SCREEN_HEIGHT:
        color = TILE_COLORS.get(tile, COLOR_BG)
        pygame.draw.rect(surface, color, (px, py, TILE_SIZE, TILE_SIZE))
        # лёгкая сетка
        pygame.draw.rect(surface, (30, 30, 35), (px, py, TILE_SIZE, TILE_SIZE), 1)


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 16)

    world = World(seed=42)
    job_board = JobBoard()

    # камера
    cam_x = 0.0
    cam_y = 0.0
    cam_speed = 200.0

    # колонисты
    colonists = [
        Colonist(id=1, x=200.0, y=200.0, roles=[Role("miner", 1), Role("woodcutter", 0)]),
        Colonist(id=2, x=240.0, y=200.0, roles=[Role("builder", 1), Role("miner", 0)]),
        Colonist(id=3, x=200.0, y=240.0, roles=[Role("cook", 1), Role("farmer", 0)]),
    ]

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        # --- события ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                tx = int((mx + cam_x) // TILE_SIZE)
                ty = int((my + cam_y) // TILE_SIZE)
                tile = world.get_tile(tx, ty)
                if tile != TILE_AIR:
                    job_board.add_job("dig", tx, ty, priority=1)

        # --- камера ---
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            cam_x -= cam_speed * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            cam_x += cam_speed * dt
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            cam_y -= cam_speed * dt
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            cam_y += cam_speed * dt

        # --- логика ---
        for c in colonists:
            c.update(dt, world, job_board)

        # авто-создание задач на сбор (haul) для новых предметов на земле
        for it in world.ground_items:
            if it.picked_up:
                continue
            exists = any(j.item_id == it.id and not j.completed for j in job_board._jobs)
            if not exists:
                tx = int(it.x // TILE_SIZE)
                ty = int(it.y // TILE_SIZE)
                job_board.add_job("haul", tx, ty, priority=2, item_id=it.id)

        # --- отрисовка ---
        screen.fill(COLOR_BG)

        # мир (только видимые чанки)
        start_tx, end_tx, start_ty, end_ty = world.visible_range(
            SCREEN_WIDTH, SCREEN_HEIGHT, int(cam_x), int(cam_y)
        )
        for ty in range(start_ty, end_ty + 1):
            for tx in range(start_tx, end_tx + 1):
                tile = world.get_tile(tx, ty)
                if tile != TILE_AIR:
                    draw_tile(screen, tx, ty, tile, int(cam_x), int(cam_y))

        # склад
        spx = STOCKPILE_TX * TILE_SIZE - int(cam_x)
        spy = STOCKPILE_TY * TILE_SIZE - int(cam_y)
        pygame.draw.rect(screen, (90, 90, 110), (spx, spy, TILE_SIZE, TILE_SIZE))
        pygame.draw.rect(screen, (200, 200, 210), (spx, spy, TILE_SIZE, TILE_SIZE), 2)

        # предметы на земле
        for it in world.ground_items:
            if it.picked_up:
                continue
            px = it.x - int(cam_x)
            py = it.y - int(cam_y)
            if -16 <= px <= SCREEN_WIDTH and -16 <= py <= SCREEN_HEIGHT:
                pygame.draw.circle(screen, it.color, (int(px), int(py)), 4)

        # выделение таyla под мышкой
        mx, my = pygame.mouse.get_pos()
        mtx = int((mx + cam_x) // TILE_SIZE)
        mty = int((my + cam_y) // TILE_SIZE)
        if world.get_tile(mtx, mty) != TILE_AIR:
            px = mtx * TILE_SIZE - int(cam_x)
            py = mty * TILE_SIZE - int(cam_y)
            pygame.draw.rect(screen, COLOR_JOB, (px, py, TILE_SIZE, TILE_SIZE), 2)

        # колонисты
        for c in colonists:
            cx_px = int(c.x - cam_x)
            cy_px = int(c.y - cam_y)
            pygame.draw.circle(screen, COLOR_COLONIST, (cx_px, cy_px), COLONIST_SIZE // 2)
            pygame.draw.circle(screen, (255, 255, 255), (cx_px, cy_px), COLONIST_SIZE // 2, 1)
            if c.current_job:
                pygame.draw.line(screen, COLOR_JOB, (cx_px, cy_px),
                                 (c.current_job.target_x * TILE_SIZE - int(cam_x) + TILE_SIZE // 2,
                                  c.current_job.target_y * TILE_SIZE - int(cam_y) + TILE_SIZE // 2), 1)

        # UI
        info = font.render(
            f"Cam: ({int(cam_x)},{int(cam_y)})  "
            f"Tiles: ({mtx},{mty})  "
            f"Jobs: {len(job_board._jobs)}  "
            f"Colonists: {len(colonists)}",
            True, COLOR_UI_TEXT,
        )
        screen.blit(info, (10, 10))
        hint = font.render("ЛКМ на тайле — задача на разрушение | WASD — камера | ESC — выход", True, COLOR_UI_TEXT)
        screen.blit(hint, (10, SCREEN_HEIGHT - 24))

        inv = colonists[0].inventory
        inv_text = " | ".join(f"{k}:{v}" for k, v in inv.items() if v > 0) or "пусто"
        inv_surf = font.render(f"Инв колона 1: {inv_text}", True, COLOR_UI_TEXT)
        screen.blit(inv_surf, (10, SCREEN_HEIGHT - 48))

        # отладочная инфа о job board справа
        dbg = job_board.debug_list()
        for i, line in enumerate(dbg.splitlines()):
            surf = font.render(line, True, COLOR_UI_TEXT)
            screen.blit(surf, (SCREEN_WIDTH - 260, 10 + i * 18))

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
