*This project has been created as part of the 42 curriculum by ugutierr, iualkhim.*

# A-Maze-ing

## Description

A-Maze-ing generates a maze from a configuration file, saves its hexadecimal wall map and shortest route, and displays it as a color terminal animation. While the program is running, you can generate another maze, show or hide the shortest path, change the color theme, or quit.

The project is written in Python. Configuration parsing and maze generation were developed by **ugutierr**; terminal maze rendering was developed by **iualkhim**.

## Instructions

### Requirements

- Python 3.13 or later
- [uv](https://docs.astral.sh/uv/) for installing the project dependencies

### Install and run

From the repository root:

```sh
make install
make run
```

`make run` uses `config.example.txt` by default. To use another configuration file:

```sh
make run CONFIG=path/to/config.txt
```

The application writes the maze to the configured output file before opening the interactive display. Choosing **Re-generate** updates that file with the newly generated maze. The interface accepts `1` to regenerate, `2` to show or hide the shortest route, `3` to change the theme, and `4` to quit. Use `Ctrl+C` or `Ctrl+D` to exit as well.

To run the entry point directly after installing dependencies:

```sh
uv run python3 a_maze_ing.py config.example.txt
```

### Make targets

- `make install` installs the project dependencies with `uv sync`.
- `make run CONFIG=...` runs the application.
- `make debug CONFIG=...` starts the application under Python's debugger.
- `make build` builds the reusable `mazegen` wheel at the repository root.
- `make clean` removes Python caches and the default `maze.txt` output.
- `make lint` runs flake8 and mypy.
- `make lint-strict` runs flake8 and strict mypy.

### Configuration file

The configuration is a plain text file with one `KEY=VALUE` pair per line. Blank lines and lines beginning with `#` are ignored. Keys are case-insensitive; algorithm and theme values are also case-insensitive. The required keys are `WIDTH`, `HEIGHT`, `ENTRY`, `EXIT`, and `OUTPUT_FILE`.

| Key | Required | Meaning and accepted values |
| --- | --- | --- |
| `WIDTH` | Yes | Maze width in cells; integer from 5 through 47. |
| `HEIGHT` | Yes | Maze height in cells; integer from 5 through 100. |
| `ENTRY` | Yes | Entry cell as `x,y`, with zero-based coordinates inside the maze. |
| `EXIT` | Yes | Exit cell as `x,y`, inside the maze and different from `ENTRY`. |
| `OUTPUT_FILE` | Yes | Non-empty path for the generated maze file. Its parent directory must exist. |
| `PERFECT` | No | `true` or `false`; an empty value defaults to false. |
| `SEED` | No | Any string used as the random seed; empty means no fixed seed. |
| `ALGORITHM` | No | `DFS`, `PRIM`, or `PACMAN`. Defaults to `DFS` for a perfect maze and `PACMAN` otherwise. `DFS` and `PRIM` require `PERFECT=true`; `PACMAN` requires `PERFECT=false`. |
| `THEME` | No | `DEFAULT`, `DRACULA`, `NORD`, `GRUVBOX`, `SOLARIZED`, or `MONOKAI`; empty selects `DEFAULT`. |

Example (also available as `config.example.txt`):

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=false
SEED=
ALGORITHM=PACMAN
THEME=DEFAULT
```

The 42 pattern is placed when the dimensions allow it. If an endpoint overlaps a logo cell, generation relocates that endpoint and displays a warning. A too-small maze omits the logo and displays a warning.

## Maze generation

The reusable `mazegen` package provides a `Maze` structure and `MazeGenerator` class with three algorithms:

- **DFS**: randomized depth-first search (recursive backtracking), producing a perfect maze over the walkable cells.
- **PRIM**: randomized Prim-style frontier growth, also producing a perfect maze over the walkable cells.
- **PACMAN**: starts with DFS, opens required corner and center passages, reduces dead ends, and ensures at least two independent cycles.

A perfect maze has a unique route between any two connected walkable cells. The 42 logo cells are intentionally excluded from traversal. PACMAN mode is designed as a connected, looped board with few dead ends, suitable for a Pac-Man-like layout.

DFS was selected as the default for perfect mazes because its backtracking process is straightforward and produces winding corridors. PACMAN is the default for non-perfect mazes because it adds routes to the DFS layout. Prim is included as an alternative generation method.

## Output file format

The configured output file contains:

1. One hexadecimal digit per cell, one row per line.
2. A blank line.
3. The entry coordinates (`x,y`).
4. The exit coordinates (`x,y`).
5. The shortest route as a string of `N`, `E`, `S`, and `W` moves.

Each cell's four least significant bits record closed walls: bit 0 is North, bit 1 East, bit 2 South, and bit 3 West. A set bit means the wall is closed; a clear bit means the passage is open. Neighboring cells encode their shared wall consistently.

## Reusable generator

The generator source is in `packages/mazegen`. Its wheel is distributed at the repository root and can be rebuilt with `make build`. To install the built wheel by hand:

```sh
python3 -m pip install mazegen-0.1.0-py3-none-any.whl
```

Basic use:

```python
from mazegen import AlgorithmType, Maze, MazeGenerator, ThemeType

maze = Maze(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    theme=ThemeType.DEFAULT,
    output_file="maze.txt",
)
generator = MazeGenerator(
    seed="example-seed",
    perfect=True,
    algorithm=AlgorithmType.DFS,
)
generator.generate(maze)

print(maze.get_bitmap())
print(maze.shortest_path())
```

Set `seed=None` for a non-reproducible random seed. Read the resulting structure through `maze.grid` and its `Cell` objects; `maze.get_bitmap()` provides the hexadecimal representation and `maze.shortest_path()` returns the shortest route. Generation parameters are defined by the `Maze` and `MazeGenerator` constructors in `packages/mazegen/src/mazegen`.

The reusable package is released under the MIT License; see [LICENSE.md](LICENSE.md).

## Resources

- [Python documentation: `random`](https://docs.python.org/3/library/random.html) — pseudorandom numbers and seed-based reproducibility.
- [Jamis Buck: Maze Generation: Recursive Backtracking](https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking) — depth-first maze generation.
- [Jamis Buck: Maze Generation: Prim's Algorithm](https://weblog.jamisbuck.org/2011/1/10/maze-generation-prim-s-algorithm) — randomized Prim maze generation.
- [Pydantic documentation](https://docs.pydantic.dev/) — configuration model validation.
- [uv documentation](https://docs.astral.sh/uv/) — dependency and project management.

AI tools were used to assist with code review, identify possible edge cases, and prepare project documentation. Generated suggestions were reviewed against the implementation and project subject.

## Team and project management

### Roles

- **ugutierr** — configuration parsing and maze generation.
- **iualkhim** — terminal maze rendering.

### Planning and evolution

The work was developed iteratively: configuration and generation were implemented first, then terminal rendering and interactive controls were added. Later changes addressed issues found during review, including regeneration output, endpoint handling around the logo, and ensuring PACMAN mode has multiple independent routes.

### What worked well and what could improve

Separating maze generation from rendering made the generator reusable and allowed each part to be developed independently. Iterative review helped expose edge cases in maze dimensions, endpoint placement, and loop generation. The project would benefit from a broader automated test suite that checks maze validity, output format, and generation properties across many seeds and dimensions.

### Tools

The project uses Python, uv, Pydantic, Git, flake8, mypy, and pytest. The terminal renderer uses ANSI escape sequences for color and screen control.

## Additional features

- DFS, Prim, and PACMAN generation modes.
- Six terminal color themes.
- Animated maze construction.
- Interactive regeneration and shortest-path display.
- Seeded generation for repeatable mazes.
