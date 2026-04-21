import maze_genetator
import animation
import controller
import application
import functions
import sys


def import_to_file(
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
            print(f"Error: File '{sys.argv[1]}' not found.")
            sys.exit(1)
    else:
        print("Error: No configuration file provided.")
        print("Usage: python3 a_maze_ing.py config.txt")
        sys.exit(1)

    w = int(file_conf.get('WIDTH', 50))
    h = int(file_conf.get('HEIGHT', 50))

    entry_raw = file_conf.get('ENTRY')
    if entry_raw:
        x_str, y_str = entry_raw.split(',')
        entry_: tuple[int, int] = (int(x_str), int(y_str))
    else:
        entry_ = (0, 0)

    exit_raw = file_conf.get('EXIT')
    if exit_raw:
        x_str, y_str = exit_raw.split(',')
        exit_: tuple[int, int] = (int(x_str), int(y_str))
    else:
        exit_ = (w - 1, h - 1)

    output_file = file_conf.get('OUTPUT_FILE', 'maze.txt')
    perfect_raw = file_conf.get('PERFECT', 'True')
    perfect: bool = True if perfect_raw == 'True' else False
    return w, h, entry_, exit_, output_file, perfect


if __name__ == "__main__":
    w, h, entry_, exit_, output, is_perfect = import_to_file()

    footer_h = 30

    win_size = 850
    maze_area = win_size - footer_h - 2
    tile = maze_area // max(w, h)

    maze_px_w = (w * tile) - 2
    maze_px_h = (h * tile) - 2
    win_w = maze_px_w + 2
    win_h = maze_px_h + footer_h + 2

    app = application.App(win_w, win_h)
    maze = maze_genetator.Maze(
        app, rows=h, cols=w, tile=tile, is_perfect=is_perfect
    )
    animator = animation.Animator(app, maze, entry=entry_, quit=exit_)
    ctrl = controller.Controller(
        app, maze, animator, entry=entry_, exit_=exit_, output_file=output
    )

    animator.run_generate()

    if not functions.validate_config(app, maze, animator, entry_, exit_, w, h):
        exit(1)

    # Résoudre et exporter le labyrinthe initial
    ctrl._export_and_draw()

    app.run(ctrl.on_key)
