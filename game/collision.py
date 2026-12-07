import pygame

from core.maze import E, S, U, W, Maze


def aabb_overlap(first: pygame.Rect, second: pygame.Rect) -> bool:
    return (
        first.left < second.right
        and first.right > second.left
        and first.top < second.bottom
        and first.bottom > second.top
    )


def collides(rect: pygame.Rect, walls: list[pygame.Rect]) -> bool:
    return any(aabb_overlap(rect, wall) for wall in walls)


def maze_wall_rects(
    maze: Maze,
    cell_size: int,
    origin: tuple[int, int],
    thickness: int,
) -> list[pygame.Rect]:
    origin_x, origin_y = origin
    half_thickness = thickness // 2
    wall_rects = []

    for row in range(maze.rows):
        for col in range(maze.cols):
            x = origin_x + col * cell_size
            y = origin_y + row * cell_size
            walls = maze.walls[row][col]

            if walls & U:
                wall_rects.append(
                    pygame.Rect(
                        x - half_thickness,
                        y - half_thickness,
                        cell_size + thickness,
                        thickness,
                    )
                )

            if walls & W:
                wall_rects.append(
                    pygame.Rect(
                        x - half_thickness,
                        y - half_thickness,
                        thickness,
                        cell_size + thickness,
                    )
                )

            if col == maze.cols - 1 and walls & E:
                wall_rects.append(
                    pygame.Rect(
                        x + cell_size - half_thickness,
                        y - half_thickness,
                        thickness,
                        cell_size + thickness,
                    )
                )

            if row == maze.rows - 1 and walls & S:
                wall_rects.append(
                    pygame.Rect(
                        x - half_thickness,
                        y + cell_size - half_thickness,
                        cell_size + thickness,
                        thickness,
                    )
                )

    return wall_rects


if __name__ == "__main__":
    from core.maze import Maze

    maze = Maze(2, 2)
    walls = maze_wall_rects(maze, 20, (10, 10), 2)

    player_on_wall = pygame.Rect(15, 10, 10, 10)
    player_inside_cell = pygame.Rect(14, 14, 4, 4)

    assert collides(player_on_wall, walls)
    assert not collides(player_inside_cell, walls)

    print("Tes AABB dengan dinding berhasil.")
