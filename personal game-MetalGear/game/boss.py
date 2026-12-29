import pygame
import math
import random
from settings import *


class MetalGearBoss:
    def __init__(self, pos, tile_size):
        self.pos = list(pos)
        self.origin = list(pos)
        self.tile_size = tile_size
        self.radius = 44

        self.max_hp = 5000
        self.hp = 5000
        self.alive = True

        self.speed = 35

        self.state = "idle"
        self.state_timer = 1.5
        self.current_attack = None

        self.attack_cd = 1.2
        self.cannon_cd = 0.0
        self.jump_cd = 0.0

        # 伤害（提高）
        self.shotgun_dmg = 18       # ← 原 15
        self.cannon_dmg = 70        # ← 原 50
        self.jump_dmg = 80          # ← 原 60
        self.jump_radius = 130

        self.bullets = []
        self.new_explosions = []
        self.pending_damage = 0

        self.is_jumping = False
        self.jump_start = None
        self.jump_target = None
        self.jump_progress = 0.0
        self.jump_total_time = 1.5
        self.jump_height_peak = 250
        self.jump_damage_applied = False

        self.hit_flash = 0.0
        self.stun_timer = 0.0

        # 霰弹连射状态
        self.burst_remaining = 0
        self.burst_timer = 0.0
        self.BURST_ROUNDS = 3          # 连射 3 轮
        self.BURST_INTERVAL = 0.25     # 每轮间隔 0.25s（跟手枪射速一致）
        self.BURST_PELLETS = 7         # 每轮 7 颗扇形
        self.BURST_SPREAD_DEG = 70     # 扇形角度

    def take_damage(self, dmg, attacker_pos=None, weapon_type=None):
        actual = dmg
        if self.stun_timer > 0 and weapon_type in ("pistol", "shotgun"):
            actual = int(dmg * STUN_DAMAGE_MULT)
        self.hp = max(0, self.hp - actual)
        self.hit_flash = 0.1

        if weapon_type == "rocket" and self.hp > 0:
            self.stun_timer = BOSS_STUN_TIME
            if self.is_jumping and self.jump_target:
                self.pos[0] = self.jump_target[0]
                self.pos[1] = self.jump_target[1]
                self.is_jumping = False
                self.state = "idle"
                self.state_timer = 0.5

        if self.hp <= 0:
            self.alive = False

    def update(self, player_pos, player_radius, walls, dt):
        self.pending_damage = 0
        self.new_explosions = []

        if self.hit_flash > 0:
            self.hit_flash -= dt

        if not self.alive:
            self._update_bullets(dt, walls)
            return

        if self.stun_timer > 0:
            self.stun_timer -= dt
            self._update_bullets(dt, walls)
            return

        if self.cannon_cd > 0:
            self.cannon_cd -= dt
        if self.jump_cd > 0:
            self.jump_cd -= dt

        if self.is_jumping:
            self._update_jump(dt, player_pos, player_radius)
            self._update_bullets(dt, walls)
            return

        if self.state == "idle":
            self.state_timer -= dt
            if self.state_timer <= 0:
                self._choose_action(player_pos)

        elif self.state == "move":
            dx = player_pos[0] - self.pos[0]
            dy = player_pos[1] - self.pos[1]
            d = math.hypot(dx, dy)
            if d > self.radius + 40:
                nx = self.pos[0] + (dx / d) * self.speed * dt
                ny = self.pos[1] + (dy / d) * self.speed * dt
                rect = pygame.Rect(nx - self.radius, ny - self.radius,
                                   self.radius * 2, self.radius * 2)
                collided = False
                for w in walls:
                    if rect.colliderect(w):
                        collided = True
                        break
                if not collided:
                    self.pos[0] = nx
                    self.pos[1] = ny
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = 0.5

        elif self.state == "attack_prep":
            self.state_timer -= dt
            if self.state_timer <= 0:
                if self.current_attack == "shotgun":
                    # 进入连射
                    self.state = "shotgun_burst"
                    self.burst_remaining = self.BURST_ROUNDS
                    self.burst_timer = 0.0     # 第一轮立即发射
                else:
                    self._execute_attack(player_pos)
                    self.state = "attack"
                    self.state_timer = 0.35

        elif self.state == "shotgun_burst":
            self.burst_timer -= dt
            if self.burst_timer <= 0:
                self._fire_shotgun_volley(player_pos)
                self.burst_remaining -= 1
                self.burst_timer = self.BURST_INTERVAL
                if self.burst_remaining <= 0:
                    self.state = "idle"
                    self.state_timer = self.attack_cd

        elif self.state == "attack":
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = self.attack_cd

        self._update_bullets(dt, walls)

    def _choose_action(self, player_pos):
        choices = ["shotgun", "shotgun", "move", "move"]
        if self.cannon_cd <= 0:
            choices.extend(["cannon", "cannon"])
        if self.jump_cd <= 0:
            choices.extend(["jump", "jump"])

        action = random.choice(choices)

        if action == "jump":
            self.current_attack = "jump"
            self.state = "attack_prep"
            self.state_timer = 0.9
        elif action == "cannon":
            self.current_attack = "cannon"
            self.state = "attack_prep"
            self.state_timer = 1.3
        elif action == "shotgun":
            self.current_attack = "shotgun"
            self.state = "attack_prep"
            self.state_timer = 0.4
        else:
            self.state = "move"
            self.state_timer = 2.0

    def _fire_shotgun_volley(self, player_pos):
        """连射中的一轮：朝玩家方向扇形发射 BURST_PELLETS 颗。"""
        base_angle = math.atan2(player_pos[1] - self.pos[1],
                                player_pos[0] - self.pos[0])
        n = self.BURST_PELLETS
        spread = math.radians(self.BURST_SPREAD_DEG)
        for i in range(n):
            offset = spread * (i / (n - 1) - 0.5)
            ang = base_angle + offset
            vx = math.cos(ang) * 380
            vy = math.sin(ang) * 380
            self.bullets.append({
                "pos": list(self.pos),
                "vx": vx, "vy": vy,
                "radius": 6,
                "dmg": self.shotgun_dmg,
                "color": (255, 150, 50),
                "life": 2.0,
                "explosive": False,
            })

    def _execute_attack(self, player_pos):
        if self.current_attack == "cannon":
            dx = player_pos[0] - self.pos[0]
            dy = player_pos[1] - self.pos[1]
            l = math.hypot(dx, dy) or 1
            vx = dx / l * 320
            vy = dy / l * 320
            self.bullets.append({
                "pos": list(self.pos),
                "vx": vx, "vy": vy,
                "radius": 16,
                "dmg": self.cannon_dmg,
                "color": (255, 80, 80),
                "life": 4.0,
                "explosive": True,
                "explode_radius": 100,
            })
            self.cannon_cd = 4.0
            self.attack_cd = 1.0

        elif self.current_attack == "jump":
            self.is_jumping = True
            self.jump_start = list(self.pos)
            self.jump_target = list(player_pos)
            self.jump_progress = 0.0
            self.jump_damage_applied = False
            self.jump_cd = 6.0

    def _update_jump(self, dt, player_pos, player_radius):
        self.jump_progress += dt / self.jump_total_time
        if self.jump_progress >= 1.0:
            self.pos[0] = self.jump_target[0]
            self.pos[1] = self.jump_target[1]
            if not self.jump_damage_applied:
                d = math.hypot(player_pos[0] - self.pos[0],
                               player_pos[1] - self.pos[1])
                if d < self.jump_radius + player_radius:
                    self.pending_damage = self.jump_dmg
                self.jump_damage_applied = True
            self.is_jumping = False
            self.state = "idle"
            self.state_timer = 1.2

    def _update_bullets(self, dt, walls):
        new_bullets = []
        for b in self.bullets:
            b["pos"][0] += b["vx"] * dt
            b["pos"][1] += b["vy"] * dt
            b["life"] -= dt
            if b["life"] <= 0:
                continue

            br = pygame.Rect(b["pos"][0] - b["radius"],
                             b["pos"][1] - b["radius"],
                             b["radius"] * 2, b["radius"] * 2)
            hit_wall = False
            for w in walls:
                if br.colliderect(w):
                    hit_wall = True
                    break
            if hit_wall:
                if b.get("explosive"):
                    self.new_explosions.append({
                        "pos": list(b["pos"]),
                        "radius": b.get("explode_radius", 100),
                        "dmg": b["dmg"] // 2,
                    })
                continue
            new_bullets.append(b)
        self.bullets = new_bullets

    def draw(self, screen):
        for b in self.bullets:
            pygame.draw.circle(screen, b["color"],
                               (int(b["pos"][0]), int(b["pos"][1])),
                               b["radius"])
            if b.get("explosive"):
                pygame.draw.circle(screen, (255, 255, 200),
                                   (int(b["pos"][0]), int(b["pos"][1])),
                                   b["radius"], 2)

        if self.is_jumping and self.jump_target:
            pygame.draw.circle(screen, (255, 200, 100),
                               (int(self.jump_target[0]),
                                int(self.jump_target[1])),
                               self.jump_radius, 2)
            pygame.draw.circle(screen, (100, 50, 50),
                               (int(self.jump_target[0]),
                                int(self.jump_target[1])), 30)

        draw_pos = list(self.pos)
        if self.is_jumping and self.jump_start and self.jump_target:
            t = min(1.0, self.jump_progress)
            sx, sy = self.jump_start
            tx, ty = self.jump_target
            px = sx + (tx - sx) * t
            py = sy + (ty - sy) * t
            height = self.jump_height_peak * (1 - (2 * t - 1) ** 2)
            py -= height
            draw_pos = [px, py]

        if self.alive:
            color = (200, 200, 200)
            if self.hit_flash > 0:
                color = (255, 150, 150)
            pygame.draw.circle(screen, color,
                               (int(draw_pos[0]), int(draw_pos[1])),
                               self.radius)
            pygame.draw.circle(screen, (255, 50, 50),
                               (int(draw_pos[0] - 15),
                                int(draw_pos[1] - 10)), 6)
            pygame.draw.circle(screen, (255, 50, 50),
                               (int(draw_pos[0] + 15),
                                int(draw_pos[1] - 10)), 6)

            if self.stun_timer > 0:
                pygame.draw.circle(screen, (100, 200, 255),
                                   (int(draw_pos[0]), int(draw_pos[1])),
                                   self.radius + 12, 4)
                for _ in range(6):
                    ang = random.uniform(0, 2 * math.pi)
                    r1 = self.radius
                    r2 = self.radius + random.uniform(15, 45)
                    x1 = draw_pos[0] + math.cos(ang) * r1
                    y1 = draw_pos[1] + math.sin(ang) * r1
                    x2 = draw_pos[0] + math.cos(ang) * r2
                    y2 = draw_pos[1] + math.sin(ang) * r2
                    pygame.draw.line(screen, (150, 220, 255),
                                     (x1, y1), (x2, y2), 2)