import shape
import utils
import mlx  # type: ignore
from typing import Any, Callable


class App:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.mlx: Any = mlx.Mlx()
        self.mlx_ptr = self.mlx.mlx_init()
        self.win = self.mlx.mlx_new_window(
            self.mlx_ptr,
            self.w, self.h,
            "A-Maze-ing"
        )
        self.img = self.mlx.mlx_new_image(self.mlx_ptr, self.w, self.h)
        self.data, self.bpp, self.sl, _ = self.mlx.mlx_get_data_addr(self.img)
        self.wall_color = 0xFF00AA
        self.shape = shape.Shape(self)

    def put_pixel(self, x: int, y: int, color: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            off = y * self.sl + x * (self.bpp // 8)
            self.data[off] = (color >> 0) & 0xFF
            self.data[off + 1] = (color >> 8) & 0xFF
            self.data[off + 2] = (color >> 16) & 0xFF
            self.data[off + 3] = 0xFF

    def clear(self) -> None:
        for y in range(self.h):
            for x in range(self.w):
                self.put_pixel(x, y, 0x000000)

    def draw_rect(self, x: int, y: int, w: int, h: int, color: int) -> None:
        self.shape.draw_rect(x, y, w, h, color)

    def draw_text(self, text: str, cx: int, cy: int,
                  color: int, scale: int = 3) -> None:
        char_slot = (utils.font_w + utils.font_spacing) * scale
        total_w = char_slot * len(text) - utils.font_spacing * scale
        total_h = utils.font_h * scale
        x0 = cx - total_w // 2
        y0 = cy - total_h // 2
        for i, ch in enumerate(text.upper()):
            bitmap = utils.font.get(ch, utils.font[' '])
            char_x = x0 + i * char_slot
            for row, bits in enumerate(bitmap):
                for col in range(utils.font_w):
                    if bits & (1 << (7 - col)):
                        self.shape.draw_rect(
                            char_x + col * scale,
                            y0 + row * scale,
                            scale, scale, color
                        )

    def show(self) -> None:
        self.mlx.mlx_put_image_to_window(
            self.mlx_ptr,
            self.win,
            self.img,
            0, 0
        )

    def run(self, on_key_cb: Callable[..., int]) -> None:
        self.mlx.mlx_key_hook(self.win, on_key_cb, None)
        self.mlx.mlx_hook(self.win, 33, 0, self.on_close, None)
        self.mlx.mlx_loop(self.mlx_ptr)

    def run_loop_hook(
        self,
        render_cb: Callable[..., int],
        state: dict[str, Any],
        on_key_cb: Callable[..., int]
    ) -> None:
        self.mlx.mlx_loop_hook(self.mlx_ptr, render_cb, state)
        self.mlx.mlx_key_hook(self.win, on_key_cb, state)
        self.mlx.mlx_hook(self.win, 33, 0, self.on_close, None)
        self.mlx.mlx_loop(self.mlx_ptr)

    def on_close(self, data: Any) -> int:
        self.mlx.mlx_loop_exit(self.mlx_ptr)
        return 0

    def quit(self) -> None:
        self.mlx.mlx_loop_exit(self.mlx_ptr)

    WALL_COLORS = [
        0x0088FF,
        0xFF0055,
        0xFF4400,
        0xAAFF00,
        0x00FFAA,
        0x6600FF,
        0xFF00CC,
        0xFFAA00,
        0x00FFFF,
        0xFF3333,
    ]

    def cycle_wall_color(self) -> None:
        idx = self.WALL_COLORS.index(self.wall_color) \
              if self.wall_color in self.WALL_COLORS else 0
        self.wall_color = self.WALL_COLORS[(idx + 1) % len(self.WALL_COLORS)]

    def draw_header_footer(
        self,
        footer_lines: list[str],
        footer_h: int
    ) -> None:
        """Dessine le titre centré en haut et les infos en bas."""

        sep_y = self.h - footer_h
        for x in range(self.w):
            self.put_pixel(x, sep_y, self.wall_color)

        n = len(footer_lines)
        for i, text in enumerate(footer_lines):
            fx = self.w * (i + 1) // (n + 1)
            fy = sep_y + footer_h // 2
            self.draw_text(text, fx, fy, self.wall_color, scale=1)
