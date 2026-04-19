import maze_genetator
import animation
import controller
import application
import functions
import sys


def get_config(
        ) -> tuple[int, int, tuple[int, int], tuple[int, int], str, bool]:
    file_conf: dict[str, str] = {}

    if len(sys.argv) > 1:
        try:
            with open(sys.argv[1], mode='r') as file:
                for line in file:
                    line = line.strip()
                    if not line or '=' not in line:
                        continue
                    key, value = line.split('=')
                    file_conf[key.strip()] = value.strip()
        except FileNotFoundError:
            pass

    w = int(file_conf.get('WIDTH', 50))
    h = int(file_conf.get('HEIGHT', 50))
    entry_raw = file_conf.get('ENTRY')
    entry_: tuple[int, int] = (
        tuple(map(int, entry_raw.split(',')))  # type: ignore[assignment]
        if entry_raw else (0, 0)
    )
    exit_raw = file_conf.get('EXIT')
    exit_: tuple[int, int] = (
        tuple(map(int, exit_raw.split(',')))  # type: ignore[assignment]
        if exit_raw else (w - 1, h - 1)
    )
    output_file = file_conf.get('OUTPUT_FILE', 'maze.txt')
    perfect_raw = file_conf.get('PERFECT', 'True')
    perfect = perfect_raw.lower() == 'false'
    return w, h, entry_, exit_, output_file, perfect


if __name__ == "__main__":
    w, h, entry_, exit_, out, is_perfect = get_config()

    # ── Layout ──────────────────────────────────────────────────────── #
    FOOTER_H = 30   # pixels réservés en bas   (contrôles)

    WIN_SIZE = 800                          # taille de référence de la fenêtre
    maze_area = WIN_SIZE - FOOTER_H - 2
    tile = maze_area // max(w, h)       # tile calculé sur la zone utile

    maze_px_w = (w * tile) - 2  # largeur  réelle du maze en pixels
    maze_px_h = (h * tile) - 2  # hauteur  réelle du maze en pixels
    win_w = maze_px_w + 2      # fenêtre  = maze + marges latérales
    win_h = maze_px_h + FOOTER_H + 2

    app = application.App(win_w, win_h)
    maze = maze_genetator.Maze(
        app, rows=h, cols=w, tile=tile, is_perfect=False
    )
    animator = animation.Animator(app, maze, entry=entry_, quit=exit_)
    ctrl = controller.Controller(
        app, maze, animator, entry=entry_, exit_=exit_
    )

    animator.run_generate()

    if not functions.validate_config(app, maze, animator, entry_, exit_, w, h):
        exit(1)

    animator.run_solve()

    maze.export_to_file(out, entry_, exit_)
    maze.draw(entry_, exit_)
    app.run(ctrl.on_key)
