import pygame
from settings import *


def draw_boss_bar(screen, boss):
    if boss is None:
        return
    bw = 600
    bh = 26
    x = (WIDTH - bw) // 2
    y = 60

    pygame.draw.rect(screen, (30, 30, 30), (x - 2, y - 2, bw + 4, bh + 4))
    pygame.draw.rect(screen, (80, 20, 20), (x, y, bw, bh))

    ratio = max(0, boss.hp / boss.max_hp)
    pygame.draw.rect(screen, (220, 40, 40), (x, y, bw * ratio, bh))

    font = get_font(20)
    t = font.render(f"合金装备  {boss.hp}/{boss.max_hp}",
                    True, (255, 255, 255))
    tr = t.get_rect(center=(WIDTH // 2, y + bh // 2))
    screen.blit(t, tr)

    if boss.stun_timer > 0:
        stun_font = get_font(22)
        stun_text = stun_font.render(
            f"瘫痪 {boss.stun_timer:.1f}s   （枪械双倍伤害）",
            True, (100, 200, 255))
        sr = stun_text.get_rect(center=(WIDTH // 2, y + bh + 28))
        screen.blit(stun_text, sr)