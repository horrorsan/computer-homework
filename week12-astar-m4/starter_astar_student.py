"""HeroDungeon M4 学生填空练习版（Starter Code）
说明：
1. 地图类 GridMap、基类 BasePlanner、BFSPlanner、DijkstraPlanner 已提供。
2. 请完成下方 4 处 TODO（均已标注清晰提示），完成后直接点击 ▶ 运行本文件自测！
"""
import heapq
from typing import Dict, List, Optional, Tuple

from planners_core import (
    BasePlanner,
    Coord,
    DEFAULT_DUNGEON,
    DijkstraPlanner,
    GridMap,
)


def manhattan(a: Coord, b: Coord) -> float:
    """TODO 1：实现 4 方向网格的曼哈顿距离 |r1 - r2| + |c1 - c2|"""
    dr = abs(a[0] - b[0])
    dc = abs(a[1] - b[1])
    return float(dr + dc)


class StudentAStarPlanner(BasePlanner):
    """学生实践任务：补全 A* 寻路器"""

    def __init__(self, weight: float = 1.0, name: Optional[str] = None):
        self.weight = weight
        self.name = name or f"StudentA*(w={weight})"

    def _search(self, grid_map: GridMap, start: Coord, goal: Coord):
        # 优先队列元素：(f_score, g_score, coord)
        pq: List[Tuple[float, float, Coord]] = [(self.weight * manhattan(start, goal), 0.0, start)]
        came_from: Dict[Coord, Optional[Coord]] = {start: None}
        cost_so_far: Dict[Coord, float] = {start: 0.0}
        visited_order: List[Coord] = []
        closed = set()

        while pq:
            _, cur_g, cur = heapq.heappop(pq)

            if cur in closed:
                continue
            closed.add(cur)
            visited_order.append(cur)

            if cur == goal:
                return True, came_from, visited_order, cur_g

            for nxt in grid_map.neighbors(cur):
                new_g = cost_so_far[cur] + grid_map.move_cost(nxt)

                if nxt not in cost_so_far or new_g < cost_so_far[nxt]:
                    cost_so_far[nxt] = new_g
                    came_from[nxt] = cur

                    f_val = new_g + self.weight * manhattan(nxt, goal)
                    heapq.heappush(pq, (f_val, new_g, nxt))

        return False, came_from, visited_order, float("inf")


def run_student_selfcheck():
    """学生本地一键验收：全部 PASS 即完成 M4-5 核心编码任务"""
    gmap = GridMap(DEFAULT_DUNGEON)
    start, goal = (0, 0), (14, 14)

    d_res = DijkstraPlanner().plan(gmap, start, goal)
    a_res = StudentAStarPlanner(weight=1.0).plan(gmap, start, goal)
    a0_res = StudentAStarPlanner(weight=0.0).plan(gmap, start, goal)

    checks = [
        ("1. manhattan((0, 0), (3, 4)) == 7.0", manhattan((0, 0), (3, 4)) == 7.0),
        ("2. A* 成功找到路径", a_res.found),
        ("3. A* 总代价与 Dijkstra 完全一致（保持最优性）", abs(a_res.cost - d_res.cost) < 1e-6),
        ("4. A* 探索格子数严格少于 Dijkstra", a_res.expanded_count < d_res.expanded_count),
        ("5. 当 weight=0.0 时，A* 退化为 Dijkstra（总代价一致）", abs(a0_res.cost - d_res.cost) < 1e-6),
    ]
    passed = 0
    for title, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {title}")
        if ok:
            passed += 1

    print("-" * 56)
    print(f"Dijkstra: cost={d_res.cost:.1f}, expanded={d_res.expanded_count}")
    print(f"StudentA*: cost={a_res.cost:.1f}, expanded={a_res.expanded_count}")
    if passed == len(checks):
        print("CONGRATS! ALL 5 CHECKS PASSED! 你的 A* 寻路器已完成！")
    else:
        raise SystemExit(f"还有 {len(checks) - passed} 项未通过，请检查 TODO 实现。")


if __name__ == "__main__":
    run_student_selfcheck()
