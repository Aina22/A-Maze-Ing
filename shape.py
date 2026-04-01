import application


class Shape:
    def __init__(self, app: 'application.App') -> None:
        self.app = app

    def draw_rect(self, x: int, y: int, w: int, h: int, color: int) -> None:
        for row in range(y, y + h):
            for col in range(x, x + w):
                self.app.put_pixel(col, row, color)

    def draw_hline(
            self,
            x: int,
            y: int,
            length: int,
            thickness: int,
            color: int
    ) -> None:
        self.draw_rect(x, y, length, thickness, color)

    def draw_vline(
            self,
            x: int,
            y: int,
            height: int,
            thickness: int,
            color: int
    ) -> None:
        self.draw_rect(x, y, thickness, height, color)

    def draw_square(
            self, x: int, y: int, size: int, color: int,
            border_color: int = None,
            border_thickness: int = 1
    ) -> None:
        if color is not None:
            self.draw_rect(
                x + border_thickness, y + border_thickness,
                size - 2 * border_thickness, size - 2 * border_thickness,
                color
            )
        if border_color is not None:
            self.draw_hline(x, y, size, border_thickness, border_color)
            self.draw_hline(
                x,
                y + size - border_thickness,
                size,
                border_thickness,
                border_color
            )
            self.draw_vline(x, y, size, border_thickness, border_color)
            self.draw_vline(
                x + size - border_thickness,
                y,
                size,
                border_thickness,
                border_color
            )

    def draw_cell_wall(
            self, x: int, y: int, tile: int, ep: int,
            north: bool, south: bool, west: bool, east: bool,
            color: int
    ) -> None:
        if north:
            self.draw_hline(x, y, tile, ep, color)
        if south:
            self.draw_hline(x, y + tile - ep, tile, ep, color)
        if west:
            self.draw_vline(x, y, tile, ep, color)
        if east:
            self.draw_vline(x + tile - ep, y, tile, ep, color)
