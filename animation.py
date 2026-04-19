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

    def run_generate(self) -> None:
        app = self.app
        maze = self.maze
        wc = app.wall_color
        cx = app.w // 2
        cy = app.h // 2

        gen_cells = maze.init_generate()

        state = {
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
        wc = app.wall_color
        cx = app.w // 2
        cy = app.h // 2

        maze.draw_base()
        ow, oh = app.w * 2 // 3, 60
        ox, oy = cx - ow // 2, cy - oh // 2
        for dy in range(oh):
            for dx in range(ow):
                app.put_pixel(ox + dx, oy + dy, 0x000000)
        app.draw_text("SOLVING...", cx, cy, wc, scale=2)
        app.show()

        # entry/exit sont en (x, y) = (col, row) → solve attend (row, col)
        start = (self.entry[1], self.entry[0])
        end = (self.exit[1], self.exit[0])
        maze.solve(start, end)

        if not maze.path:
            maze.draw(self.entry, self.exit)
            return

        state = {
            't_last': time.time(),
            'step': 0,
            'elapsed': 0.0,
            'done': False,
        }

        def render(s: dict[str, Any]) -> int:
            if s['done']:
                return 0
            now = time.time()
            dt = min(now - s['t_last'], 0.02)
            s['t_last'] = now
            s['elapsed'] += dt
            steps_due = int(s['elapsed'] / utils.solve_step_delay)
            if s['step'] < len(maze.path):
                new_step = min(steps_due, len(maze.path))
                if new_step > s['step']:
                    s['step'] = new_step
                    maze.draw(self.entry, self.exit, path_progress=s['step'])
            if s['step'] >= len(maze.path):
                s['done'] = True
                app.mlx.mlx_loop_exit(app.mlx_ptr)
            return 0

        def on_key(keycode: int, s: dict[str, Any]) -> int:
            if keycode in [65307, 52, 65430]:
                app.quit()
            return 0

        maze.draw(self.entry, self.exit, path_progress=0)
        app.run_loop_hook(render, state, on_key)

    def run_error(self, lines: list[str]) -> None:
        app = self.app
        cx = app.w // 2
        cy = app.h // 2

        state: dict[str, Any] = {
            't_last': time.time(),
            'elapsed': 0.0,
            'done': False,
        }

        line_h = utils.font_h * 2 + 6          # scale=2 => 16px + 6 espacement
        total_h = line_h * len(lines)
        start_y = cy - total_h // 2 + line_h // 2

        def render(s: dict[str, Any]) -> int:
            if s['done']:
                return 0
            now = time.time()
            s['elapsed'] += now - s['t_last']
            s['t_last'] = now

            app.clear()

            # Fond rouge sombre
            pad = 20
            bw = app.w - pad * 2
            bh = total_h + pad * 2
            bx = pad
            by = cy - bh // 2
            for dy in range(bh):
                for dx in range(bw):
                    app.put_pixel(bx + dx, by + dy, 0x330000)

            # Bordure rouge vif clignotante
            alpha = (math.sin(s['elapsed'] * math.pi * 3) + 1) / 2
            border = lerp_color(0x660000, 0xFF0000, alpha)
            for dx in range(bw):
                app.put_pixel(bx + dx, by,          border)
                app.put_pixel(bx + dx, by + bh - 1, border)
            for dy in range(bh):
                app.put_pixel(bx,          by + dy, border)
                app.put_pixel(bx + bw - 1, by + dy, border)

            # Texte des lignes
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
            # N'importe quelle touche ferme
            s['done'] = True
            app.mlx.mlx_loop_exit(app.mlx_ptr)
            return 0

        app.run_loop_hook(render, state, on_key)
