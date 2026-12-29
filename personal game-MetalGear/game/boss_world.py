import pygame
import math
from game.boss import MetalGearBoss
from game.player import Player
from alg.m1_item_instance_manager import ItemInstanceManager
from alg.m2_template_registry import template_registry
from game.inventory_logic import Inventory
from settings import *

BOSS_MAP = [
    "##################################",
    "#................................#",
    "#................................#",
    "#................................#",
    "#................................#",
    "#.....##..............##.........#",
    "#.....##..............##.........#",
    "#................................#",
    "#................................#",
    "#................................#",
    "#............##..##..............#",
    "#............##..##..............#",
    "#................................#",
    "#................................#",
    "#................................#",
    "#.....##..............##.........#",
    "#.....##..............##.........#",
    "#................................#",
    "#................................#",
    "#................................#",
    "##################################",
]


class BossWorld:
    def __init__(self, player=None):
        self._build_map()

        start_gx, start_gy = 4, 10
        start_pos = [start_gx * TILE_SIZE + TILE_SIZE // 2,
                     start_gy * TILE_SIZE + TILE_SIZE // 2]

        if player is not None:
            self.player = player
            self.player.pos = list(start_pos)
            self.player.hp = PLAYER_MAX_HP
            self.player.stealth = False
            self.player.dodge_active = False
            self.player.dodge_timer = 0.0
            self.player.dodge_cooldown = 0.0
            self.player.dodge_dx = 0.0
            self.player.dodge_dy = 0.0
            self.player.invulnerable = False
            self.player.bullets = []
            self.player.shoot_cooldown = 0
            if "pistol" not in self.player.weapons:
                self.player.add_weapon("pistol")
            if "shotgun" not in self.player.weapons:
                self.player.add_weapon("shotgun")
            self.player.current_index = 0
        else:
            self.player = Player(start_pos)
            self.player.add_weapon("pistol")
            self.player.add_weapon("shotgun")

        boss_gx, boss_gy = 27, 10
        boss_pos = [boss_gx * TILE_SIZE + TILE_SIZE // 2,
                    boss_gy * TILE_SIZE + TILE_SIZE // 2]
        self.boss = MetalGearBoss(boss_pos, TILE_SIZE)

        self.inventory = Inventory()
        self.item_mgr = ItemInstanceManager()
        self.template_reg = template_registry
        self.explosions = []

        self.chests = [
            {"pos": [2 * TILE_SIZE + 16, 2 * TILE_SIZE + 16],
             "opened": False, "content": "rocket_pickup"},
            {"pos": [2 * TILE_SIZE + 16, 18 * TILE_SIZE + 16],
             "opened": False, "content": "rocket_pickup"},
            {"pos": [31 * TILE_SIZE + 16, 2 * TILE_SIZE + 16],
             "opened": False, "content": "rocket_pickup"},
            {"pos": [31 * TILE_SIZE + 16, 18 * TILE_SIZE + 16],
             "opened": False, "content": "rocket_pickup"},
        ]

    def _build_map(self):
        self.grid_h = len(BOSS_MAP)
        self.grid_w = len(BOSS_MAP[0])
        self.grid = [[1 if BOSS_MAP[y][x] == '#' else 0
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

    def _try_melee(self):
        return False

    def _try_open_chest(self):
        for c in self.chests:
            if c["opened"]:
                continue
            d = math.hypot(c["pos"][0] - self.player.pos[0],
                           c["pos"][1] - self.player.pos[1])
            if d < CHEST_INTERACT_RANGE:
                c["opened"] = True
                if c["content"] == "rocket_pickup":
                    self.player.add_weapon("rocket")
                    print("[箱子] +1 火箭弹 (共 %d)" %
                          self.player.ammo.get("rocket", 0))
                elif c["content"] == "heal_pickup":
                    self.player.heal(30)
                    print("[箱子] 获得医疗包")
                return True
        return False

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
        if f_pressed:
            self._try_open_chest()

        self.player.move(keys, dt, self.walls)
        if want_shoot:
            self.player.shoot(mouse_pos, dt)

        self.player.update_bullets(dt, self.walls, [self.boss])
        self.boss.update(self.player.pos, self.player.radius, self.walls, dt)

        if self.boss.pending_damage > 0:
            self.player.take_damage(self.boss.pending_damage)

        for b in list(self.boss.bullets):
            d = math.hypot(b["pos"][0] - self.player.pos[0],
                           b["pos"][1] - self.player.pos[1])
            if d < self.player.radius + b["radius"]:
                self.player.take_damage(b["dmg"])
                if b in self.boss.bullets:
                    self.boss.bullets.remove(b)

        for exp in self.boss.new_explosions:
            d = math.hypot(exp["pos"][0] - self.player.pos[0],
                           exp["pos"][1] - self.player.pos[1])
            if d < exp["radius"]:
                self.player.take_damage(exp["dmg"])
            self.explosions.append({
                "pos": list(exp["pos"]),
                "radius": exp["radius"],
                "timer": 0.4,
                "max_timer": 0.4,
            })

        for e in self.explosions:
            e["timer"] -= dt
        self.explosions = [e for e in self.explosions if e["timer"] > 0]

    def _draw_chests(self, screen):
        font = get_font(16)
        for c in self.chests:
            if c["opened"]:
                continue
            cx, cy = int(c["pos"][0]), int(c["pos"][1])
            box = pygame.Rect(cx - 18, cy - 18, 36, 36)
            pygame.draw.rect(screen, (100, 80, 40), box)
            pygame.draw.rect(screen, (180, 150, 80), box, 3)
            pygame.draw.line(screen, (60, 40, 20),
                             (cx - 18, cy), (cx + 18, cy), 2)
            pygame.draw.line(screen, (60, 40, 20),
                             (cx, cy - 18), (cx, cy + 18), 2)
            d = math.hypot(c["pos"][0] - self.player.pos[0],
                           c["pos"][1] - self.player.pos[1])
            if d < CHEST_INTERACT_RANGE:
                text = font.render("[F] 开箱", True, (255, 255, 255))
                tr = text.get_rect(center=(cx, cy - 32))
                screen.blit(text, tr)

    def draw(self, screen):
        for w in self.walls:
            pygame.draw.rect(screen, COLOR_WALL, w)

        for exp in self.explosions:
            t = exp["timer"] / exp["max_timer"]
            r = int(exp["radius"] * (1 - t * 0.5))
            if r > 0:
                pygame.draw.circle(screen, (255, 200, 100),
                                   (int(exp["pos"][0]), int(exp["pos"][1])),
                                   r, 3)
                pygame.draw.circle(screen, (255, 100, 50),
                                   (int(exp["pos"][0]), int(exp["pos"][1])),
                                   r, 1)

        self._draw_chests(screen)
        self.boss.draw(screen)
        self.player.draw(screen)