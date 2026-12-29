import pygame
from settings import *
from alg.m2_template_registry import template_registry


def draw_weapon_bar(screen, player):
    font = get_font(22)

    if player.stealth:
        s = font.render("STEALTH [Q]", True, (220, 220, 100))
        sr = s.get_rect()
        sr.topright = (WIDTH - 10, 70)
        screen.blit(s, sr)
    elif getattr(player, "has_box", False):
        s = font.render("Q: Hide   Shift: Sprint   RMB: Dodge   F: Open Chest",
                        True, (150, 150, 150))
        sr = s.get_rect()
        sr.topright = (WIDTH - 10, 70)
        screen.blit(s, sr)

    if player.dodge_cooldown > 0 and not player.dodge_active:
        cd_text = font.render(f"Dodge CD {player.dodge_cooldown:.1f}",
                              True, (180, 180, 180))
        cdr = cd_text.get_rect()
        cdr.topright = (WIDTH - 10, 100)
        screen.blit(cd_text, cdr)

    wid = player.current_weapon_id()
    w = player.current_weapon()
    if w is None:
        text = font.render("No weapon   [E: Takedown]", True, (230, 140, 140))
    else:
        name = w.get("name", "?")
        if wid in player.ammo:
            ammo = player.ammo[wid]
            text = font.render(f"Weapon: {name}  [{ammo}]",
                               True, (255, 255, 200))
        else:
            text = font.render(f"Weapon: {name}", True, (255, 255, 200))
    rect = text.get_rect()
    rect.topright = (WIDTH - 10, 10)
    screen.blit(text, rect)

    y = 130
    for i, wid_item in enumerate(player.weapons[:4]):
        tmpl = template_registry.get(wid_item, {})
        name = tmpl.get("name", wid_item)
        marker = ">>" if i == player.current_index else "  "
        suffix = ""
        if wid_item in player.ammo:
            suffix = f" [{player.ammo[wid_item]}]"
        t = font.render(f"{marker} [{i + 1}] {name}{suffix}",
                        True, (200, 200, 200))
        r = t.get_rect()
        r.topright = (WIDTH - 10, y)
        screen.blit(t, r)
        y += 26