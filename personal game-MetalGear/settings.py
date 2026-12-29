import os
import pygame

TILE_SIZE = 32
WIDTH = 1100
HEIGHT = 700
FPS = 60

PLAYER_SPEED = 180
PLAYER_RADIUS = 12
PLAYER_MAX_HP = 100

ENEMY_SPEED = 120
ENEMY_RADIUS = 14

ENEMY_VIEW_ANGLE = 90
ENEMY_SEARCH_TIME = 3.0

STEALTH_SPEED_MULT = 0.5
BOX_HIDE_RANGE = 60

SPRINT_SPEED_MULT = 1.5
DODGE_DURATION = 0.2
DODGE_DISTANCE = 120
DODGE_COOLDOWN = 0.8

# ---------- Boss / 箱子 ----------
BOSS_STUN_TIME = 4.0          # 火箭筒命中后 Boss 瘫痪时长
STUN_DAMAGE_MULT = 2.0        # 瘫痪期间手枪/霰弹伤害倍率
CHEST_INTERACT_RANGE = 60     # 靠近箱子可以按 F 交互

BULLET_SPEED = 450
BULLET_RADIUS = 4

COLOR_WALL = (80, 80, 80)
COLOR_PLAYER = (60, 140, 255)
COLOR_ENEMY = (220, 220, 220)
COLOR_BULLET = (255, 255, 60)
COLOR_HEAL = (20, 200, 20)

_font_cache = {}
_FONT_FILES = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/simsun.ttc",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
]


def get_font(size=22):
    key = size
    if key in _font_cache:
        return _font_cache[key]
    pygame.font.init()
    font = None
    for path in _FONT_FILES:
        if os.path.exists(path):
            try:
                font = pygame.font.Font(path, size)
                break
            except Exception:
                continue
    if font is None:
        font = pygame.font.Font(None, size)
    _font_cache[key] = font
    return font