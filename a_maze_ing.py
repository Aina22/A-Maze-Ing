import os
import maze_genetator
import animation
import controller
import application
import functions


def main():
    w = int(os.getenv('WIDTH', '50'))
    h = int(os.getenv('HEIGHT', '50'))

    config = {
        'WIDTH': w,
        'HEIGHT': h,
        'ENTRY': tuple(map(int, os.getenv('ENTRY', '0,0').split(','))),
        'EXIT': tuple(map(int, os.getenv('EXIT', f'{49},{20}').split(','))),
        'OUTPUT_FILE': os.getenv('OUTPUT_FILE', 'maze.txt'),
    }

    entry_ = config['ENTRY']
    exit_ = config['EXIT']
    output_file = config['OUTPUT_FILE']

    tile = 800 // max(w, h)

    app = application.App(w * tile, h * tile)
    maze = maze_genetator.Maze(app, rows=h, cols=w, tile=tile, perfect=False)
    animator = animation.Animator(app, maze, entry=entry_, quit=exit_)
    ctrl = controller.Controller(
        app, maze, animator, entry=entry_, exit_=exit_
    )

    animator.run_generate()

    if not functions.validate_config(app, maze, animator, entry_, exit_, w, h):
        exit(1)

    animator.run_solve()

    maze.export_to_file(output_file, entry_, exit_)
    maze.draw(entry_, exit_)
    app.run(ctrl.on_key)


if __name__ == "__main__":
    main()
