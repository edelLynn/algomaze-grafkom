import pygame
from game.collision import maze_wall_rects
from core.maze import Cell
from game.collision import collides


class Player:
    def __init__(
        self,
        cell_size: int,
        origin: tuple[int, int],
        start_cell: Cell,
        speed_cells: float = 5.0,
    ):
        self.cell_size = cell_size
        self.origin = origin
        self.start_cell = start_cell
        self.size = max(4, int(cell_size * 0.5))
        self.speed = speed_cells * cell_size
        self.reset()

    def reset(self) -> None:
        row, col = self.start_cell
        origin_x, origin_y = self.origin

        self.x = origin_x + col * self.cell_size
        self.x += (self.cell_size - self.size) / 2

        self.y = origin_y + row * self.cell_size
        self.y += (self.cell_size - self.size) / 2

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            round(self.x),
            round(self.y),
            self.size,
            self.size,
        )

    @property
    def cell(self) -> Cell:
        origin_x, origin_y = self.origin
        center_x = self.x + self.size / 2
        center_y = self.y + self.size / 2

        col = int((center_x - origin_x) // self.cell_size)
        row = int((center_y - origin_y) // self.cell_size)

        return row, col

    def move(
        self,
        dx: int,
        dy: int,
        dt: float,
        walls: list[pygame.Rect],
    ) -> None:
        if not (dx or dy):
            return

        distance = self.speed * dt

        if dx and dy:
            distance *= 0.7071

        old_x = self.x
        self.x += dx * distance

        if collides(self.rect, walls):
            self.x = old_x

        old_y = self.y
        self.y += dy * distance

        if collides(self.rect, walls):
            self.y = old_y
