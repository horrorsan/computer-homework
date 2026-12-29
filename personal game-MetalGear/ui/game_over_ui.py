import pygame
from settings import *


def _overlay(screen, alpha=170):
    surf = pygame.Surface((WIDTH, HEIGHT))
    surf.set_alpha(alpha)
    surf.fill((0, 0, 0))
    screen.blit(surf, (0, 0))


def draw_game_over(screen):
    _overlay(screen, 170)
    font_big = get_font(90)
    t = font_big.render("任务失败", True, (220, 40, 40))
    r = t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
    screen.blit(t, r)

    font_small = get_font(24)
    sub = font_small.render("行动失败……Snake 倒下了", True, (160, 160, 160))
    sr = sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))
    screen.blit(sub, sr)

    font_prompt = get_font(26)
    p = font_prompt.render("按空格重新开始", True, (230, 230, 230))
    pr = p.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 90))
    screen.blit(p, pr)


def draw_win(screen):
    _overlay(screen, 170)
    font_big = get_font(90)
    t = font_big.render("任务完成", True, (60, 230, 110))
    r = t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
    screen.blit(t, r)

    font_small = get_font(24)
    sub = font_small.render("干得漂亮，Snake", True, (180, 220, 180))
    sr = sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))
    screen.blit(sub, sr)

    font_prompt = get_font(26)
    p = font_prompt.render("按空格继续", True, (230, 230, 230))
    pr = p.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 90))
    screen.blit(p, pr)