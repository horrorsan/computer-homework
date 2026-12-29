import heapq

def a_star(grid, start, goal):
    try:
        if not isinstance(grid, list) or len(grid) == 0 or not isinstance(grid[0], list):
            return []
        sx, sy = start
        gx, gy = goal
        if not (isinstance(sx, int) and isinstance(sy, int) and isinstance(gx, int) and isinstance(gy, int)):
            return []

        def valid(x, y):
            if not isinstance(x, int) or not isinstance(y, int):
                return False
            w = len(grid[0])
            h = len(grid)
            if not isinstance(w, int) or not isinstance(h, int):
                return False
            if not (0 <= x < w and 0 <= y < h):
                return False
            cell = grid[y][x]
            if not isinstance(cell, int):
                return False
            return cell == 0

        if not valid(gx, gy):
            return []

        open_set = []
        heapq.heappush(open_set, (0, sx, sy))
        came_from = {}
        g_score = {(sx, sy): 0}

        def h(a, b):
            return abs(a[0] - b[0]) + abs(a[1] - b[1])

        while open_set:
            f, x, y = heapq.heappop(open_set)
            if (x, y) == (gx, gy):
                path = []
                cur = (x, y)
                while cur in came_from:
                    path.append(cur)
                    cur = came_from[cur]
                path.append((sx, sy))
                path.reverse()
                return path
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if valid(nx, ny):
                    tentative = g_score[(x, y)] + 1
                    if (nx, ny) not in g_score or tentative < g_score[(nx, ny)]:
                        came_from[(nx, ny)] = (x, y)
                        g_score[(nx, ny)] = tentative
                        heapq.heappush(open_set, (tentative + h((nx, ny), (gx, gy)), nx, ny))
        return []
    except Exception:
        return []
