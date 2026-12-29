"""动手 4：一键生成三算法性能基准对比表（可直接复制到 README）"""
from planners_core import AStarPlanner, BFSPlanner, DEFAULT_DUNGEON, DijkstraPlanner, GridMap


def main():
    gmap = GridMap(DEFAULT_DUNGEON)
    start, goal = (0, 0), (14, 14)
    planners = [
        BFSPlanner(),
        DijkstraPlanner(),
        AStarPlanner(weight=1.0, name="A*(Manhattan)"),
        AStarPlanner(weight=5.0, name="A*(w=5.0)"),
    ]

    print("| 算法 | 适用带权图 | 路径步数 | 路径总代价 | 扩展节点数 | 耗时 (ms) |")
    print("| --- | --- | --- | --- | --- | --- |")
    for p in planners:
        res = p.plan(gmap, start, goal)
        weighted = "否" if p.name == "BFS" else "是"
        print(f"| {res.algorithm} | {weighted} | {res.steps} | {res.cost:.1f} | {res.expanded_count} | {res.elapsed_ms:.3f} |")


if __name__ == "__main__":
    main()
