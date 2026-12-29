import pygame
import math
from settings import *


class CodecScreen:
    """MGS 风格通信界面：顶部 CODEC + 频率 + 信号波 + 左右人像 + 打字机对白。"""

    def __init__(self, dialog, title="通信", frequency="140.85"):
        self.dialog = dialog
        self.title = title
        self.frequency = frequency
        self.current_line = 0
        self.chars_shown = 0
        self.char_timer = 0.0
        self.line_pause = 0.0
        self.done = False
        self.time = 0.0
        self.CHARS_PER_SEC = 30

    def skip(self):
        self.current_line = len(self.dialog)
        self.chars_shown = 0
        self.line_pause = 0.0
        self.done = True

    def update(self, dt):
        self.time += dt
        if self.done:
            return
        if self.line_pause > 0:
            self.line_pause -= dt
            return
        if self.current_line >= len(self.dialog):
            self.done = True
            return

        speaker, text = self.dialog[self.current_line]
        self.char_timer += dt
        step = 1.0 / self.CHARS_PER_SEC
        while self.char_timer >= step and self.chars_shown < len(text):
            self.char_timer -= step
            self.chars_shown += 1

        if self.chars_shown >= len(text):
            self.line_pause = 0.6
            self.current_line += 1
            self.chars_shown = 0

    def draw(self, screen):
        screen.fill((0, 0, 0))

        font_title = get_font(36)
        title = font_title.render(self.title, True, (0, 220, 100))
        tr = title.get_rect(center=(WIDTH // 2, 55))
        screen.blit(title, tr)

        font_freq = get_font(18)
        freq = font_freq.render(f"频率 {self.frequency}", True, (0, 180, 80))
        fr = freq.get_rect(center=(WIDTH // 2, 92))
        screen.blit(freq, fr)

        self._draw_wave(screen)

        speaker = None
        if self.current_line < len(self.dialog):
            speaker = self.dialog[self.current_line][0]

        self._draw_left_portrait(screen, active=(speaker == "Snake"))
        self._draw_right_portrait(screen, active=(speaker == "上校"))

        font = get_font(22)
        x_text = 290
        y = 200
        for i in range(len(self.dialog)):
            if i > self.current_line:
                break
            spk, text = self.dialog[i]
            if i < self.current_line:
                shown = text
            elif i == self.current_line:
                shown = text[:self.chars_shown]
            else:
                continue
            line = f"{spk}：" + shown
            color = (0, 255, 100) if spk == "Snake" else (140, 255, 170)
            t = font.render(line, True, color)
            screen.blit(t, (x_text, y))
            y += 42

        font_prompt = get_font(22)
        if self.done:
            text = "按空格继续"
            color = (220, 220, 220)
        else:
            text = "按空格跳过"
            color = (120, 120, 120)
        p = font_prompt.render(text, True, color)
        pr = p.get_rect(center=(WIDTH // 2, HEIGHT - 50))
        screen.blit(p, pr)

    def _draw_wave(self, screen):
        base_y = 135
        pts = []
        n = 100
        left = 280
        right = WIDTH - 280
        for i in range(n + 1):
            x = left + (right - left) * i / n
            y = base_y + math.sin(self.time * 6 + i * 0.35) * 10 * math.sin(i * 0.12 + self.time)
            pts.append((x, y))
        if len(pts) >= 2:
            pygame.draw.lines(screen, (0, 180, 80), False, pts, 2)

    def _draw_left_portrait(self, screen, active=False):
        cx, cy = 130, 380
        color = (60, 220, 120) if active else (30, 90, 50)
        pygame.draw.polygon(screen, color, [
            (cx - 90, cy + 230), (cx - 90, cy + 60),
            (cx - 35, cy + 35), (cx + 35, cy + 35),
            (cx + 90, cy + 60), (cx + 90, cy + 230)
        ])
        pygame.draw.rect(screen, color, (cx - 18, cy + 5, 36, 45))
        pygame.draw.ellipse(screen, color, (cx - 48, cy - 90, 96, 120))
        pygame.draw.rect(screen, (0, 255, 110) if active else (40, 140, 70),
                         (cx - 50, cy - 30, 100, 14))
        pygame.draw.circle(screen, (0, 0, 0), (cx - 18, cy - 55), 5)
        pygame.draw.circle(screen, (0, 0, 0), (cx + 18, cy - 55), 5)

    def _draw_right_portrait(self, screen, active=False):
        cx, cy = 970, 380
        color = (80, 240, 140) if active else (30, 90, 50)
        pygame.draw.polygon(screen, color, [
            (cx - 90, cy + 230), (cx - 90, cy + 60),
            (cx - 35, cy + 35), (cx + 35, cy + 35),
            (cx + 90, cy + 60), (cx + 90, cy + 230)
        ])
        pygame.draw.rect(screen, color, (cx - 18, cy + 5, 36, 45))
        pygame.draw.ellipse(screen, color, (cx - 48, cy - 90, 96, 120))
        pygame.draw.rect(screen, (0, 0, 0), (cx - 38, cy - 58, 32, 22), 3)
        pygame.draw.rect(screen, (0, 0, 0), (cx + 6, cy - 58, 32, 22), 3)
        pygame.draw.line(screen, (0, 0, 0), (cx - 6, cy - 47), (cx + 6, cy - 47), 3)