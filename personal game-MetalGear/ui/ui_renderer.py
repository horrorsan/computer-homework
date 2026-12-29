from ui.bar_ui import draw_hp_bar
from ui.inventory_ui import draw_inventory


def render_ui(screen, world):
    draw_hp_bar(screen, world.player)
    draw_inventory(screen, world.inventory)