import math

def enemy_decide(enemy_pos, player_pos, in_sector, has_los, state):
    """
    返回状态：
    "idle" / "chase" / "search" / "return"
    """
    if in_sector and has_los:
        return "chase"
    if state == "chase":
        return "search"
    if state == "search":
        return "search"
    if state == "return":
        return "return"
    return "idle"
