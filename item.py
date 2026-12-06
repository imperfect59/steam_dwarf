"""Предметы на земле (ресурсы, дроп с разрушенных тайл)."""

from dataclasses import dataclass

from config import (
    TILE_GRASS, TILE_DIRT, TILE_STONE, TILE_TREE,
)

RESOURCE_NAMES = {
    TILE_GRASS: "grass",
    TILE_DIRT: "dirt",
    TILE_STONE: "stone",
    TILE_TREE: "wood",
}

RESOURCE_COLORS = {
    TILE_GRASS: (110, 180, 90),
    TILE_DIRT: (150, 110, 70),
    TILE_STONE: (160, 160, 170),
    TILE_TREE: (60, 120, 60),
}


@dataclass
class Item:
    id: int
    kind: int          # tile type (TILE_*)
    x: float           # пиксели (центр предмета)
    y: float
    amount: int = 1
    picked_up: bool = False

    @property
    def name(self) -> str:
        return RESOURCE_NAMES.get(self.kind, "item")

    @property
    def color(self):
        return RESOURCE_COLORS.get(self.kind, (200, 200, 200))
