import random


U = 1
E = 2
S = 4
W = 8

ALL_WALLS = U | E | S | W

ARAH = {
    U: (-1, 0),
    E: (0, 1),
    S: (1, 0),
    W: (0, -1),
}

ARAH_LAWANAN = {
    U: S,
    E: W,
    S: U,
    W: E,
}

Cell = tuple[int, int]


class Maze:
    def __init__(self, rows: int, cols: int):
        if rows < 2 or cols < 2:
            raise ValueError("Ukuran labirin minimal 2x2")

        self.rows = rows
        self.cols = cols
        self.walls = [
            [ALL_WALLS for _ in range(cols)]
            for _ in range(rows)
        ]
        self.start: Cell = (0, 0)
        self.goal: Cell = (rows - 1, cols - 1)

    def cek_koordinat(self, row: int, col: int) -> bool:
        return (
            0 <= row < self.rows
            and 0 <= col < self.cols
        )

    def buka_dinding(self, row: int, col: int, arah: int) -> None:
        if arah not in ARAH:
            raise ValueError("Arah dinding tidak dikenal")

        if not self.cek_koordinat(row, col):
            raise ValueError("Koordinat sel di luar labirin")

        delta_row, delta_col = ARAH[arah]
        next_row = row + delta_row
        next_col = col + delta_col

        if not self.cek_koordinat(next_row, next_col):
            raise ValueError("Tidak bisa membuka dinding luar")

        self.walls[row][col] &= ~arah
        self.walls[next_row][next_col] &= ~ARAH_LAWANAN[arah]

    def tetangga_terbuka(self, row: int, col: int) -> list[Cell]:
        tetangga = []

        for arah, (delta_row, delta_col) in ARAH.items():
            if not (self.walls[row][col] & arah):
                next_row = row + delta_row
                next_col = col + delta_col
                tetangga.append((next_row, next_col))

        return tetangga


def generate_maze(rows: int, cols: int, seed=None) -> Maze:
    randomizer = random.Random(seed)

    maze = Maze(rows, cols)
    visited = {maze.start}
    stack = [maze.start]

    while stack:
        row, col = stack[-1]
        pilihan = []

        for arah, (delta_row, delta_col) in ARAH.items():
            next_row = row + delta_row
            next_col = col + delta_col
            next_cell = (next_row, next_col)

            if (
                maze.cek_koordinat(next_row, next_col)
                and next_cell not in visited
            ):
                pilihan.append((arah, next_cell))

        if pilihan:
            arah, next_cell = randomizer.choice(pilihan)

            maze.buka_dinding(row, col, arah)
            visited.add(next_cell)
            stack.append(next_cell)
        else:
            stack.pop()

    return maze


if __name__ == "__main__":
    maze = generate_maze(10, 10, seed=42)

    visited = {maze.start}
    stack = [maze.start]

    while stack:
        current = stack.pop()

        for neighbor in maze.tetangga_terbuka(*current):
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append(neighbor)

    assert len(visited) == maze.rows * maze.cols
    print("Generator berhasil: semua sel terhubung.")
