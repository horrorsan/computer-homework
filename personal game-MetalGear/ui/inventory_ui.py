import pygame
from settings import *


def draw_inventory(screen, inv):
    x, y = 10, 50
    font = get_font(22)
    title = font.render("背包：", True, (255, 255, 255))
    screen.blit(title, (x, y))
    for idx, name in enumerate(inv.items):
        t = font.render(name, True, (220, 220, 220))
        screen.blit(t, (x, y + 28 + idx * 26))