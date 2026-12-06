"""Константы и настройки проекта Steam Dwarf (клон Colony Base Builder на pygame-ce)."""

import pygame

# Окно
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Steam Dwarf"

# Чанки и мир
CHUNK_SIZE = 32          # тайлов по ширине и высоте
TILE_SIZE = 16           # пикселей на тайл
CHUNK_PIXELS = CHUNK_SIZE * TILE_SIZE

# Видимая область в тайлах
TILES_VISIBLE_W = SCREEN_WIDTH // TILE_SIZE + 2
TILES_VISIBLE_H = SCREEN_HEIGHT // TILE_SIZE + 2

# Цвета (RGBA-ready, используем RGB)
COLOR_BG = (20, 24, 30)
COLOR_GRASS = (110, 180, 90)
COLOR_DIRT = (150, 110, 70)
COLOR_STONE = (160, 160, 170)
COLOR_TREE = (60, 120, 60)
COLOR_WATER = (60, 130, 190)
COLOR_UI_PANEL = (40, 44, 52, 220)
COLOR_UI_TEXT = (230, 230, 230)
COLOR_COLONIST = (255, 120, 80)
COLOR_JOB = (255, 220, 80)

# Колонисты
COLONIST_SPEED = 40      # пикселей в секунду
COLONIST_SIZE = 12

# Типы тайловых блоков
TILE_AIR = 0
TILE_GRASS = 1
TILE_DIRT = 2
TILE_STONE = 3
TILE_TREE = 4
TILE_WATER = 5

TILE_NAMES = {
    TILE_AIR: "air",
    TILE_GRASS: "grass",
    TILE_DIRT: "dirt",
    TILE_STONE: "stone",
    TILE_TREE: "tree",
    TILE_WATER: "water",
}

TILE_COLORS = {
    TILE_AIR: COLOR_BG,
    TILE_GRASS: COLOR_GRASS,
    TILE_DIRT: COLOR_DIRT,
    TILE_STONE: COLOR_STONE,
    TILE_TREE: COLOR_TREE,
    TILE_WATER: COLOR_WATER,
}

# Direction vectors
DIRECTIONS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}

# Склад (фиксированный для прототипа, в тайловых координатах)
STOCKPILE_TX = 14
STOCKPILE_TY = 8
