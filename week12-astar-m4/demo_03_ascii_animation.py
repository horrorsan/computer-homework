"""动手 3：零依赖终端路径动画（观察 BFS / Dijkstra / A* 搜索波前）"""
import os
import time
from planners_core import AStarPlanner, BFSPlanner, DEFAULT_DUNGEON, DijkstraPlanner, GridMap


def animate_result(gmap: GridMap, res, start, goal, delay: float = 0.03):
    step_stride = max(1, len(res.visited_order) // 18)
    for idx in range(1, len(res.visited_order) + 1, step_stride):
        os.system("cls" if os.name == "nt" else "clear")
        print(f"[{res.algorithm}] 正在探索... 已扩展 {idx}/{res.expanded_count} 个节点")
        print(gmap.render(res.visited_order[:idx], [], start, goal))
        time.sleep(delay)
    os.system("cls" if os.name == "nt" else "clear")
    print(f"[{res.algorithm}] 搜索完成！总代价={res.cost:.1f} | 步数={res.steps} | 扩展节点={res.expanded_count}")
    print(gmap.render(res.visited_order, res.path, start, goal))
    time.sleep(0.8)


def main():
    gmap = GridMap(DEFAULT_DUNGEON)
    start, goal = (0, 0), (14, 14)
    for planner in [BFSPlanner(), DijkstraPlanner(), AStarPlanner(weight=1.0, name="A*")]:
        res = planner.plan(gmap, start, goal)
        animate_result(gmap, res, start, goal, delay=0.04)


if __name__ == "__main__":
    main()
