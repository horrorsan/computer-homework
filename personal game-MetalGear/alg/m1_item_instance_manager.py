import math

class ItemInstanceManager:
    def __init__(self):
        self.items = []

    def spawn_item(self, template_id, pos, template_reg):
        t = template_reg.get(template_id)
        if not t:
            return
        self.items.append({
            "tid": template_id,
            "pos": list(pos),
            "template": t
        })

    def get_pickup_in_range(self, pos, radius):
        res = []
        for it in self.items:
            dx = it["pos"][0] - pos[0]
            dy = it["pos"][1] - pos[1]
            if math.hypot(dx, dy) <= radius:
                res.append(it)
        return res

    def remove_item(self, item):
        if item in self.items:
            self.items.remove(item)

    def draw_all(self, screen):
        import pygame
        for it in self.items:
            t = it["template"]
            pygame.draw.circle(screen, t["color"], (int(it["pos"][0]), int(it["pos"][1])), t["radius"])
