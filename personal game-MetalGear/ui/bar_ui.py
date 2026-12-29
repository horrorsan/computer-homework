import pygame
from settings import *


def draw_hp_bar(screen, player):
    bw = 200
    bh = 24
    x, y = 10, 10
    pygame.draw.rect(screen, (40, 40, 40), (x, y, bw, bh))
    ratio = max(0, min(1, player.hp / PLAYER_MAX_HP))
    pygame.draw.rect(screen, (220, 40, 40), (x, y, bw * ratio, bh))

    font = get_font(22)
    t = font.render(f"生命值 {player.hp}/{PLAYER_MAX_HP}", True, (255, 255, 255))
    screen.blit(t, (x + 6, y + 2))