import application
import maze_genetator
import time
import math
import utils

from functions import lerp_color
from typing import Any


class Animator:
    def __init__(
            self,
            app: application.App,
            maze: maze_genetator.Maze,
            entry: tuple[int, int],
            quit: tuple[int, int]
    ) -> None:
        self.app = app
        self.maze = maze
        self.entry = entry
        self.exit = quit

    def _cell_center(self, row: int, col: int) -> tuple[int, int]:
        tile = self.maze.tile
        return col * tile + tile // 2, row * tile + tile // 2

    def _draw_thick_line(
            self, x0: int, y0: int, x1: int, y1: int,
            thickness: int, color: int
    ) -> None:
        app = self.app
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

    def _draw_entry_exit(
            self,
            entry: tuple[int, int],
            exit_: tuple[int, int]
    ) -> None:
        """Dessine les carrés d'entrée (vert) et de sortie (rouge).

        entry et exit_ sont au format (col, row) comme dans maze.draw().
        """
        tile = self.maze.tile
        m = tile // 5
        s = tile - 2 * m
        # CORRECTION: entry[0]=col=x, entry[1]=row=y
        self.maze.shape.draw_square(
            entry[0] * tile + m, entry[1] * tile + m, s, color=0x00FF00
        )
        self.maze.shape.draw_square(
            exit_[0] * tile + m, exit_[1] * tile + m, s, color=0xFF0000
        )

    def _draw_footer(self) -> None:
        """Dessine le footer avec les commandes."""
        app = self.app
        maze = self.maze
        footer_h = app.h - maze.rows * maze.tile
        app.draw_footer(
            footer_lines=["1.REGEN", "2.PATH", "3.COLOR", "4.QUIT"],
            footer_h=footer_h
        )

    def _draw_full_path(
            self,
            path: list[tuple[int, int]],
            progress: int,
            line_thickness: int,
            color_start: int,
            color_end: int
    ) -> None:
        total = len(path)
        for i in range(1, min(progress, total)):
            t = i / max(total - 1, 1)
            color = lerp_color(color_start, color_end, t)
            r0, c0 = path[i - 1]
            r1, c1 = path[i]
            x0, y0 = self._cell_center(r0, c0)
            x1, y1 = self._cell_center(r1, c1)
            self._draw_thick_line(x0, y0, x1, y1, line_thickness, color)

    def run_generate(self) -> None:
        app = self.app
        maze = self.maze
        wc = app.wall_color
        cx = app.w // 2
        cy = app.h // 2

        gen_cells = maze.init_generate()

        state: dict[str, Any] = {
            'gen_cells': list(gen_cells),
            'processed': set(),
            't_last': time.time(),
            'elapsed': 0.0,
            'done': False,
        }

        def render(s: dict[str, Any]) -> int:
            if s['done']:
                return 0
            now = time.time()
            dt = now - s['t_last']
            s['t_last'] = now
            s['elapsed'] += dt
            steps_due = int(s['elapsed'] / utils.gen_step_delay)

            while len(s['processed']) < steps_due and s['gen_cells']:
                cell = s['gen_cells'].pop(0)
                s['processed'].add(cell)

            maze.draw_base(
                partial=True,
                gen_state={'processed': s['processed']}
            )
            alpha = (math.sin(s['elapsed'] * math.pi * 4) + 1) / 2
            color = lerp_color(wc // 4, wc, alpha)
            ow, oh = app.w * 2 // 3, 60
            ox, oy = cx - ow // 2, cy - oh // 2
            for dy in range(oh):
                for dx in range(ow):
                    app.put_pixel(ox + dx, oy + dy, 0x000000)
            app.draw_text("GENERATING...", cx, cy, color, scale=2)
            app.show()
            if not s['gen_cells']:
                s['done'] = True
                app.mlx.mlx_loop_exit(app.mlx_ptr)
            return 0

        def on_key(keycode: int, s: dict[str, Any]) -> int:
            if keycode in [65307, 52, 65430]:
                app.quit()
            return 0

        app.run_loop_hook(render, state, on_key)

    def run_solve(self) -> None:
        app = self.app
        maze = self.maze
        tile = maze.tile

        line_thickness = max(2, tile // 4)
        path_color_start = 0x00FFFF
        path_color_end = 0xFF8800

        # CORRECTION: coordonnées (row, col) pour solve()
        start = (self.entry[1], self.entry[0])
        end = (self.exit[1], self.exit[0])
        maze.solve(start, end)

        if not maze.path:
            maze.draw(self.entry, self.exit)
            return

        path = maze.path
        total_steps = len(path)

        segments_per_sec = max(30, total_steps / 1.5)

        maze.draw_base()
        self._draw_entry_exit(self.entry, self.exit)
        self._draw_footer()
        app.show()

        state: dict[str, Any] = {
            't_start': time.time(),
            'step':    0,
            'done':    False,
        }

        def render(s: dict[str, Any]) -> int:
            if s['done']:
                return 0

            elapsed = time.time() - s['t_start']
            new_step = min(int(elapsed * segments_per_sec) + 1, total_steps)

            if new_step > s['step']:
                # Dessiner uniquement les segments nouveaux
                for i in range(max(s['step'], 1), new_step):
                    t = i / max(total_steps - 1, 1)
                    color = lerp_color(path_color_start, path_color_end, t)
                    r0, c0 = path[i - 1]
                    r1, c1 = path[i]
                    x0, y0 = self._cell_center(r0, c0)
                    x1, y1 = self._cell_center(r1, c1)
                    self._draw_thick_line(
                        x0, y0, x1, y1, line_thickness, color
                    )

                self._draw_entry_exit(self.entry, self.exit)
                self._draw_footer()
                app.show()
                s['step'] = new_step

            if s['step'] >= total_steps:
                s['done'] = True
                app.mlx.mlx_loop_exit(app.mlx_ptr)
            return 0

        def on_key(keycode: int, s: dict[str, Any]) -> int:
            if keycode in [65307, 52, 65430]:
                app.quit()
            return 0

        app.run_loop_hook(render, state, on_key)

    def draw_solved(self) -> None:
        app = self.app
        maze = self.maze
        tile = maze.tile

        line_thickness = max(2, tile // 4)
        path_color_start = 0x00FFFF
        path_color_end = 0xFF8800

        maze.draw_base()
        self._draw_full_path(
            maze.path, len(maze.path),
            line_thickness, path_color_start, path_color_end
        )
        self._draw_entry_exit(self.entry, self.exit)
        self._draw_footer()
        app.show()

    def run_error(self, lines: list[str]) -> None:
        app = self.app
        cx = app.w // 2
        cy = app.h // 2

        state: dict[str, Any] = {
            't_last':  time.time(),
            'elapsed': 0.0,
            'done':    False,
        }

        line_h = utils.font_h * 2 + 6
        total_h = line_h * len(lines)
        start_y = cy - total_h // 2 + line_h // 2

        def render(s: dict[str, Any]) -> int:
            if s['done']:
                return 0
            now = time.time()
            s['elapsed'] += now - s['t_last']
            s['t_last'] = now

            app.clear()

            pad = 20
            bw = app.w - pad * 2
            bh = total_h + pad * 2
            bx = pad
            by = cy - bh // 2
            for dy in range(bh):
                for dx in range(bw):
                    app.put_pixel(bx + dx, by + dy, 0x330000)

            alpha = (math.sin(s['elapsed'] * math.pi * 3) + 1) / 2
            border = lerp_color(0x660000, 0xFF0000, alpha)
            for dx in range(bw):
                app.put_pixel(bx + dx, by,          border)
                app.put_pixel(bx + dx, by + bh - 1, border)
            for dy in range(bh):
                app.put_pixel(bx,          by + dy, border)
                app.put_pixel(bx + bw - 1, by + dy, border)

            text_color = lerp_color(0xAA0000, 0xFF4444, alpha)
            for i, line in enumerate(lines):
                app.draw_text(
                    line, cx,
                    start_y + i * line_h,
                    text_color,
                    scale=2
                )

            app.show()
            return 0

        def on_key(keycode: int, s: dict[str, Any]) -> int:
            s['done'] = True
            app.mlx.mlx_loop_exit(app.mlx_ptr)
            return 0

        app.run_loop_hook(render, state, on_key)
