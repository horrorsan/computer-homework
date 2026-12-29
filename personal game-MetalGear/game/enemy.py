import pygame
import math
import random
from alg.m3_enemy_decision import enemy_decide
from alg.m4_pathfind import a_star
from settings import *


class Enemy:
    def __init__(self, pos, template, tile_size,
                 drop_id="heal_pickup", patrol_points=None):
        self.pos = list(pos)
        self.origin = list(pos)
        self.template = template
        self.tile_size = tile_size
        self.radius = ENEMY_RADIUS
        self.speed = ENEMY_SPEED
        self.view_angle = math.radians(ENEMY_VIEW_ANGLE)

        if patrol_points:
            p = patrol_points[0]
            px = p[0] * tile_size + tile_size / 2
            py = p[1] * tile_size + tile_size / 2
            self.dir = math.atan2(py - pos[1], px - pos[0])
        else:
            self.dir = 0

        self.state = "idle"
        self.path = []
        self.path_idx = 0
        self.path_goal = None

        self.search_timer = 0
        self.alive = True
        self.dropped = False
        self.hp = template["hp"]
        self.attack_cd = 0
        self.enemy_bullets = []

        self.drop_id = drop_id
        self.patrol_points = patrol_points or []
        self.patrol_idx = 0
        self.patrol_wait = 0.0

        # 受击后强制还击计时器
        self.alert_timer = 0.0

        # 追击之字形
        self.strafe_side = 1
        self.strafe_timer = 0.0

    def point_in_sector(self, px, py):
        dx = px - self.pos[0]
        dy = py - self.pos[1]
        if dx == 0 and dy == 0:
            return True
        ang = math.atan2(dy, dx)
        diff = abs(math.atan2(math.sin(ang - self.dir),
                              math.cos(ang - self.dir)))
        return diff < self.view_angle / 2

    def line_of_sight(self, p_pos, walls):
        s = pygame.Vector2(self.pos)
        e = pygame.Vector2(p_pos)
        for w in walls:
            if w.clipline(s, e):
                return False
        return True

    def take_damage(self, dmg, attacker_pos=None, weapon_type=None):
        self.hp -= dmg
        if attacker_pos is not None and self.hp > 0:
            self.alert_timer = 3.0
            self.dir = math.atan2(attacker_pos[1] - self.pos[1],
                                  attacker_pos[0] - self.pos[0])
            self.attack_cd = 0.0
        if self.hp <= 0:
            self.alive = False

    def _patrol(self, grid, dt):
        if self.patrol_wait > 0:
            self.patrol_wait -= dt
            return
        if self.path and self.path_idx < len(self.path):
            return

        target = self.patrol_points[self.patrol_idx]
        tx = target[0] * self.tile_size + self.tile_size / 2
        ty = target[1] * self.tile_size + self.tile_size / 2
        if math.hypot(tx - self.pos[0], ty - self.pos[1]) < 8:
            self.patrol_idx = (self.patrol_idx + 1) % len(self.patrol_points)
            self.patrol_wait = 0.6
            self.path = []
            self.path_goal = None
            return

        sx = int(self.pos[0] // self.tile_size)
        sy = int(self.pos[1] // self.tile_size)
        new_path = a_star(grid, (sx, sy), target)
        if new_path and len(new_path) > 1:
            self.path = new_path[1:]
            self.path_idx = 0
            self.path_goal = target

    def update(self, player_pos, walls, grid, dt, player_stealth=False):
        if not self.alive:
            self._update_bullets(dt, walls)
            return 0

        try:
            in_sector = self.point_in_sector(*player_pos)
            los = self.line_of_sight(player_pos, walls)

            # 纸箱完全隐身
            if player_stealth:
                in_sector = False

            # 受击还击：覆盖视野判定
            if self.alert_timer > 0:
                self.alert_timer -= dt
                self.state = "chase"
                can_see = los
            else:
                self.state = enemy_decide(self.pos, player_pos, in_sector, los, self.state)
                can_see = in_sector and los

            if self.state == "chase":
                self.dir = math.atan2(player_pos[1] - self.pos[1],
                                      player_pos[0] - self.pos[0])

                # ---------- 之字形走位 ----------
                # 每 0.3~0.6 秒切换"左侧/右侧"，目标点从玩家本身
                # 改为"玩家位置 + 侧向偏移"，敌人会拐弯追击。
                self.strafe_timer -= dt
                if self.strafe_timer <= 0:
                    self.strafe_timer = random.uniform(0.3, 0.6)
                    self.strafe_side = -self.strafe_side

                dx_p = player_pos[0] - self.pos[0]
                dy_p = player_pos[1] - self.pos[1]
                dist_p = math.hypot(dx_p, dy_p)
                if dist_p > 1:
                    nx, ny = dx_p / dist_p, dy_p / dist_p
                    # 垂直向量 × 侧向 ±1
                    px_, py_ = -ny * self.strafe_side, nx * self.strafe_side
                    # 偏移随距离缩放，远了偏移大，近了偏移小
                    strafe_amount = min(dist_p * 0.4, 60)
                    target_x = player_pos[0] + px_ * strafe_amount
                    target_y = player_pos[1] + py_ * strafe_amount
                else:
                    target_x, target_y = player_pos[0], player_pos[1]

                gx = int(target_x // self.tile_size)
                gy = int(target_y // self.tile_size)
                # 若目标格在墙里，回退到玩家格
                if not (0 <= gx < len(grid[0]) and 0 <= gy < len(grid)
                        and grid[gy][gx] == 0):
                    gx = int(player_pos[0] // self.tile_size)
                    gy = int(player_pos[1] // self.tile_size)

                need_new = (
                    self.path_goal != (gx, gy)
                    or not self.path
                    or self.path_idx >= len(self.path)
                )
                if need_new:
                    sx_ = int(self.pos[0] // self.tile_size)
                    sy_ = int(self.pos[1] // self.tile_size)
                    new_path = a_star(grid, (sx_, sy_), (gx, gy))
                    if new_path and len(new_path) > 1:
                        self.path = new_path[1:]
                        self.path_idx = 0
                        self.path_goal = (gx, gy)
                    else:
                        self.path = []
                        self.path_idx = 0

            elif self.state == "search":
                self.search_timer += dt
                self.dir += 0.8 * dt
                if self.search_timer > ENEMY_SEARCH_TIME:
                    self.state = "return"
                    self.search_timer = 0
                    gx = int(self.origin[0] // self.tile_size)
                    gy = int(self.origin[1] // self.tile_size)
                    sx = int(self.pos[0] // self.tile_size)
                    sy = int(self.pos[1] // self.tile_size)
                    new_path = a_star(grid, (sx, sy), (gx, gy))
                    if new_path and len(new_path) > 1:
                        self.path = new_path[1:]
                        self.path_idx = 0
                        self.path_goal = (gx, gy)

            elif self.state == "return":
                if math.hypot(self.pos[0] - self.origin[0],
                              self.pos[1] - self.origin[1]) < 10:
                    self.state = "idle"
                    self.path = []
                    self.path_goal = None

            elif self.state == "idle":
                if self.patrol_points:
                    self._patrol(grid, dt)
                else:
                    self.dir += 0.2 * dt

            if self.path and self.path_idx < len(self.path):
                t = self.path[self.path_idx]
                tx = t[0] * self.tile_size + self.tile_size / 2
                ty = t[1] * self.tile_size + self.tile_size / 2
                dx = tx - self.pos[0]
                dy = ty - self.pos[1]
                d = math.hypot(dx, dy)
                if d > 3:
                    if self.state != "chase":
                        self.dir = math.atan2(dy, dx)
                    self.pos[0] += (dx / d) * self.speed * dt
                    self.pos[1] += (dy / d) * self.speed * dt
                else:
                    self.path_idx += 1
                    if self.path_idx >= len(self.path):
                        self.path = []
                        self.path_idx = 0

            if can_see:
                self.attack_cd -= dt
                if self.attack_cd <= 0:
                    self.attack_cd = 1.0
                    dx = player_pos[0] - self.pos[0]
                    dy = player_pos[1] - self.pos[1]
                    dist = math.hypot(dx, dy)
                    if dist > 1:
                        bvx = dx / dist * 220
                        bvy = dy / dist * 220
                        self.enemy_bullets.append({
                            "pos": list(self.pos),
                            "vx": bvx,
                            "vy": bvy,
                            "radius": 5,
                            "dmg": self.template["damage"]
                        })

            self._update_bullets(dt, walls)

        except Exception as ex:
            print("[enemy.update] error:", ex)

        return 0

    def _update_bullets(self, dt, walls):
        new_bullets = []
        for b in self.enemy_bullets:
            b["pos"][0] += b["vx"] * dt
            b["pos"][1] += b["vy"] * dt
            br = pygame.Rect(b["pos"][0] - b["radius"], b["pos"][1] - b["radius"],
                             b["radius"] * 2, b["radius"] * 2)
            hit_wall = False
            for w in walls:
                if br.colliderect(w):
                    hit_wall = True
                    break
            if not hit_wall:
                new_bullets.append(b)
        self.enemy_bullets = new_bullets

    def _cast_ray(self, ang, walls, max_len):
        sx, sy = self.pos
        end_x = sx + math.cos(ang) * max_len
        end_y = sy + math.sin(ang) * max_len
        min_dist = max_len
        hit = (end_x, end_y)
        for w in walls:
            res = w.clipline((sx, sy), (end_x, end_y))
            if res:
                (x1, y1), (x2, y2) = res
                d1 = math.hypot(x1 - sx, y1 - sy)
                d2 = math.hypot(x2 - sx, y2 - sy)
                if d1 < d2:
                    d, hx, hy = d1, x1, y1
                else:
                    d, hx, hy = d2, x2, y2
                if d < min_dist:
                    min_dist = d
                    hit = (hx, hy)
        return hit

    def _compute_vision_polygon(self, walls):
        max_len = math.hypot(WIDTH, HEIGHT) + 100
        half_angle = self.view_angle / 2
        N = 40
        pts = [tuple(self.pos)]
        for i in range(N + 1):
            ang = self.dir - half_angle + self.view_angle * (i / N)
            pts.append(self._cast_ray(ang, walls, max_len))
        return pts

    def draw(self, screen, walls=None):
        if self.alive:
            try:
                if self.state == "chase":
                    c = (255, 60, 60, 60)
                elif self.state == "search":
                    c = (255, 200, 60, 60)
                else:
                    c = (60, 255, 60, 40)

                surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                if walls is not None:
                    poly = self._compute_vision_polygon(walls)
                else:
                    max_len = math.hypot(WIDTH, HEIGHT)
                    half = self.view_angle / 2
                    poly = [
                        tuple(self.pos),
                        (self.pos[0] + math.cos(self.dir - half) * max_len,
                         self.pos[1] + math.sin(self.dir - half) * max_len),
                        (self.pos[0] + math.cos(self.dir + half) * max_len,
                         self.pos[1] + math.sin(self.dir + half) * max_len),
                    ]
                if len(poly) >= 3:
                    pygame.draw.polygon(surf, c, poly)
                screen.blit(surf, (0, 0))
            except Exception as ex:
                print("[enemy.draw] view error:", ex)

            pygame.draw.circle(screen, COLOR_ENEMY,
                               (int(self.pos[0]), int(self.pos[1])), self.radius)
            pygame.draw.line(screen, (255, 0, 0), self.pos,
                             (self.pos[0] + math.cos(self.dir) * 25,
                              self.pos[1] + math.sin(self.dir) * 25), 2)

        for b in self.enemy_bullets:
            pygame.draw.circle(screen, (255, 80, 80),
                               (int(b["pos"][0]), int(b["pos"][1])), b["radius"])