"""Мир: чанки 32x32, тайлы, разрушаемый ландшафт."""

import random
from typing import Dict, Tuple, Optional
from config import (
    CHUNK_SIZE, TILE_SIZE, TILE_AIR, TILE_GRASS, TILE_DIRT,
    TILE_STONE, TILE_TREE, TILE_WATER,
)
from item import Item

TileCoord = Tuple[int, int]   # (tx, ty) в тайлах
ChunkCoord = Tuple[int, int]  # (cx, cy) в чанках


def chunk_of(tx: int, ty: int) -> ChunkCoord:
    """Вернуть координаты чанка, содержащего тайл (tx, ty)."""
    return (tx // CHUNK_SIZE, ty // CHUNK_SIZE)


def local_of(tx: int, ty: int) -> TileCoord:
    """Вернуть локальные координаты тайла внутри чанка."""
    return (tx % CHUNK_SIZE, ty % CHUNK_SIZE)


class World:
    """Хранит чанки в словаре. Позволяет читать/писать тайл по глобальным координатам."""

    def __init__(self, seed: Optional[int] = None):
        self.chunks: Dict[ChunkCoord, Dict[TileCoord, int]] = {}
        self.rng = random.Random(seed)
        self.ground_items: list[Item] = []
        self._item_id = 1
        self._generate_starter_area()

    def _generate_starter_area(self):
        """Генерирует стартовую зону: поверхность из травы/земли, под землей камень и руда."""
        for cx in range(-2, 3):
            for cy in range(2, 8):
                self._generate_chunk(cx, cy)

    def _generate_chunk(self, cx: int, cy: int):
        chunk: Dict[TileCoord, int] = {}
        surface_y = 6 + self.rng.randint(-1, 1)  # линия поверхности внутри чанка
        for lx in range(CHUNK_SIZE):
            for ly in range(CHUNK_SIZE):
                gy = cy * CHUNK_SIZE + ly
                if gy < surface_y:
                    # под землей
                    if gy > surface_y + 4:
                        tile = TILE_STONE if self.rng.random() < 0.8 else TILE_DIRT
                    else:
                        tile = TILE_DIRT
                elif gy == surface_y:
                    tile = TILE_GRASS if self.rng.random() < 0.7 else TILE_DIRT
                else:
                    tile = TILE_AIR
                    # иногда дерево на поверхности
                    if gy == surface_y - 1 and self.rng.random() < 0.15:
                        tile = TILE_TREE
                chunk[(lx, ly)] = tile
        self.chunks[(cx, cy)] = chunk

    def get_tile(self, tx: int, ty: int) -> int:
        cx, cy = chunk_of(tx, ty)
        lx, ly = local_of(tx, ty)
        chunk = self.chunks.get((cx, cy))
        if chunk is None:
            return TILE_AIR
        return chunk.get((lx, ly), TILE_AIR)

    def set_tile(self, tx: int, ty: int, tile: int):
        cx, cy = chunk_of(tx, ty)
        lx, ly = local_of(tx, ty)
        if (cx, cy) not in self.chunks:
            self.chunks[(cx, cy)] = {}
        self.chunks[(cx, cy)][(lx, ly)] = tile

    def destroy_tile(self, tx: int, ty: int):
        tile = self.get_tile(tx, ty)
        self.set_tile(tx, ty, TILE_AIR)
        if tile in (TILE_GRASS, TILE_DIRT, TILE_STONE, TILE_TREE):
            self.drop_item(tile, tx, ty)

    def drop_item(self, kind: int, tx: int, ty: int) -> Item:
        """Опустить предмет в центр тайла (tx, ty)."""
        item = Item(
            id=self._item_id,
            kind=kind,
            x=tx * TILE_SIZE + TILE_SIZE // 2,
            y=ty * TILE_SIZE + TILE_SIZE // 2,
        )
        self._item_id += 1
        self.ground_items.append(item)
        return item

    def remove_item(self, item_id: int) -> bool:
        for i, it in enumerate(self.ground_items):
            if it.id == item_id and not it.picked_up:
                self.ground_items.pop(i)
                return True
        return False

    def find_item(self, item_id: int) -> Optional[Item]:
        """Найти не подобраный предмет по id."""
        for it in self.ground_items:
            if it.id == item_id and not it.picked_up:
                return it
        return None

    def find_items_near(self, px: float, py: float, radius: float = 10.0) -> list[Item]:
        """Вернуть не подобраные предметы в радиусе radius пикселей от (px, py)."""
        result = []
        for it in self.ground_items:
            if it.picked_up:
                continue
            if ((it.x - px) ** 2 + (it.y - py) ** 2) ** 0.5 <= radius:
                result.append(it)
        return result

    def item_kind_name(self, kind: int) -> str:
        from item import RESOURCE_NAMES
        return RESOURCE_NAMES.get(kind, "item")

    def visible_range(self, screen_w: int, screen_h: int, offset_x: int, offset_y: int):
        """Диапазон глобальных тайлов, попадающих в экран (с запасом 1 тайл)."""
        start_tx = offset_x // TILE_SIZE - 1
        end_tx = (offset_x + screen_w) // TILE_SIZE + 1
        start_ty = offset_y // TILE_SIZE - 1
        end_ty = (offset_y + screen_h) // TILE_SIZE + 1
        return start_tx, end_tx, start_ty, end_ty
