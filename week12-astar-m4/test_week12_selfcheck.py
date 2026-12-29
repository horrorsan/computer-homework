"""第 12 周一键自测脚本（提交 M4 前运行）"""
from planners_core import AStarPlanner, BFSPlanner, DEFAULT_DUNGEON, DijkstraPlanner, GridMap


def run_checks():
    gmap = GridMap(DEFAULT_DUNGEON)
    start, goal = (0, 0), (14, 14)

    bfs_res = BFSPlanner().plan(gmap, start, goal)
    dij_res = DijkstraPlanner().plan(gmap, start, goal)
    astar_res = AStarPlanner(weight=1.0).plan(gmap, start, goal)
    astar_h0 = AStarPlanner(weight=0.0).plan(gmap, start, goal)

    checks = [
        ("1. 三种算法均成功找到路径", bfs_res.found and dij_res.found and astar_res.found),
        ("2. A* 总代价与 Dijkstra 最优代价一致", abs(astar_res.cost - dij_res.cost) < 1e-6),
        ("3. A* 扩展节点数严格少于 Dijkstra", astar_res.expanded_count < dij_res.expanded_count),
        ("4. h=0 时 A* 退化为 Dijkstra（代价一致）", abs(astar_h0.cost - dij_res.cost) < 1e-6),
        ("5. 带权地图中 Dijkstra/A* 代价优于 BFS", dij_res.cost <= bfs_res.cost),
    ]

    blocked_map = GridMap(["S#G", "###", "..."])
    blocked_res = AStarPlanner(weight=1.0).plan(blocked_map, (0, 0), (0, 2))
    checks.append(("6. 不可达地图安全返回 found=False", not blocked_res.found))

    passed = 0
    for title, ok in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {title}")
        if ok:
            passed += 1

    print("-" * 48)
    if passed == len(checks):
        print(f"ALL {passed} CHECKS PASSED! Ready for M4 Demo.")
    else:
        raise SystemExit(f"{len(checks) - passed} check(s) failed.")


if __name__ == "__main__":
    run_checks()
