import os
import maze_genetator
import animation
import controller
import application
import functions


def main():
    W = int(os.getenv('WIDTH', '50'))
    H = int(os.getenv('HEIGHT', '50'))

    CONFIG = {
        'WIDTH': W,
        'HEIGHT': H,
        'ENTRY': tuple(map(int, os.getenv('ENTRY', '0,0').split(','))),
        'EXIT': tuple(map(int, os.getenv('EXIT', f'{40},{39}').split(','))),
        'OUTPUT_FILE': os.getenv('OUTPUT_FILE', 'maze.txt'),
    }

    ENTRY = CONFIG['ENTRY']
    EXIT = CONFIG['EXIT']
    OUTPUT_FILE = CONFIG['OUTPUT_FILE']

    TILE = 800 // max(W, H)

    app = application.App(W * TILE, H * TILE)
    maze = maze_genetator.Maze(app, rows=H, cols=W, tile=TILE, perfect=True)
    animator = animation.Animator(app, maze, entry=ENTRY, quit=EXIT)
    ctrl = controller.Controller(app, maze, animator, entry=ENTRY, exit_=EXIT)

    print(f"A-Maze-ing - Config: {W}x{H}, Entry: {ENTRY}, Exit: {EXIT}")
    if not maze.show_42:
        print("Pattern 42 désactivé (maze trop petit)")
    else:
        print("✓ Pattern 42 activé")

    animator.run_generate()

    if not functions.validate_config(app, maze, animator, ENTRY, EXIT, W, H):
        print("✗ Configuration invalide – voir message a l'ecran.")
        exit(1)

    animator.run_solve()

    maze.export_to_file(OUTPUT_FILE, ENTRY, EXIT)
    maze.draw(ENTRY, EXIT)
    app.run(ctrl.on_key)


if __name__ == "__main__":
    main()
