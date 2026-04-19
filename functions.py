import application
import maze_genetator
import animation


def lerp_color(c1: int, c2: int, t: float) -> int:
    r = int(
        ((c1 >> 16) & 0xFF) + (((c2 >> 16) & 0xFF) - ((c1 >> 16) & 0xFF)) * t
    )
    g = int(
        ((c1 >> 8) & 0xFF) + (((c2 >> 8) & 0xFF) - ((c1 >> 8) & 0xFF)) * t
    )
    b = int(
        (c1 & 0xFF) + ((c2 & 0xFF) - (c1 & 0xFF)) * t
    )
    return (r << 16) | (g << 8) | b


def validate_config(
        app: 'application.App',
        maze: 'maze_genetator.Maze',
        animator: 'animation.Animator',
        entry: tuple[int, int], exit_: tuple[int, int],
        w: int, h: int) -> bool:
    # entry/exit_ sont en (x, y) = (col, row)
    ec, er = entry   # ec = col = x,  er = row = y
    xc, xr = exit_   # xc = col = x,  xr = row = y

    errors: list[str] = []

    # --- Hors limites ---
    if not (0 <= er < h and 0 <= ec < w):
        errors.append("ENTRY OUT OF BOUNDS")
        errors.append(f"GOT  {ec},{er}  MAX {w-1},{h-1}")
    if not (0 <= xr < h and 0 <= xc < w):
        errors.append("EXIT OUT OF BOUNDS")
        errors.append(f"GOT  {xc},{xr}  MAX {w-1},{h-1}")

    if errors:
        animator.run_error(errors)
        return False

    # Pour tester murs et resolvabilite le labyrinthe doit etre genere
    blocked = maze.blocked

    # --- Dans un mur (blocked) --- blocked stocke en (row, col) = (y, x)
    entry_rc = (er, ec)
    exit_rc  = (xr, xc)
    wall_errors: list[str] = []
    if entry_rc in blocked:
        wall_errors.append("ENTRY IS IN A WALL")
        wall_errors.append(f"ENTRY  {ec},{er}")
    if exit_rc in blocked:
        wall_errors.append("EXIT IS IN A WALL")
        wall_errors.append(f"EXIT  {xc},{xr}")

    if wall_errors:
        animator.run_error(wall_errors)
        return False

    # --- Non resolvable ---
    # maze.solve(entry, exit_)
    # if not maze.path:
    #     animator.run_error(
    #         ["NOT RESOLVED", "NO PATH FOUND"]
    #     )
    #     return False

    return True
