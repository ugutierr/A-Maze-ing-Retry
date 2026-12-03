"""Provide maze generation algorithms and their configuration types."""

import random
from enum import Enum

from mazegen.maze import Cell, Maze


class AlgorithmType(str, Enum):
    """Represent the maze generation algorithms supported."""

    DFS = "DFS"
    PRIM = "PRIM"
    PACMAN = "PACMAN"


class MazeGenerator:
    """Generate mazes using configurable generation algorithms."""

    def __init__(
        self, seed: None | str, perfect: bool, algorithm: AlgorithmType
    ) -> None:
        """Initialize a maze generator.

        Args:
            seed: Optional seed used to initialize the random number
                generator.
            perfect: Whether the generated maze must be a perfect maze.
            algorithm: Algorithm to use for maze generation.
        """
        self.seed = seed
        self.perfect = perfect
        self.algorithm = algorithm

    def generate(self, maze: Maze) -> None:
        """Generate a maze using the configured algorithm.

        The random number generator is initialized with the configured
        seed before generation starts. The selected algorithm must be
        compatible with the requested maze type.

        Args:
            maze: Maze instance to generate.

        Raises:
            ValueError: If the configured algorithm is incompatible with
                the requested maze type or if the maze is too small for
                the required 42 pattern.
        """
        maze.reset_maze()
        random.seed(self.seed)
        try:
            self._gen_42logo(maze)
        except ValueError as e:
            maze.warnings.append(str(e))
        match (self.perfect, self.algorithm):
            case (True, AlgorithmType.DFS):
                self._dfs_generator(maze)
            case (True, AlgorithmType.PRIM):
                self._prim_generator(maze)
            case (False, AlgorithmType.PACMAN):
                self._pacman_generator(maze)
            case _:
                raise ValueError(
                    f"Algorithm {self.algorithm} cannot generate a "
                    f"{'perfect' if self.perfect else 'non-perfect'} maze"
                )

    def _gen_42logo(self, maze: Maze) -> None:
        """Mark the cells occupied by the centered 42 pattern.

        The pattern is centered in the maze and marked using the
        ``logo42`` attribute of each affected cell. The center cell
        itself is excluded from the pattern.

        Args:
            maze: Maze in which the 42 pattern is placed.

        Raises:
            ValueError: If the maze is too small to contain the pattern.
        """
        pattern: tuple[str, ...] = (
            "#...###",
            "#.....#",
            "###.###",
            "..#.#..",
            "..#.###",
        )

        pattern_height: int = len(pattern)
        pattern_width: int = len(pattern[0])

        center_x: int = maze.width // 2
        center_y: int = maze.height // 2

        start_x: int = center_x - pattern_width // 2
        start_y: int = center_y - pattern_height // 2

        if (
            start_x < 0
            or start_y < 0
            or start_x + pattern_width > maze.width
            or start_y + pattern_height > maze.height
            or maze.height < 7
            or maze.width < 9
        ):
            raise ValueError("Maze is too small to display the 42 pattern.")

        for pattern_row, line in enumerate(pattern):
            for pattern_column, value in enumerate(line):
                if value != "#":
                    continue

                column: int = start_x + pattern_column
                row: int = start_y + pattern_row

                if column == center_x and row == center_y:
                    continue

                if (column, row) == maze.entry:
                    new_entry = random.choice(
                        [
                            cell
                            for row in maze.grid
                            for cell in row
                            if not cell.logo42
                            and cell not in (maze.entry_cell, maze.exit_cell)
                        ]
                    )
                    maze.entry = (new_entry.column, new_entry.row)
                    maze.entry_cell = new_entry
                    maze.warnings.append(
                        "Entry cell falls inside the 42 pattern,"
                        " it will be relocated."
                    )
                if (column, row) == maze.exit:
                    new_exit = random.choice(
                        [
                            cell
                            for row in maze.grid
                            for cell in row
                            if not cell.logo42
                            and cell not in (maze.entry_cell, maze.exit_cell)
                        ]
                    )
                    maze.exit = (new_exit.column, new_exit.row)
                    maze.exit_cell = new_exit
                    maze.warnings.append(
                        "Exit cell falls inside the 42 pattern,"
                        " it will be relocated."
                    )
                maze.grid[row][column].logo42 = True

    def _dfs_generator(self, maze: Maze) -> None:
        """Generate a perfect maze using depth-first search.

        A randomized depth-first search is used to remove walls while
        avoiding cells marked as part of the 42 pattern.
        """
        start = random.choice(
            [c for row in maze.grid for c in row if not c.logo42]
        )
        start.visited = True
        stack = [start]
        while stack:
            nbrs = [
                cell
                for cell in maze.neighbors(stack[-1])
                if cell is not None and not cell.visited and not cell.logo42
            ]
            if not nbrs:
                stack.pop()
            else:
                next = random.choice(nbrs)
                next.visited = True
                maze.remove_wall(stack[-1], next)
                stack.append(next)
        for row in maze.grid:
            for cell in row:
                cell.visited = False

    def _prim_generator(self, maze: Maze) -> None:
        """Generate a perfect maze using a randomized Prim's algorithm.

        The algorithm maintains a collection of candidate connections
        between visited and unvisited cells and randomly selects from
        those connections while avoiding the 42 pattern.
        """
        start = random.choice(
            [c for row in maze.grid for c in row if not c.logo42]
        )
        start.visited = True
        stack = [
            (cell, start)
            for cell in maze.neighbors(start)
            if cell is not None and not cell.visited and not cell.logo42
        ]
        while stack:
            next = random.choice(stack)
            next[0].visited = True
            maze.remove_wall(*next)
            stack += [
                (cell, next[0])
                for cell in maze.neighbors(next[0])
                if cell is not None
            ]
            stack = [
                tup
                for tup in stack
                if not tup[0].visited and not tup[0].logo42
            ]
        for row in maze.grid:
            for cell in row:
                cell.visited = False

    def _pacman_generator(self, maze: Maze) -> None:
        """Generate a non-perfect maze with additional open corridors.

        The maze is first generated using depth-first search. Mandatory
        corridors are then opened around the maze perimeter and center.
        Finally, selected dead ends are opened to produce a less
        constrained, non-perfect maze while preserving the 42 pattern.
        """
        self._dfs_generator(maze)
        x = maze.width // 2
        y = maze.height // 2
        mandatory_corridors: list[tuple[Cell, Cell]] = [
            (maze.grid[0][0], maze.grid[0][1]),
            (maze.grid[0][0], maze.grid[1][0]),
            (maze.grid[maze.height - 1][0], maze.grid[maze.height - 2][0]),
            (maze.grid[maze.height - 1][0], maze.grid[maze.height - 1][1]),
            (
                maze.grid[maze.height - 1][maze.width - 1],
                maze.grid[maze.height - 2][maze.width - 1],
            ),
            (
                maze.grid[maze.height - 1][maze.width - 1],
                maze.grid[maze.height - 1][maze.width - 2],
            ),
            (maze.grid[0][maze.width - 1], maze.grid[0][maze.width - 2]),
            (maze.grid[0][maze.width - 1], maze.grid[1][maze.width - 1]),
            (maze.grid[y][x], maze.grid[y + 1][x]),
            (maze.grid[y][x], maze.grid[y - 1][x]),
        ]
        for cell1, cell2 in mandatory_corridors:
            maze.remove_wall(cell1, cell2)
        dead_ends = [
            cell
            for row in maze.grid
            for cell in row
            if not cell.logo42 and cell.degree() == 1
        ]
        while dead_ends:
            dead_end = random.choice(dead_ends)
            nbrs = [
                cell
                for i, cell in enumerate(maze.neighbors(dead_end))
                if cell is not None
                and not cell.logo42
                and dead_end.get_bit() & 1 << i
            ]
            if nbrs:
                maze.remove_wall(dead_end, random.choice(nbrs))
            dead_ends.remove(dead_end)

        cells = [cell for row in maze.grid for cell in row if not cell.logo42]
        open_edges = sum(
            not cell.east
            for row in maze.grid
            for cell in row[:-1]
            if not cell.logo42 and not row[cell.column + 1].logo42
        ) + sum(
            not cell.south
            for row_index, row in enumerate(maze.grid[:-1])
            for cell in row
            if not cell.logo42
            and not maze.grid[row_index + 1][cell.column].logo42
        )
        cycle_rank = open_edges - len(cells) + 1

        if cycle_rank < 2:
            closed_passages: list[tuple[Cell, Cell]] = []

            for row in maze.grid:
                for cell in row:
                    east = maze.east_cell(cell)
                    if (
                        east is not None
                        and not cell.logo42
                        and not east.logo42
                        and cell.east
                    ):
                        closed_passages.append((cell, east))

                    south = maze.south_cell(cell)
                    if (
                        south is not None
                        and not cell.logo42
                        and not south.logo42
                        and cell.south
                    ):
                        closed_passages.append((cell, south))

            random.shuffle(closed_passages)

            for cell, neighbor in closed_passages:
                if cycle_rank >= 2:
                    break

                maze.remove_wall(cell, neighbor)
                cycle_rank += 1

        while True:
            block = self._find_open_3x3(maze)
            if block is None:
                break
            if cycle_rank <= 2:
                raise ValueError(
                    "Cannot remove a 3x3 open area while preserving "
                    "two independent routes"
                )

            block_x, block_y = block
            center = maze.grid[block_y + 1][block_x + 1]
            east = maze.grid[block_y + 1][block_x + 2]
            maze.remove_wall(center, east)
            cycle_rank -= 1

    def _find_open_3x3(self, maze: Maze) -> tuple[int, int] | None:
        """Return the top-left coordinate of a fully open 3x3 block.

        A block is fully open when none of its cells are part of the 42
        pattern and every passage between horizontally and vertically
        adjacent cells inside it is open.

        Args:
            maze: Maze to inspect.

        Returns:
            The block's top-left (x, y) coordinate, or None if no such
            block exists.
        """
        for y in range(maze.height - 2):
            for x in range(maze.width - 2):
                cells = [
                    maze.grid[row][column]
                    for row in range(y, y + 3)
                    for column in range(x, x + 3)
                ]
                if any(cell.logo42 for cell in cells):
                    continue

                horizontal_passages_open = all(
                    not maze.grid[row][column].east
                    for row in range(y, y + 3)
                    for column in range(x, x + 2)
                )
                vertical_passages_open = all(
                    not maze.grid[row][column].south
                    for row in range(y, y + 2)
                    for column in range(x, x + 3)
                )
                if horizontal_passages_open and vertical_passages_open:
                    return x, y
        return None
