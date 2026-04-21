from utils import north
from utils import south
from utils import east
from utils import west
from utils import opposite
from utils import delta
from utils import pattern_42
from utils import pattern_w
from utils import pattern_h
from utils import min_cols_for_42
from utils import min_rows_for_42

import application
from typing import Any
from collections import deque
import shape
import heapq
import random


class Maze:
    def __init__(
            self,
            app: application.App,
            rows: int,
            cols: int,
            tile: int,
            is_perfect: bool
    ) -> None:
        self.app = app
        self.rows = rows
        self.cols = cols
        self.tile = tile
        self.perfect = is_perfect
        self.grid: list[list[int]] = []
        self.blocked: set[tuple[int, int]] = set()
        self.path: list[tuple[int, int]] = []
        self.show_path: bool = False
        self.show_42 = (
            rows >= min_rows_for_42 and cols >= min_cols_for_42
        )
        self.shape = shape.Shape(app)

    def get_42_cells(self) -> set[tuple[int, int]]:
        if not self.show_42:
            return set()
        sr = (self.rows - pattern_h) // 2
        sc = (self.cols - pattern_w) // 2
        cells: set[tuple[int, int]] = set()
        for r, row in enumerate(pattern_42):
            for c, v in enumerate(row):
                if v:
                    cells.add((sr + r, sc + c))
        return cells

    def init_generate(self) -> list[tuple[int, int]]:
        self.grid = [[15] * self.cols for _ in range(self.rows)]
        self.blocked = self.get_42_cells()
        self.path = []

        steps = self._generate_perfect_dfs()

        if not self.perfect:
            self._generate_imperfect_bfs()

        return steps

    def _generate_perfect_dfs(self) -> list[tuple[int, int]]:
        """DFS itératif identique à l'ancien init_generate."""
        start: tuple[int, int] = (0, 0)
        if start in self.blocked:
            for r in range(self.rows):
                for c in range(self.cols):
                    if (r, c) not in self.blocked:
                        start = (r, c)
                        break
                else:
                    continue
                break

        visited: set[tuple[int, int]] = {start}
        stack: list[tuple[int, int]] = [start]
        steps: list[tuple[int, int]] = [start]
        dirs = [north, south, east, west]

        while stack:
            r, c = stack[-1]
            neighbors: list[tuple[int, int, int]] = []
            for d in dirs:
                dr, dc = delta[d]
                nr, nc = r + dr, c + dc
                if (0 <= nr < self.rows and 0 <= nc < self.cols
                        and (nr, nc) not in self.blocked
                        and (nr, nc) not in visited):
                    neighbors.append((d, nr, nc))

            if neighbors:
                d, nr, nc = random.choice(neighbors)
                self.grid[r][c] &= ~d
                self.grid[nr][nc] &= ~opposite[d]
                visited.add((nr, nc))
                stack.append((nr, nc))
                steps.append((nr, nc))
            else:
                stack.pop()

        return steps

    def _generate_imperfect_bfs(
            self,
            imperfection_ratio: float = 0.15
    ) -> None:
        """
        Ouvre aléatoirement une fraction des murs intérieurs restants
        pour créer un labyrinthe imparfait (cycles multiples).

        imperfection_ratio : proportion de murs intérieurs à supprimer
                             (0.0 = parfait, 1.0 = tout ouvert).
        """
        walls: list[tuple[int, int, int, int, int, int]] = []
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) in self.blocked:
                    continue
                # Mur Sud
                if r < self.rows - 1 and (r + 1, c) not in self.blocked:
                    if self.grid[r][c] & south:
                        walls.append((r, c, south, north, 1, 0))
                # Mur Est
                if c < self.cols - 1 and (r, c + 1) not in self.blocked:
                    if self.grid[r][c] & east:
                        walls.append((r, c, east, west, 0, 1))

        # Ouvre une fraction des murs
        n_open = int(len(walls) * imperfection_ratio)
        for r, c, d_curr, d_opp, dr, dc in random.sample(
            walls, min(n_open, len(walls))
        ):
            self.grid[r][c] &= ~d_curr
            self.grid[r + dr][c + dc] &= ~d_opp

    def _neighbors(self, r: int, c: int) -> list[tuple[int, int]]:
        """Voisins accessibles selon les murs (utilisé par A*)."""
        res: list[tuple[int, int]] = []
        for d in [north, south, east, west]:
            if not (self.grid[r][c] & d):
                dr, dc = delta[d]
                nr, nc = r + dr, c + dc
                if (0 <= nr < self.rows and 0 <= nc < self.cols
                        and (nr, nc) not in self.blocked):
                    res.append((nr, nc))
        return res

    def _get_neighbors_bfs(self, r: int, c: int) -> list[tuple[int, int]]:
        """Voisins accessibles selon les murs (utilisé par BFS)."""
        neighbors: list[tuple[int, int]] = []
        cell = self.grid[r][c]
        if r > 0 and not (cell & north):
            neighbors.append((r - 1, c))
        if r < self.rows - 1 and not (cell & south):
            neighbors.append((r + 1, c))
        if c < self.cols - 1 and not (cell & east):
            neighbors.append((r, c + 1))
        if c > 0 and not (cell & west):
            neighbors.append((r, c - 1))
        return neighbors

    def solve(self, start: tuple[int, int], end: tuple[int, int]) -> None:
        """
        Choisit automatiquement le solver :
        - BFS  si le labyrinthe est imparfait (cycles → A* moins avantageux)
        - A*   si le labyrinthe est parfait
        """
        if not self.perfect:
            self._solve_bfs(start, end)
        else:
            self._solve_astar(start, end)

    def _solve_bfs(
        self, start: tuple[int, int], end: tuple[int, int]
    ) -> None:
        queue: deque[tuple[tuple[int, int], list[tuple[int, int]]]] = deque(
            [(start, [start])]
        )
        visited: set[tuple[int, int]] = {start}

        while queue:
            (r, c), path = queue.popleft()
            if (r, c) == end:
                self.path = path
                return
            for nb in self._get_neighbors_bfs(r, c):
                if nb not in visited:
                    visited.add(nb)
                    queue.append((nb, path + [nb]))

        self.path = []

    def _solve_astar(
        self, start: tuple[int, int], end: tuple[int, int]
    ) -> None:
        """A* — optimal pour les labyrinthes parfaits."""
        def h(r: int, c: int) -> int:
            return abs(r - end[0]) + abs(c - end[1])

        open_set: list[tuple[int, tuple[int, int]]] = [(h(*start), start)]
        came_from: dict[tuple[int, int], tuple[int, int]] = {}
        g_score: dict[tuple[int, int], int] = {start: 0}
        _INF: int = 2 ** 31

        while open_set:
            _, current = heapq.heappop(open_set)
            if current == end:
                path: list[tuple[int, int]] = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start)
                self.path = path[::-1]
                return
            for nb in self._neighbors(*current):
                tg = g_score[current] + 1
                if tg < g_score.get(nb, _INF):
                    came_from[nb] = current
                    g_score[nb] = tg
                    heapq.heappush(open_set, (tg + h(*nb), nb))

        self.path = []

    def _42_colors(self, wc: int) -> tuple[int, int]:
        r_ = ((wc >> 16) & 0xFF) // 7
        g_ = ((wc >> 8) & 0xFF) // 7
        b_ = ((wc >> 0) & 0xFF) // 7
        dark = (r_ << 16) | (g_ << 8) | b_
        r_ = ((wc >> 16) & 0xFF) * 2 // 3
        g_ = ((wc >> 8) & 0xFF) * 2 // 3
        b_ = ((wc >> 0) & 0xFF) * 2 // 3
        mid = (r_ << 16) | (g_ << 8) | b_
        return dark, mid

    def draw_cell(
            self,
            r: int,
            c: int,
            wall_color: int,
            dark: int,
            mid: int,
            ep: int
    ) -> None:
        tile = self.tile
        x, y = c * tile, r * tile
        if (r, c) in self.blocked:
            self.shape.draw_square(
                x, y, tile, color=mid,
                border_color=dark, border_thickness=ep)
            return
        v = self.grid[r][c]
        self.shape.draw_cell_wall(
            x, y, tile, ep,
            north=bool(v & north),
            south=bool(v & south),
            west=bool(v & west),
            east=bool(v & east),
            color=wall_color
        )

    def draw_base(
        self, partial: bool = False, gen_state: dict[str, Any] = {}
    ) -> None:
        app = self.app
        tile = self.tile
        ep = max(2, tile // 8)
        wc = app.wall_color
        dark, mid = self._42_colors(wc)
        app.clear()
        if partial and gen_state:
            processed = set(gen_state.get('processed', []))
            for r in range(self.rows):
                for c in range(self.cols):
                    if (r, c) in processed or (r, c) in self.blocked:
                        self.draw_cell(r, c, wc, dark, mid, ep)
        else:
            for r in range(self.rows):
                for c in range(self.cols):
                    self.draw_cell(r, c, wc, dark, mid, ep)

    def draw(
        self,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        path_progress: int = 0
    ) -> None:
        app = self.app
        tile = self.tile
        ep = max(2, tile // 8)
        wc = app.wall_color
        dark, mid = self._42_colors(wc)
        app.clear()
        for r in range(self.rows):
            for c in range(self.cols):
                self.draw_cell(r, c, wc, dark, mid, ep)
        if self.show_path and self.path:
            path_color_start = 0x00FFFF
            path_color_end = 0xFF8800
            line_thickness = max(2, tile // 4)
            if path_progress != 0:
                path_to_draw = self.path[:path_progress]
            else:
                path_to_draw = self.path
            total = len(path_to_draw)

            def _lerp_color(a: int, b: int, t: float) -> int:
                r = int(((a >> 16) & 0xFF) * (1 - t) + ((b >> 16) & 0xFF) * t)
                g = int(((a >> 8) & 0xFF) * (1 - t) + ((b >> 8) & 0xFF) * t)
                bv = int(((a >> 0) & 0xFF) * (1 - t) + ((b >> 0) & 0xFF) * t)
                return (r << 16) | (g << 8) | bv

            def _cell_center(row: int, col: int) -> tuple[int, int]:
                return col * tile + tile // 2, row * tile + tile // 2

            def _draw_thick_line(
                x0: int, y0: int, x1: int, y1: int,
                thickness: int, color: int
            ) -> None:
                dx = abs(x1 - x0)
                dy = abs(y1 - y0)
                sx = 1 if x0 < x1 else -1
                sy = 1 if y0 < y1 else -1
                err = dx - dy
                half = thickness // 2
                x, y = x0, y0
                while True:
                    for ty in range(-half, half + 1):
                        for tx in range(-half, half + 1):
                            app.put_pixel(x + tx, y + ty, color)
                    if x == x1 and y == y1:
                        break
                    e2 = 2 * err
                    if e2 > -dy:
                        err -= dy
                        x += sx
                    if e2 < dx:
                        err += dx
                        y += sy

            for i in range(1, total):
                t = i / max(total - 1, 1)
                color = _lerp_color(path_color_start, path_color_end, t)
                r0, c0 = path_to_draw[i - 1]
                r1, c1 = path_to_draw[i]
                x0, y0 = _cell_center(r0, c0)
                x1, y1 = _cell_center(r1, c1)
                _draw_thick_line(x0, y0, x1, y1, line_thickness, color)

        m = tile // 5
        s = tile - 2 * m
        self.shape.draw_square(
            entry[0] * tile + m,
            entry[1] * tile + m,
            s, color=0x00FF00
        )
        self.shape.draw_square(
            exit_[0] * tile + m,
            exit_[1] * tile + m,
            s, color=0xFF0000
        )
        app.draw_footer(
            footer_lines=["1.REGEN", "2.PATH", "3.COLOR", "4.QUIT"],
            footer_h=app.h - self.rows * self.tile
        )
        app.show()

    def export_to_file(
        self,
        filename: str,
        entry: tuple[int, int],
        exit_: tuple[int, int]
    ) -> None:
        with open(filename, 'w', encoding='utf-8') as f:
            # CORRECTION: 1 chiffre hexadécimal par cellule (pas 2)
            for r in range(self.rows):
                row_digits = []
                for c in range(self.cols):
                    cell = self.grid[r][c] & 0xF
                    row_digits.append(f"{cell:X}")
                f.write(''.join(row_digits) + '\n')
            f.write("\n")
            f.write(f"{entry[0]},{entry[1]}\n")
            f.write(f"{exit_[0]},{exit_[1]}\n")
            if self.path and len(self.path) > 1:
                dir_map: dict[tuple[int, int], str] = {
                    (-1,  0): 'N',
                    (1,  0): 'S',
                    (0,  1): 'E',
                    (0, -1): 'W',
                }
                directions = []
                for i in range(len(self.path) - 1):
                    r0, c0 = self.path[i]
                    r1, c1 = self.path[i + 1]
                    directions.append(dir_map.get((r1 - r0, c1 - c0), '?'))
                f.write(''.join(directions) + '\n')
