"""HeroDungeon M4 核心寻路模块（零依赖，仅使用 Python 标准库）"""
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
import heapq
import time
from typing import Dict, List, Optional, Tuple

Coord = Tuple[int, int]


@dataclass
class PlanResult:
    algorithm: str
    found: bool
    path: List[Coord] = field(default_factory=list)
    visited_order: List[Coord] = field(default_factory=list)
    cost: float = float("inf")
    elapsed_ms: float = 0.0

    @property
    def expanded_count(self) -> int:
        return len(self.visited_order)

    @property
    def steps(self) -> int:
        return max(0, len(self.path) - 1) if self.found else 0


class GridMap:
    """2D 栅格地牢地图：# 墙，. 平地(1)，~ 泥地(3)，^ 沼泽(5)"""
    TERRAIN_COST = {".": 1, "S": 1, "G": 1, "~": 3, "^": 5}

    def __init__(self, rows: List[str]):
        self.grid = [list(r) for r in rows]
        self.height = len(self.grid)
        self.width = len(self.grid[0]) if self.height > 0 else 0

    def in_bounds(self, pos: Coord) -> bool:
        r, c = pos
        return 0 <= r < self.height and 0 <= c < self.width

    def is_passable(self, pos: Coord) -> bool:
        if not self.in_bounds(pos):
            return False
        return self.grid[pos[0]][pos[1]] != "#"

    def move_cost(self, pos: Coord) -> int:
        ch = self.grid[pos[0]][pos[1]]
        return self.TERRAIN_COST.get(ch, 1)

    def neighbors(self, pos: Coord) -> List[Coord]:
        r, c = pos
        candidates = [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]
        return [p for p in candidates if self.is_passable(p)]

    def render(self, visited: Optional[List[Coord]] = None, path: Optional[List[Coord]] = None,
               start: Optional[Coord] = None, goal: Optional[Coord] = None) -> str:
        vis_set = set(visited or [])
        path_set = set(path or [])
        lines = []
        for r in range(self.height):
            row_chars = []
            for c in range(self.width):
                p = (r, c)
                if p == start:
                    row_chars.append("S")
                elif p == goal:
                    row_chars.append("G")
                elif p in path_set:
                    row_chars.append("*")
                elif p in vis_set and self.grid[r][c] != "#":
                    row_chars.append("·")
                else:
                    row_chars.append(self.grid[r][c])
            lines.append(" ".join(row_chars))
        return "\n".join(lines)


class BasePlanner(ABC):
    name: str = "BasePlanner"

    @abstractmethod
    def _search(self, grid_map: GridMap, start: Coord, goal: Coord) -> Tuple[bool, Dict[Coord, Optional[Coord]], List[Coord], float]:
        pass

    def plan(self, grid_map: GridMap, start: Coord, goal: Coord) -> PlanResult:
        t0 = time.perf_counter()
        if not (grid_map.is_passable(start) and grid_map.is_passable(goal)):
            return PlanResult(self.name, False, elapsed_ms=(time.perf_counter() - t0) * 1000)
        found, came_from, visited_order, cost = self._search(grid_map, start, goal)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        if not found:
            return PlanResult(self.name, False, [], visited_order, float("inf"), elapsed_ms)
        path = self.reconstruct_path(came_from, start, goal)
        return PlanResult(self.name, True, path, visited_order, cost, elapsed_ms)

    @staticmethod
    def reconstruct_path(came_from: Dict[Coord, Optional[Coord]], start: Coord, goal: Coord) -> List[Coord]:
        cur: Optional[Coord] = goal
        path: List[Coord] = []
        while cur is not None:
            path.append(cur)
            if cur == start:
                break
            cur = came_from.get(cur)
        path.reverse()
        return path


class BFSPlanner(BasePlanner):
    name = "BFS"

    def _search(self, grid_map: GridMap, start: Coord, goal: Coord):
        queue = deque([start])
        came_from: Dict[Coord, Optional[Coord]] = {start: None}
        visited_order: List[Coord] = []
        while queue:
            cur = queue.popleft()
            visited_order.append(cur)
            if cur == goal:
                path = self.reconstruct_path(came_from, start, goal)
                cost = sum(grid_map.move_cost(p) for p in path[1:])
                return True, came_from, visited_order, float(cost)
            for nxt in grid_map.neighbors(cur):
                if nxt not in came_from:
                    came_from[nxt] = cur
                    queue.append(nxt)
        return False, came_from, visited_order, float("inf")


class DijkstraPlanner(BasePlanner):
    name = "Dijkstra"

    def _search(self, grid_map: GridMap, start: Coord, goal: Coord):
        pq: List[Tuple[float, Coord]] = [(0.0, start)]
        came_from: Dict[Coord, Optional[Coord]] = {start: None}
        cost_so_far: Dict[Coord, float] = {start: 0.0}
        visited_order: List[Coord] = []
        closed = set()
        while pq:
            cur_cost, cur = heapq.heappop(pq)
            if cur in closed:
                continue
            closed.add(cur)
            visited_order.append(cur)
            if cur == goal:
                return True, came_from, visited_order, cur_cost
            for nxt in grid_map.neighbors(cur):
                new_cost = cur_cost + grid_map.move_cost(nxt)
                if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                    cost_so_far[nxt] = new_cost
                    came_from[nxt] = cur
                    heapq.heappush(pq, (new_cost, nxt))
        return False, came_from, visited_order, float("inf")


def manhattan(a: Coord, b: Coord) -> float:
    return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


class AStarPlanner(BasePlanner):
    def __init__(self, weight: float = 1.0, name: Optional[str] = None):
        self.weight = weight
        self.name = name or f"A*(w={weight})"

    def _search(self, grid_map: GridMap, start: Coord, goal: Coord):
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
                new_g = cur_g + grid_map.move_cost(nxt)
                if nxt not in cost_so_far or new_g < cost_so_far[nxt]:
                    cost_so_far[nxt] = new_g
                    came_from[nxt] = cur
                    f_val = new_g + self.weight * manhattan(nxt, goal)
                    heapq.heappush(pq, (f_val, new_g, nxt))
        return False, came_from, visited_order, float("inf")


DEFAULT_DUNGEON = [
    "............#..",
    ".###.~~~~...#..",
    ".#...~^^~......",
    ".#.###^^~.##...",
    ".#...~~~~..#...",
    "...#.......#...",
    ".###.#####.#...",
    ".....~...#.....",
    ".~~~.~.#.#####.",
    ".~^~...#.......",
    ".~~~.###.###...",
    ".....#...#.....",
    ".#####.#.#.###.",
    ".......#.......",
    "...............",
]
