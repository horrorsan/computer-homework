import pygame
import math
from alg.m1_item_instance_manager import ItemInstanceManager
from alg.m2_template_registry import template_registry
from game.enemy import Enemy
from game.player import Player
from game.inventory_logic import Inventory
from settings import *

MAP = [
    "##################################",
    "#................................#",
    "#................................#",
    "#...########....########....####.#",
    "#...#......#....#......#....#....#",
    "#...#......#....#......#....#....#",
    "#...#......#....#......#....#....#",
    "#...###..###....###..###....#....#",
    "#................................#",
    "#................................#",
    "#...########....########....####.#",
    "#...#......#....#......#....#....#",
    "#...#......#....#......#....#....#",
    "#...#......#....#......#....#....#",
    "#...###..###....###..###....#....#",
    "#................................#",
    "#................................#",
    "#................................#",
    "#................................#",
    "#................................#",
    "##################################",
]


class GameWorld:
    def __init__(self):
        self._build_map()

        # 出生点：左上角小房间 (7, 5)
        start_gx, start_gy = 7, 5
        self.player = Player((start_gx * TILE_SIZE + TILE_SIZE // 2,
                              start_gy * TILE_SIZE + TILE_SIZE // 2))

        # (出生格子, 巡逻点, 掉落模板 id)
        enemy_configs = [
            ((8, 8),   [(4, 8), (12, 8)],    "pistol_pickup"),   # 左侧走廊 → 手枪
            ((14, 8),  [(14, 8), (22, 8)],   "shotgun_pickup"),  # 中间走廊 → 霰弹枪
            ((17, 1),  [(3, 1), (30, 1)],    "heal_pickup"),     # 上方走廊 → 回血
            ((28, 17), [(24, 17), (31, 17)], "heal_pickup"),     # 右下角 → 回血
        ]
        self.enemies = []
        for (gx, gy), patrol, drop in enemy_configs:
            pos = [gx * TILE_SIZE + TILE_SIZE // 2,
                   gy * TILE_SIZE + TILE_SIZE // 2]
            self.enemies.append(
                Enemy(pos, template_registry["enemy"], TILE_SIZE,
                      drop_id=drop, patrol_points=patrol)
            )

        self.item_mgr = ItemInstanceManager()
        self.inventory = Inventory()
        self.template_reg = template_registry

    def _build_map(self):
        self.grid_h = len(MAP)
        self.grid_w = len(MAP[0])
        self.grid = [[1 if MAP[y][x] == '#' else 0
                      for x in range(self.grid_w)]
                     for y in range(self.grid_h)]
        self.walls = []
        for y in range(self.grid_h):
            x = 0
            while x < self.grid_w:
                if self.grid[y][x] == 1:
                    start = x
                    while x < self.grid_w and self.grid[y][x] == 1:
                        x += 1
                    self.walls.append(pygame.Rect(
                        start * TILE_SIZE, y * TILE_SIZE,
                        (x - start) * TILE_SIZE, TILE_SIZE))
                else:
                    x += 1

    def update(self, dt, keys, mouse_pos, want_shoot,
               box_pressed=False, melee_pressed=False, dodge_pressed=False,
               f_pressed=False):
        digit_keys = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]
        for i in range(min(len(self.player.weapons), 4)):
            if keys[digit_keys[i]]:
                self.player.set_weapon(i)

        if box_pressed:
            self.player.toggle_stealth()
        if dodge_pressed:
            self.player.try_dodge(mouse_pos, self.walls)
        if melee_pressed:
            self._try_melee()

        self.player.move(keys, dt, self.walls)
        if want_shoot:
            self.player.shoot(mouse_pos, dt)

        self.player.update_bullets(dt, self.walls, self.enemies)

        for e in self.enemies:
            e.update(self.player.pos, self.walls, self.grid, dt,
                     player_stealth=self.player.stealth)
            for b in list(e.enemy_bullets):
                if math.hypot(b["pos"][0] - self.player.pos[0],
                              b["pos"][1] - self.player.pos[1]) < self.player.radius + b["radius"]:
                    self.player.take_damage(b["dmg"])
                    if b in e.enemy_bullets:
                        e.enemy_bullets.remove(b)

        for e in self.enemies:
            if not e.alive and not getattr(e, "dropped", False):
                e.dropped = True
                try:
                    self.item_mgr.spawn_item(e.drop_id, e.pos, self.template_reg)
                except Exception as ex:
                    print("[game_world] spawn_item error:", ex)

        picks = self.item_mgr.get_pickup_in_range(self.player.pos, 22)
        for it in picks:
            t = it["template"]
            ttype = t.get("type", "")
            if ttype == "heal":
                self.player.heal(t["heal"])
                self.inventory.add_item(t["name"])
            elif ttype == "weapon_pickup":
                wid = t["weapon_id"]
                self.player.add_weapon(wid)
                self.inventory.add_item(t["name"])
            else:
                if "heal" in t:
                    self.player.heal(t["heal"])
                self.inventory.add_item(t.get("name", "?"))
            self.item_mgr.remove_item(it)

    def _try_melee(self):
        """玩家在敌人后方半圆且距离 < 60px → 秒杀。"""
        max_range = 60
        best = None
        best_dist = max_range + 1
        for e in self.enemies:
            if not e.alive:
                continue
            dx = self.player.pos[0] - e.pos[0]
            dy = self.player.pos[1] - e.pos[1]
            dist = math.hypot(dx, dy)
            if dist > max_range or dist < 1:
                continue
            # 敌人朝向（单位向量）· 敌人→玩家方向 = dot
            # dot < 0 → 玩家在敌人后方半圆
            fx = math.cos(e.dir)
            fy = math.sin(e.dir)
            dot = (dx / dist) * fx + (dy / dist) * fy
            if dot < 0 and dist < best_dist:
                best = e
                best_dist = dist
        if best is not None:
            best.alive = False
            print(f"[melee] takedown! dist={best_dist:.1f}")
            return True
        return False

    def draw(self, screen):
        for w in self.walls:
            pygame.draw.rect(screen, COLOR_WALL, w)
        self.item_mgr.draw_all(screen)
        for e in self.enemies:
            e.draw(screen, self.walls)
        self.player.draw(screen)