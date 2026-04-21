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
        self.start = (entry[1], entry[0])
        self.end = (exit_[1], exit_[0])
        self._solve_state: str = 'hidden'

    def on_key(self, keycode: int, data: Any) -> int:
        if keycode in [49, 65436]:
            self._solve_state = 'hidden'
            self.animator.run_generate()
            self.maze.draw(self.entry, self.exit_)
            self.app.run(self.on_key)

        elif keycode in [50, 65433]:
            if self._solve_state == 'hidden':
                print("Je dessigne")
                self._solve_state = 'visible'
                self.animator.run_solve()
                self.app.run(self.on_key)

            elif self._solve_state == 'visible':
                print("Je dessigne pas")
                self._solve_state = 'hidden'
                self.maze.draw(self.entry, self.exit_)

        elif keycode in [51, 65435]:
            self.app.cycle_wall_color()
            self.maze.draw(self.entry, self.exit_)

        elif keycode in [52, 65430]:
            self.app.quit()

        return 0
