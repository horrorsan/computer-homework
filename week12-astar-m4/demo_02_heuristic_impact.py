"""动手 2：微改 1 行权重，观察 h=0、标准曼哈顿与夸大启发式的差异"""
from planners_core import AStarPlanner, DEFAULT_DUNGEON, GridMap

# 课堂微改练习：尝试在列表中加入 1.5 或 2.0
WEIGHTS = [0.0, 1.0, 1.5, 5.0]


def main():
    gmap = GridMap(DEFAULT_DUNGEON)
    start, goal = (0, 0), (14, 14)

    print(f"{'启发式权重':<14} | {'总代价':<8} | {'步数':<6} | {'扩展节点数':<10} | 说明")
    print("-" * 68)
    for w in WEIGHTS:
        res = AStarPlanner(weight=w).plan(gmap, start, goal)
        note = "退化为 Dijkstra" if w == 0 else ("可采纳，保证最优" if w <= 1.0 else "高估代价，可能非最优！")
        print(f"w = {w:<10.1f} | {res.cost:<8.1f} | {res.steps:<6d} | {res.expanded_count:<10d} | {note}")


if __name__ == "__main__":
    main()
