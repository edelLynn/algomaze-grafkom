from typing import Iterator

import pygame


def bresenham(
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> Iterator[tuple[int, int]]:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)

    step_x = 1 if x0 < x1 else -1
    step_y = 1 if y0 < y1 else -1

    error = dx + dy

    while True:
        yield x0, y0

        if x0 == x1 and y0 == y1:
            break

        doubled_error = 2 * error

        if doubled_error >= dy:
            error += dy
            x0 += step_x

        if doubled_error <= dx:
            error += dx
            y0 += step_y


def draw_line(
    surface: pygame.Surface,
    color: tuple[int, int, int],
    start: tuple[int, int],
    end: tuple[int, int],
    thickness: int = 1,
) -> None:
    half_thickness = thickness // 2

    for x, y in bresenham(start[0], start[1], end[0], end[1]):
        surface.fill(
            color,
            (
                x - half_thickness,
                y - half_thickness,
                thickness,
                thickness,
            ),
        )


if __name__ == "__main__":
    points = list(bresenham(0, 0, 5, 3))

    assert points[0] == (0, 0)
    assert points[-1] == (5, 3)
    assert len(points) == 6

    print("Tes Bresenham berhasil:", points)
