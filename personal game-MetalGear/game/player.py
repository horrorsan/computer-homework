import pygame
import math
from settings import *
from alg.m2_template_registry import template_registry


class Player:
    def __init__(self, pos):
        self.pos = list(pos)
        self.hp = PLAYER_MAX_HP
        self.radius = PLAYER_RADIUS
        self.speed = PLAYER_SPEED
        self.bullets = []
        self.shoot_cooldown = 0
        self.weapons = []
        self.current_index = 0
        self.stealth = False
        self.has_box = True
        self.ammo = {}

        self.dodge_active = False
        self.dodge_timer = 0.0
        self.dodge_cooldown = 0.0
        self.dodge_dx = 0.0
        self.dodge_dy = 0.0
        self.invulnerable = False

    def toggle_stealth(self):
        if self.has_box:
            self.stealth = not self.stealth

    def add_weapon(self, wid):
        """首次拾取 → 添加武器；已有该武器 → 若模板带 ammo，补弹药。"""
        tmpl = template_registry.get(wid, {})
        if wid not in self.weapons:
            self.weapons.append(wid)
            if "ammo" in tmpl:
                self.ammo[wid] = tmpl["ammo"]
            return True
        else:
            # 已有该武器：补充弹药
            if "ammo" in tmpl:
                self.ammo[wid] = self.ammo.get(wid, 0) + tmpl["ammo"]
            return True

    def set_weapon(self, index):
        if 0 <= index < len(self.weapons) and index != self.current_index:
            self.current_index = index
            self.shoot_cooldown = 0
            return True
        return False

    def current_weapon_id(self):
        if not self.weapons:
            return None
        if 0 <= self.current_index < len(self.weapons):
            return self.weapons[self.current_index]
        return self.weapons[0]

    def current_weapon(self):
        wid = self.current_weapon_id()
        if wid is None:
            return None
        return template_registry.get(wid)

    def try_dodge(self, mouse_pos, walls):
        if self.dodge_cooldown > 0 or self.dodge_active:
            return False
        dx = mouse_pos[0] - self.pos[0]
        dy = mouse_pos[1] - self.pos[1]
        l = math.hypot(dx, dy)
        if l < 1:
            return False
        self.dodge_dx = dx / l
        self.dodge_dy = dy / l
        self.dodge_active = True
        self.dodge_timer = DODGE_DURATION
        self.dodge_cooldown = DODGE_COOLDOWN
        self.invulnerable = True
        return True

    def _apply_dodge(self, dt, walls):
        self.dodge_timer -= dt
        dodge_speed = DODGE_DISTANCE / DODGE_DURATION
        nx = self.pos[0] + self.dodge_dx * dodge_speed * dt
        ny = self.pos[1] + self.dodge_dy * dodge_speed * dt
        rect = pygame.Rect(nx - self.radius, ny - self.radius,
                           self.radius * 2, self.radius * 2)
        collide = False
        for w in walls:
            if rect.colliderect(w):
                collide = True
                break
        if collide:
            self.dodge_active = False
            self.invulnerable = False
            self.dodge_timer = 0.0
        else:
            self.pos[0] = nx
            self.pos[1] = ny
            if self.dodge_timer <= 0:
                self.dodge_active = False
                self.invulnerable = False

    def move(self, keys, dt, walls):
        if self.dodge_cooldown > 0:
            self.dodge_cooldown -= dt
        if self.dodge_active:
            self._apply_dodge(dt, walls)
            return

        dx, dy = 0, 0
        if keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_s]:
            dy += 1
        if keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_d]:
            dx += 1
        if dx != 0 or dy != 0:
            l = math.hypot(dx, dy)
            dx /= l
            dy /= l

        sprinting = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        if self.stealth:
            speed = self.speed * STEALTH_SPEED_MULT
        elif sprinting:
            speed = self.speed * SPRINT_SPEED_MULT
        else:
            speed = self.speed

        nx = self.pos[0] + dx * speed * dt
        ny = self.pos[1] + dy * speed * dt
        rect = pygame.Rect(nx - self.radius, ny - self.radius,
                           self.radius * 2, self.radius * 2)
        collide = False
        for w in walls:
            if rect.colliderect(w):
                collide = True
                break
        if not collide:
            self.pos[0] = nx
            self.pos[1] = ny

    def shoot(self, mouse_pos, dt):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= dt
            return
        wid = self.current_weapon_id()
        if wid is None:
            return
        w = template_registry.get(wid)
        if w is None:
            return

        if wid in self.ammo and self.ammo[wid] <= 0:
            return

        dx = mouse_pos[0] - self.pos[0]
        dy = mouse_pos[1] - self.pos[1]
        l = math.hypot(dx, dy)
        if l < 1:
            return

        self.shoot_cooldown = w.get("cooldown", 0.25)
        if wid in self.ammo:
            self.ammo[wid] -= 1

        base_angle = math.atan2(dy, dx)
        pellets = w.get("pellets", 1)
        spread = math.radians(w.get("spread", 0))
        speed = w.get("speed", BULLET_SPEED)
        dmg = w.get("damage", 25)
        rng = w.get("range", 600)
        color = w.get("color", COLOR_BULLET)
        bullet_radius = 8 if wid == "rocket" else BULLET_RADIUS

        for i in range(pellets):
            if pellets == 1:
                offset = 0
            else:
                offset = spread * (i / (pellets - 1) - 0.5)
            angle = base_angle + offset
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.bullets.append({
                "pos": list(self.pos),
                "vx": vx,
                "vy": vy,
                "radius": bullet_radius,
                "dmg": dmg,
                "range": rng,
                "traveled": 0.0,
                "color": color,
                "weapon_id": wid,
            })

    def update_bullets(self, dt, walls, enemies):
        new_bullets = []
        for b in self.bullets:
            step = math.hypot(b["vx"], b["vy"]) * dt
            b["pos"][0] += b["vx"] * dt
            b["pos"][1] += b["vy"] * dt
            b["traveled"] += step
            if b["traveled"] > b.get("range", 600):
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
                continue

            hit_enemy = False
            for e in enemies:
                if e.alive and math.hypot(b["pos"][0] - e.pos[0],
                                         b["pos"][1] - e.pos[1]) < e.radius + b["radius"]:
                    e.take_damage(b.get("dmg", 25), self.pos, b.get("weapon_id"))
                    hit_enemy = True
                    break
            if not hit_enemy:
                new_bullets.append(b)
        self.bullets = new_bullets

    def take_damage(self, dmg):
        if self.invulnerable:
            return
        self.hp = max(0, self.hp - dmg)

    def heal(self, amount):
        self.hp = min(PLAYER_MAX_HP, self.hp + amount)

    def draw(self, screen):
        if self.stealth:
            cx, cy = int(self.pos[0]), int(self.pos[1])
            box = pygame.Rect(cx - 14, cy - 14, 28, 28)
            pygame.draw.rect(screen, (150, 110, 55), box)
            pygame.draw.rect(screen, (90, 60, 30), box, 2)
            pygame.draw.line(screen, (40, 25, 10),
                             (cx - 10, cy - 3), (cx + 10, cy - 3), 2)
            pygame.draw.line(screen, (90, 60, 30),
                             (cx - 14, cy - 8), (cx + 14, cy - 8), 2)
        else:
            if self.invulnerable:
                pygame.draw.circle(screen, (255, 255, 255),
                                   (int(self.pos[0]), int(self.pos[1])),
                                   self.radius + 6, 2)
            pygame.draw.circle(screen, COLOR_PLAYER,
                               (int(self.pos[0]), int(self.pos[1])), self.radius)
        for b in self.bullets:
            color = b.get("color", COLOR_BULLET)
            pygame.draw.circle(screen, color,
                               (int(b["pos"][0]), int(b["pos"][1])), b["radius"])