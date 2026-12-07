import random
import pygame

from algoritma.bfs import bfs
from core.maze import E, S, U, W, generate_maze
from game.collision import maze_wall_rects
from game.player import Player
from grafik.raster import draw_line


WIDTH = 960
HEIGHT = 540

BG = (24, 26, 32)
FLOOR = (40, 44, 54)
PANEL = (32, 35, 44)
WALL_COLOR = (200, 205, 215)
WALL_THICKNESS = 3
START_COLOR = (70, 200, 120)
GOAL_COLOR = (240, 90, 90)
PLAYER_COLOR = (80, 170, 255)
COIN_COLOR = (255, 190, 50)
BUFF_COLOR = (180, 100, 255)
NERF_COLOR = (255, 90, 90)
BFS_VISITED_COLOR = (80, 130, 190)
BFS_VISITED_ALPHA = 110
BFS_PATH_COLOR = (255, 214, 10)
TEXT = (235, 235, 235)
MUTED = (150, 155, 170)

BUTTON = (55, 62, 80)
BUTTON_HOVER = (80, 92, 120)
BUTTON_SELECTED = (65, 100, 145)


def cell_to_pixel(cell, origin, cell_size):
    row, col = cell
    origin_x, origin_y = origin

    x = origin_x + col * cell_size
    y = origin_y + row * cell_size

    return x, y


def format_time(seconds):
    total_seconds = int(seconds)
    minutes = total_seconds // 60
    seconds_remainder = total_seconds % 60

    return f"{minutes:02d}:{seconds_remainder:02d}"


def gambar_button(screen, rect, label, font, mouse_pos, selected=False):
    if selected:
        color = BUTTON_SELECTED
    elif rect.collidepoint(mouse_pos):
        color = BUTTON_HOVER
    else:
        color = BUTTON

    pygame.draw.rect(screen, color, rect, border_radius=8)

    text = font.render(label, True, TEXT)
    screen.blit(text, text.get_rect(center=rect.center))


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    bfs_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.display.set_caption("Projek ALGOMAZE")

    big_font = pygame.font.Font(None, 72)
    mid_font = pygame.font.Font(None, 34)
    small_font = pygame.font.Font(None, 26)

    menu_buttons = [
        ("Mulai", pygame.Rect((WIDTH - 240) // 2, 250, 240, 48)),
        ("Petunjuk", pygame.Rect((WIDTH - 240) // 2, 310, 240, 48)),
        ("Keluar", pygame.Rect((WIDTH - 240) // 2, 370, 240, 48)),
    ]

    size_buttons = [
        ("Kecil (10x10)", pygame.Rect(90, 250, 230, 56)),
        ("Sedang (20x20)", pygame.Rect(365, 250, 230, 56)),
        ("Besar (30x30)", pygame.Rect(640, 250, 230, 56)),
    ]

    size_dimensions = {
        "Kecil (10x10)": (10, 10),
        "Sedang (20x20)": (20, 20),
        "Besar (30x30)": (30, 30),
    }

    help_back_button = pygame.Rect((WIDTH - 240) // 2, 400, 240, 48)
    size_back_button = pygame.Rect(240, 400, 200, 48)
    continue_button = pygame.Rect(520, 400, 200, 48)
    bfs_button = pygame.Rect(720, 350, 220, 48)
    reset_button = pygame.Rect(720, 405, 220, 44)
    play_back_button = pygame.Rect(720, 460, 220, 48)

    result_buttons = [
        ("MAIN LAGI", pygame.Rect(260, 420, 200, 48)),
        ("MENU UTAMA", pygame.Rect(500, 420, 200, 48)),
    ]

    #fitur coin
    coins = set()
    coin_spots = set()
    score = 0

    #buff
    buff_cell = None
    buff_item_cell = None
    buff_timer = 0.0
    base_speed = 0.0

    #nerf
    nerf_timer = 0.0
    last_player_cell = None

    visited_cells = set()
    path_cells = set()

    bfs_order = []
    bfs_path = []
    bfs_index = 0
    bfs_timer = 0.0
    bfs_interval = 0.0
    bfs_running = False

    state = "menu"
    maze = None
    player = None
    wall_rects = []
    selected_size = None
    elapsed = 0.0
    steps = 0
    running = True
    clock = pygame.time.Clock()

    def reset_run():
        nonlocal coins
        nonlocal score
        nonlocal buff_cell
        nonlocal buff_timer
        nonlocal nerf_timer
        nonlocal last_player_cell
        nonlocal elapsed
        nonlocal steps
        nonlocal bfs_index
        nonlocal bfs_timer
        nonlocal bfs_interval
        nonlocal bfs_running

        player.reset()
        coins = set(coin_spots)
        score = 0
        buff_cell = buff_item_cell
        buff_timer = 0.0
        nerf_timer = 0.0
        last_player_cell = maze.start
        elapsed = 0.0
        steps = 0
        visited_cells.clear()
        path_cells.clear()
        bfs_order.clear()
        bfs_path.clear()
        bfs_index = 0
        bfs_timer = 0.0
        bfs_interval = 0.0
        bfs_running = False

    #input player
    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "menu":
                    for label, rect in menu_buttons:
                        if rect.collidepoint(event.pos):
                            if label == "Mulai":
                                state = "size"
                                selected_size = None
                            elif label == "Petunjuk":
                                state = "help"
                            elif label == "Keluar":
                                running = False
                            break

                elif state == "size":
                    for label, rect in size_buttons:
                        if rect.collidepoint(event.pos):
                            selected_size = label
                            break

                    if size_back_button.collidepoint(event.pos):
                        state = "menu"
                    elif (
                        selected_size is not None
                        and continue_button.collidepoint(event.pos)
                    ):
                        rows, cols = size_dimensions[selected_size]
                        maze = generate_maze(rows, cols)

                        available_cells = [
                            (row, col)
                            for row in range(rows)
                            for col in range(cols)
                            if (row, col) not in (maze.start, maze.goal)
                        ]

                        coin_count = min(5, len(available_cells))
                        coin_spots = set(
                            random.sample(available_cells, coin_count)
                        )
                        coins = set(coin_spots)

                        buff_candidates = [
                            cell
                            for cell in available_cells
                            if cell not in coin_spots
                        ]
                        buff_item_cell = (
                            random.choice(buff_candidates)
                            if buff_candidates
                            else None
                        )
                        buff_cell = buff_item_cell

                        grid_area = pygame.Rect(40, 80, 620, 420)
                        cell_size = min(
                            grid_area.width // cols,
                            grid_area.height // rows,
                        )

                        grid_width = cell_size * cols
                        grid_height = cell_size * rows
                        origin = (
                            grid_area.centerx - grid_width // 2,
                            grid_area.centery - grid_height // 2,
                        )

                        wall_rects = maze_wall_rects(
                            maze,
                            cell_size,
                            origin,
                            WALL_THICKNESS,
                        )
                        player = Player(cell_size, origin, maze.start)
                        base_speed = player.speed
                        last_player_cell = maze.start

                        score = 0
                        elapsed = 0.0
                        steps = 0
                        buff_timer = 0.0
                        nerf_timer = 0.0
                        visited_cells.clear()
                        path_cells.clear()
                        bfs_order.clear()
                        bfs_path.clear()
                        bfs_index = 0
                        bfs_timer = 0.0
                        bfs_interval = 0.0
                        bfs_running = False
                        state = "play"

                elif state == "help":
                    if help_back_button.collidepoint(event.pos):
                        state = "menu"

                elif state == "play":
                    if bfs_button.collidepoint(event.pos) and not bfs_running:
                        bfs_order, bfs_path = bfs(
                            maze,
                            maze.start,
                            maze.goal,
                        )

                        visited_cells.clear()
                        path_cells.clear()
                        bfs_index = 0
                        bfs_timer = 0.0
                        bfs_interval = 3.0 / max(1, len(bfs_order))
                        bfs_running = True

                    elif reset_button.collidepoint(event.pos):
                        reset_run()

                    elif play_back_button.collidepoint(event.pos):
                        state = "size"

                elif state == "result":
                    for label, rect in result_buttons:
                        if rect.collidepoint(event.pos):
                            if label == "MAIN LAGI":
                                reset_run()
                                state = "play"
                            elif label == "MENU UTAMA":
                                state = "menu"
                            break

        #kontrol pemain
        if state == "play":
            elapsed += dt

        if state == "play" and bfs_running:
            bfs_timer += dt

            while (
                bfs_timer >= bfs_interval
                and bfs_index < len(bfs_order)
            ):
                visited_cells.add(bfs_order[bfs_index])
                bfs_index += 1
                bfs_timer -= bfs_interval

            if bfs_index >= len(bfs_order):
                path_cells = set(bfs_path)
                bfs_running = False

        elif state == "play":
            if buff_timer > 0:
                buff_timer = max(0.0, buff_timer - dt)

            if nerf_timer > 0:
                nerf_timer = max(0.0, nerf_timer - dt)

            buff_multiplier = 1.5 if buff_timer > 0 else 1.0
            nerf_multiplier = 0.5 if nerf_timer > 0 else 1.0
            player.speed = base_speed * buff_multiplier * nerf_multiplier

            keys = pygame.key.get_pressed()

            dx = int(keys[pygame.K_RIGHT] or keys[pygame.K_d])
            dx -= int(keys[pygame.K_LEFT] or keys[pygame.K_a])

            dy = int(keys[pygame.K_DOWN] or keys[pygame.K_s])
            dy -= int(keys[pygame.K_UP] or keys[pygame.K_w])

            player.move(dx, dy, dt, wall_rects)

            if player.cell in coins:
                coins.remove(player.cell)
                score += 10

            if player.cell == buff_cell:
                buff_cell = None
                buff_timer = 5.0

            current_cell = player.cell

            if current_cell != last_player_cell:
                steps += 1

                if (
                    current_cell not in (maze.start, maze.goal)
                    and len(maze.tetangga_terbuka(*current_cell)) == 1
                ):
                    nerf_timer = 3.0

                last_player_cell = current_cell

            buff_multiplier = 1.5 if buff_timer > 0 else 1.0
            nerf_multiplier = 0.5 if nerf_timer > 0 else 1.0
            player.speed = base_speed * buff_multiplier * nerf_multiplier

            if player.cell == maze.goal:
                state = "result"

            #buff
            #nerf

        #bersihin frame
        screen.fill(BG)
        mouse_pos = pygame.mouse.get_pos()

        if state == "menu":
            title = big_font.render("Projek ALGOMAZE", True, TEXT)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, 110)))

            subtitle = small_font.render(
                "Belajar algoritma BFS lewat labirin",
                True,
                MUTED,
            )
            screen.blit(
                subtitle,
                subtitle.get_rect(center=(WIDTH // 2, 160)),
            )

            for label, rect in menu_buttons:
                gambar_button(screen, rect, label, mid_font, mouse_pos)

        elif state == "size":
            title = mid_font.render("PILIH UKURAN LABIRIN", True, TEXT)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, 130)))

            subtitle = small_font.render(
                "Klik ukuran yang ingin digunakan",
                True,
                MUTED,
            )
            screen.blit(
                subtitle,
                subtitle.get_rect(center=(WIDTH // 2, 180)),
            )

            for label, rect in size_buttons:
                gambar_button(
                    screen,
                    rect,
                    label,
                    small_font,
                    mouse_pos,
                    selected=(label == selected_size),
                )

            if selected_size is None:
                message = "Pilih ukuran dulu untuk melanjutkan"
            else:
                message = f"Ukuran dipilih: {selected_size}"

            text = small_font.render(message, True, TEXT)
            screen.blit(text, text.get_rect(center=(WIDTH // 2, 350)))

            gambar_button(
                screen,
                size_back_button,
                "Kembali",
                mid_font,
                mouse_pos,
            )

            if selected_size is not None:
                gambar_button(
                    screen,
                    continue_button,
                    "LANJUT",
                    mid_font,
                    mouse_pos,
                )

        elif state == "help":
            title = big_font.render("PETUNJUK", True, TEXT)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, 110)))

            instructions = [
                "Gerak: tombol panah atau WASD",
                "Kumpulkan koin untuk menambah score",
                "Item ungu memberi buff cepat",
                "Jalan buntu memberi nerf sementara",
            ]

            for i, line in enumerate(instructions):
                text = small_font.render(line, True, TEXT)
                screen.blit(
                    text,
                    text.get_rect(center=(WIDTH // 2, 210 + i * 35)),
                )

            gambar_button(
                screen,
                help_back_button,
                "Kembali",
                mid_font,
                mouse_pos,
            )

        elif state == "play":
            maze_area = pygame.Rect(20, 20, 660, 500)
            info_panel = pygame.Rect(700, 0, 260, HEIGHT)

            pygame.draw.rect(screen, FLOOR, maze_area, border_radius=8)
            pygame.draw.rect(screen, PANEL, info_panel)

            rows, cols = size_dimensions[selected_size]

            title = mid_font.render("Area Labirin", True, TEXT)
            screen.blit(
                title,
                title.get_rect(center=(maze_area.centerx, 45)),
            )

            grid_area = pygame.Rect(40, 80, 620, 420)
            cell_size = min(
                grid_area.width // cols,
                grid_area.height // rows,
            )

            grid_width = cell_size * cols
            grid_height = cell_size * rows
            start_x = grid_area.centerx - grid_width // 2
            start_y = grid_area.centery - grid_height // 2
            origin = (start_x, start_y)

            pygame.draw.rect(
                screen,
                FLOOR,
                (start_x, start_y, grid_width, grid_height),
            )

            bfs_overlay.fill((0, 0, 0, 0))

            for cell in visited_cells:
                x, y = cell_to_pixel(cell, origin, cell_size)
                cell_rect = pygame.Rect(x, y, cell_size, cell_size)

                pygame.draw.rect(
                    bfs_overlay,
                    (*BFS_VISITED_COLOR, BFS_VISITED_ALPHA),
                    cell_rect,
                )

            screen.blit(bfs_overlay, (0, 0))

            for row in range(rows):
                for col in range(cols):
                    cell = (row, col)
                    x, y = cell_to_pixel(cell, origin, cell_size)
                    cell_rect = pygame.Rect(x, y, cell_size, cell_size)
                    walls = maze.walls[row][col]

                    if cell in path_cells:
                        pygame.draw.rect(
                            screen,
                            BFS_PATH_COLOR,
                            cell_rect,
                        )

                    if walls & U:
                        draw_line(
                            screen,
                            WALL_COLOR,
                            (x, y),
                            (x + cell_size, y),
                            WALL_THICKNESS,
                        )

                    if walls & E:
                        draw_line(
                            screen,
                            WALL_COLOR,
                            (x + cell_size, y),
                            (x + cell_size, y + cell_size),
                            WALL_THICKNESS,
                        )

                    if walls & S:
                        draw_line(
                            screen,
                            WALL_COLOR,
                            (x, y + cell_size),
                            (x + cell_size, y + cell_size),
                            WALL_THICKNESS,
                        )

                    if walls & W:
                        draw_line(
                            screen,
                            WALL_COLOR,
                            (x, y),
                            (x, y + cell_size),
                            WALL_THICKNESS,
                        )

            for coin in coins:
                coin_x, coin_y = cell_to_pixel(
                    coin,
                    origin,
                    cell_size,
                )
                coin_center = (
                    coin_x + cell_size // 2,
                    coin_y + cell_size // 2,
                )

                pygame.draw.circle(
                    screen,
                    COIN_COLOR,
                    coin_center,
                    max(2, cell_size // 5),
                )

            if buff_cell is not None:
                buff_x, buff_y = cell_to_pixel(
                    buff_cell,
                    origin,
                    cell_size,
                )
                buff_center = (
                    buff_x + cell_size // 2,
                    buff_y + cell_size // 2,
                )

                pygame.draw.circle(
                    screen,
                    BUFF_COLOR,
                    buff_center,
                    max(2, cell_size // 4),
                )

            start_x_cell, start_y_cell = cell_to_pixel(
                maze.start,
                origin,
                cell_size,
            )
            goal_x_cell, goal_y_cell = cell_to_pixel(
                maze.goal,
                origin,
                cell_size,
            )

            marker_padding = max(2, cell_size // 4)

            start_rect = pygame.Rect(
                start_x_cell + marker_padding,
                start_y_cell + marker_padding,
                cell_size - marker_padding * 2,
                cell_size - marker_padding * 2,
            )

            goal_rect = pygame.Rect(
                goal_x_cell + marker_padding,
                goal_y_cell + marker_padding,
                cell_size - marker_padding * 2,
                cell_size - marker_padding * 2,
            )

            pygame.draw.rect(
                screen,
                START_COLOR,
                start_rect,
                border_radius=4,
            )

            pygame.draw.rect(
                screen,
                GOAL_COLOR,
                goal_rect,
                border_radius=4,
            )

            player_color = (
                NERF_COLOR if nerf_timer > 0 else PLAYER_COLOR
            )

            pygame.draw.circle(
                screen,
                player_color,
                player.rect.center,
                max(3, player.size // 2),
            )

            info_title = mid_font.render("INFO", True, TEXT)
            screen.blit(info_title, (720, 25))

            size_text = small_font.render(
                f"Ukuran: {selected_size}",
                True,
                TEXT,
            )
            screen.blit(size_text, (720, 70))

            score_text = small_font.render(
                f"Score: {score}",
                True,
                TEXT,
            )
            screen.blit(score_text, (720, 105))

            steps_text = small_font.render(
                f"Langkah: {steps}",
                True,
                TEXT,
            )
            screen.blit(steps_text, (720, 140))

            time_text = small_font.render(
                f"Waktu: {format_time(elapsed)}",
                True,
                TEXT,
            )
            screen.blit(time_text, (720, 175))

            if visited_cells:
                visited_text = small_font.render(
                    f"Sel BFS: {len(visited_cells)}",
                    True,
                    TEXT,
                )
                screen.blit(visited_text, (720, 210))

            if buff_timer > 0:
                buff_text = small_font.render(
                    f"Buff cepat: {buff_timer:.1f}s",
                    True,
                    BUFF_COLOR,
                )
                screen.blit(buff_text, (720, 245))

            if nerf_timer > 0:
                nerf_text = small_font.render(
                    f"NERF: MELAMBAT {nerf_timer:.1f}s",
                    True,
                    NERF_COLOR,
                )
                screen.blit(nerf_text, (720, 275))

            gambar_button(
                screen,
                bfs_button,
                "VISUALISASI BFS",
                small_font,
                mouse_pos,
            )

            gambar_button(
                screen,
                reset_button,
                "RESET",
                small_font,
                mouse_pos,
            )

            gambar_button(
                screen,
                play_back_button,
                "PILIH UKURAN",
                small_font,
                mouse_pos,
            )

        elif state == "result":
            title = big_font.render("LABIRIN SELESAI!", True, START_COLOR)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))

            result_lines = [
                f"Ukuran: {selected_size}",
                f"Langkah: {steps}",
                f"Waktu: {format_time(elapsed)}",
                f"Score: {score}",
                f"Sel BFS dikunjungi: {len(visited_cells) if visited_cells else '-'}",
            ]

            for i, line in enumerate(result_lines):
                text = mid_font.render(line, True, TEXT)
                screen.blit(
                    text,
                    text.get_rect(center=(WIDTH // 2, 200 + i * 40)),
                )

            for label, rect in result_buttons:
                gambar_button(screen, rect, label, small_font, mouse_pos)

        pygame.display.flip() # munculin frame baru

    pygame.quit()


if __name__ == "__main__":
    main()
