from collections import deque

from core.maze import Cell, Maze


def bfs(
    maze: Maze,
    start: Cell,
    goal: Cell,
) -> tuple[list[Cell], list[Cell]]:
    if not maze.cek_koordinat(*start):
        raise ValueError("Posisi awal di luar labirin")

    if not maze.cek_koordinat(*goal):
        raise ValueError("Posisi tujuan di luar labirin")

    antrean = deque([start])
    dikunjungi = {start}
    asal = {start: None}
    urutan = []

    while antrean:
        current = antrean.popleft()
        urutan.append(current)

        if current == goal:
            break

        for neighbor in maze.tetangga_terbuka(*current):
            if neighbor not in dikunjungi:
                dikunjungi.add(neighbor)
                asal[neighbor] = current
                antrean.append(neighbor)

    if goal not in asal:
        return urutan, []

    jalur = []
    current = goal

    while current is not None:
        jalur.append(current)
        current = asal[current]

    jalur.reverse()
    return urutan, jalur


if __name__ == "__main__":
    from core.maze import Maze, E, S

    maze = Maze(2, 2)
    maze.buka_dinding(0, 0, E)
    maze.buka_dinding(0, 1, S)

    urutan, jalur = bfs(maze, maze.start, maze.goal)

    assert jalur == [(0, 0), (0, 1), (1, 1)]
    print("Tes BFS berhasil:", jalur)
