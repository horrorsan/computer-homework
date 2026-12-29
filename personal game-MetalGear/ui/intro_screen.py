import pygame
from settings import *


class IntroScreen:
    def __init__(self):
        self.dialog = [
            ("Snake", "上校，这里是 Snake。我已潜入。"),
            ("上校", "合金装备就藏在这座基地里。"),
            ("上校", "没有武器。用纸箱潜行，避开敌人的视线。"),
            ("Snake", "用箱子？你在开玩笑吗？"),
            ("上校", "这是潜行科技的最高技术结晶，不要小看它。"),
            ("上校", "从背后偷袭一名守卫，夺走他的枪。"),
            ("Snake", "明白。开始静默行动。"),
        ]
        self.current_line = 0
        self.chars_shown = 0
        self.char_timer = 0.0
        self.line_pause = 0.0
        self.done = False
        self.time = 0.0
        self.CHARS_PER_SEC = 25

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
            self.line_pause = 0.7
            self.current_line += 1
            self.chars_shown = 0

    def draw(self, screen):
        screen.fill((0, 0, 0))

        speaker = None
        if self.current_line < len(self.dialog):
            speaker = self.dialog[self.current_line][0]

        self._draw_left_portrait(screen, active=(speaker == "Snake"))
        self._draw_right_portrait(screen, active=(speaker == "上校"))

        font_title = get_font(40)
        title = font_title.render("METAL GEAR", True, (0, 255, 110))
        tr = title.get_rect(center=(WIDTH // 2, 70))
        screen.blit(title, tr)
        font_sub = get_font(20)
        sub = font_sub.render("战术谍报动作游戏", True, (0, 170, 80))
        sr = sub.get_rect(center=(WIDTH // 2, 110))
        screen.blit(sub, sr)

        font = get_font(22)
        x_text = 270
        y = 190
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
            y += 40

        font_prompt = get_font(22)
        if self.done:
            text = "按空格开始"
            color = (220, 220, 220)
        else:
            text = "按空格跳过"
            color = (120, 120, 120)
        p = font_prompt.render(text, True, color)
        pr = p.get_rect(center=(WIDTH // 2, HEIGHT - 50))
        screen.blit(p, pr)

    def _draw_left_portrait(self, screen, active=False):
        cx, cy = 120, 380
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
        cx, cy = 980, 380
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