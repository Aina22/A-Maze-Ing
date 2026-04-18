import application
import maze_genetator
import animation
from typing import Any


class Controller:
    def __init__(
            self, app: application.App,
            maze: maze_genetator.Maze,
            animator: animation.Animator,
            entry: tuple[int, int], exit_: tuple[int, int]
    ) -> None:
        self.app = app
        self.maze = maze
        self.animator = animator
        self.entry = entry
        self.exit_ = exit_
        self.start = (entry[0], entry[1])
        self.end = (exit_[0], exit_[1])
        # Etats du cycle pour la touche 2 :
        #   'unsolved' -> 1er appui : lance l'animation de resolution
        #   'visible'  -> path visible en lignes, appui suivant : cache
        #   'hidden'   -> path cache, appui suivant : re-affiche sans animer
        self._solve_state: str = 'unsolved'

    def on_key(self, keycode: int, data: Any) -> int:

        # Touche 1 / numpad1 : regenerer le labyrinthe
        if keycode in [49, 65436]:
            self._solve_state = 'unsolved'
            self.animator.run_generate()
            self.maze.draw(self.entry, self.exit_)
            self.app.run(self.on_key)

        # Touche 2 / numpad2 : cycle solve -> hide -> show -> hide -> ...
        elif keycode in [50, 65433]:
            if self._solve_state == 'unsolved':
                # 1er appui : animation du path
                self.animator.run_solve()
                self._solve_state = 'visible'
                # run_solve termine la mlx_loop, on relance l'event loop
                self.app.run(self.on_key)

            elif self._solve_state == 'visible':
                # 2eme appui : cacher le path
                self._solve_state = 'hidden'
                self.maze.draw(self.entry, self.exit_)

            elif self._solve_state == 'hidden':
                # 3eme appui : re-afficher le path complet sans ré-animer
                self._solve_state = 'visible'
                self.animator.draw_solved()

        # Touche 3 / numpad3 : changer la couleur des murs
        elif keycode in [51, 65435]:
            self.app.cycle_wall_color()
            if self._solve_state == 'visible':
                self.animator.draw_solved()
            else:
                self.maze.draw(self.entry, self.exit_)

        # Touche 4 / numpad4 : quitter
        elif keycode in [52, 65430]:
            self.app.quit()

        return 0
