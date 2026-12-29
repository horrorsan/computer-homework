"""动手 1：对比 Dijkstra 与 A* 的搜索范围（直接点击运行按钮即可）"""
from planners_core import AStarPlanner, DEFAULT_DUNGEON, DijkstraPlanner, GridMap


def main():
    gmap = GridMap(DEFAULT_DUNGEON)
    start, goal = (0, 0), (14, 14)

    for planner in [DijkstraPlanner(), AStarPlanner(weight=1.0, name="A*(Manhattan)")]:
        res = planner.plan(gmap, start, goal)
        print(f"=== {res.algorithm} ===")
        print(gmap.render(res.visited_order, res.path, start, goal))
        print(f"找到路径={res.found} | 步数={res.steps} | 总代价={res.cost:.1f} | 扩展节点数={res.expanded_count}\n")


if __name__ == "__main__":
    main()
