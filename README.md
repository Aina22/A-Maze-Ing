*This project has been created as part of the 42 curriculum by tsilaran, ainradan.*

---

# A-Maze-ing — *This is the way*

A Python maze generator and solver with graphical display via **MiniLibX (MLX)**. The maze is generated using a **Recursive Backtracker (DFS)**, solved via **BFS** (shortest path) and **A\*** (heuristic pathfinding), and rendered interactively with support for color themes and keyboard controls.

---

## Table of Contents

- [Description](#description)
- [Instructions](#instructions)
- [Configuration File](#configuration-file)
- [Generation Algorithm](#generation-algorithm)
- [Solving Algorithms](#solving-algorithms)
- [Visual Representation & Controls](#visual-representation--controls)
- [Reusable Module — mazegen](#reusable-module--mazegen)
- [Team & Project Management](#team--project-management)
- [Resources](#resources)

---

## Description

**A-Maze-ing** generates random mazes from a configuration file and displays them graphically or in the terminal. The program supports:

- Configurable maze size, entry/exit points, seed, and perfect/imperfect modes
- A visible **"42" pattern** embedded in the maze using fully closed cells
- BFS-based shortest path solving with optional A\* heuristic
- Interactive display: regenerate, show/hide path, cycle color themes
- A reusable `MazeGenerator` Python package exportable via pip

The output file uses a **hexadecimal wall encoding** (1 bit per cardinal direction) and includes the entry, exit, and shortest path as a sequence of directions (N, E, S, W).

---

## Instructions

### Requirements

- Python 3.10 or later
- MiniLibX (MLX) library installed on your system
- `pip`, `uv`, or `pipx` for dependency management

### Installation

```bash
make install
```

### Run

```bash
make run
# or directly:
python3 a_maze_ing.py config.txt
```

### Debug

```bash
make debug
```

### Lint

```bash
make lint
# Optional strict mode:
make lint-strict
```

### Clean

```bash
make clean
```

### Build the reusable package

```bash
# Inside a virtualenv:
python3 -m venv .venv
source .venv/bin/activate
pip install build
python3 -m build
# Produces: dist/mazegen-1.0.0-py3-none-any.whl
```

### Install the reusable package

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

---

## Configuration File

The program takes a single configuration file as argument:

```bash
python3 a_maze_ing.py config.txt
```

The file uses `KEY=VALUE` pairs, one per line. Lines starting with `#` are treated as comments and ignored.

### Mandatory keys

| Key           | Description                              | Example                  |
|---------------|------------------------------------------|--------------------------|
| `WIDTH`       | Maze width in cells                      | `WIDTH=20`               |
| `HEIGHT`      | Maze height in cells                     | `HEIGHT=15`              |
| `ENTRY`       | Entry point coordinates (x,y)            | `ENTRY=0,0`              |
| `EXIT`        | Exit point coordinates (x,y)            | `EXIT=19,14`             |
| `OUTPUT_FILE` | Path to the output file                  | `OUTPUT_FILE=maze.txt`   |
| `PERFECT`     | Generate a perfect maze (single path)    | `PERFECT=True`           |

### Optional keys

| Key         | Description                                         | Example                   |
|-------------|-----------------------------------------------------|---------------------------|
| `SEED`      | Random seed for reproducibility                     | `SEED=42`                 |
| `ALGORITHM` | Generation algorithm (`backtracker` or `dfs`)       | `ALGORITHM=backtracker`   |
| `DISPLAY`   | Display mode (`mlx` or `terminal`)                  | `DISPLAY=mlx`             |

### Example `config.txt`

```ini
# A-Maze-ing configuration file
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
ALGORITHM=backtracker
DISPLAY=mlx
```

---

## Generation Algorithm

### Recursive Backtracker (DFS)

The maze is generated using a **Recursive Backtracker**, which is a depth-first search (DFS) approach:

1. Start at a random cell and mark it as visited.
2. While there are unvisited neighbors, pick one at random, remove the wall between the current cell and the chosen neighbor, and move to it.
3. If no unvisited neighbors remain, backtrack to the previous cell.
4. Repeat until all cells have been visited.

**Why this algorithm?**

- It produces mazes with long, winding corridors and relatively few dead ends — visually interesting and genuinely challenging to solve.
- It naturally generates **perfect mazes** (exactly one path between any two cells) when run without the imperfection parameter.
- It is simple to implement, efficient (O(n) time and space), and easy to control with a seed for full reproducibility.
- Imperfection is introduced by randomly removing a small percentage of additional walls after generation, creating loops and alternative paths.

---

## Solving Algorithms

### BFS — Breadth-First Search

Used to find the **shortest path** from the entry to the exit. BFS explores the maze level by level and is guaranteed to find the optimal (fewest steps) solution. The result is written to the output file as a sequence of directions (N, E, S, W).

### A\* — A-Star

Used as an alternative solver with a **Manhattan distance heuristic** to guide the search more efficiently toward the exit. A\* is particularly useful on large mazes where BFS may explore many unnecessary cells, offering the same optimal result with fewer explored nodes.

Both solvers produce valid paths. BFS is used for the output file; A\* is available for display and comparison purposes.

---

## Visual Representation & Controls

The program supports one display modes:

- **MLX (MiniLibX):** Graphical window with pixel rendering.

The visual clearly shows walls, entry (green), exit (red), and the solution path.

### Keyboard Controls (MLX mode)

| Key          | Action                          |
|--------------|---------------------------------|
| `1`          | Re-generate a new maze          |
| `2`          | Show / Hide the solution path   |
| `3`          | Cycle through wall color themes |
| `4` / `ESC`  | Quit                            |

### Color Themes

Three built-in themes are available (cycled with key `3`):

| Theme  | Wall color   | Background  |
|--------|--------------|-------------|
| `neon` | Green neon   | Black       |
| `fire` | Orange-red   | Dark brown  |
| `ice`  | Turquoise    | Night blue  |

---

### Custom parameters

```python
# Large perfect maze with fixed seed
maze = MazeGenerator(rows=40, cols=40, imperfection=0.0)
maze.generate(seed=1337)

# Imperfect maze (loops and multiple paths)
maze = MazeGenerator(rows=20, cols=20, imperfection=0.2)
maze.generate()
```

### Accessing the structure

```python
maze.grid        # list[list[int]] — bitmask per cell
maze.row         # Number of rows
maze.col         # Number of columns
maze.N           # North bitmask constant (1)
maze.E           # East  bitmask constant (2)
maze.S           # South bitmask constant (4)
maze.W           # West  bitmask constant (8)
```

---

## Team & Project Management

### Team members

| Login      | Role                                                                                    |
|------------|-----------------------------------------------------------------------------------------|
| `tsilaran` | Maze generation with DFS, BFS solvers, base the code, manage config.txt, creat README.md, manage flake8 and mypy |
| `ainradan` | Maze generation with Backtranking, A\* solvers, config file parsing, output file format, creat Makefile, reusable package, creat animation |
| `both`     | MLX display |

### Planning

**Anticipated planning:**

1. Week 1 — Study the subject, set up project structure, Makefile, Implement `MazeGenerator` with DFS/backtracker and hex output file, Implement BFS and A\*, 
2. Week 2 — MLX graphical display, keyboard controls, color themes, solvers, write path to output file.
3. Week 3 — "42" pattern embedding, imperfection, edge case handling, README, and packaging.

**How it evolved:**

The DFS generator was implemented early and served as the primary display.
A\* was added as an enhancement once DFS was stable. The "42" pattern embedding required more planning than anticipated to integrate cleanly with the DFS generation without breaking maze validity constraints. 

### What worked well

- DFS/Recursive Backtracker is straightforward and produces high-quality, visually appealing mazes.
- BFS guarantees optimal paths and was simple to validate against known grids.
- Separating the generator into a standalone module made unit testing much cleaner and the code easier to maintain.
- Using a seed from the start made debugging and reproducing bugs effortless.

### What could be improved

- Adding more generation algorithms (Prim's, Kruskal's) for maze variety.
- Animating the generation step-by-step in the MLX window would be more visually engaging.
- More granular configuration validation with clearer error messages for invalid inputs.

### Tools used

- **Python 3.11**, **flake8**, **mypy** for code quality and type checking.
- **MiniLibX** for graphical rendering.
- **pytest** for unit testing the generator and solvers.
- **Claude (Anthropic)** — see AI usage in Resources section below.

---

## Resources

### Maze generation
- [Maze generation algorithms — Wikipedia](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Jamis Buck — Recursive Backtracker](https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracker)
- [Maze generation with DFS — Buckblog](https://weblog.jamisbuck.org/2011/1/17/maze-generation-aldous-broder-algorithm)

### Pathfinding
- [Breadth-First Search — Wikipedia](https://en.wikipedia.org/wiki/Breadth-first_search)
- [A\* search algorithm — Wikipedia](https://en.wikipedia.org/wiki/A*_search_algorithm)
- [Red Blob Games — A\* introduction (highly recommended)](https://www.redblobgames.com/pathfinding/a-star/introduction.html)

### Python tooling & packaging
- [flake8 documentation](https://flake8.pycqa.org/)
- [mypy documentation](https://mypy.readthedocs.io/)
- [Python packaging user guide](https://packaging.python.org/en/latest/)
- [PEP 257 — Docstring conventions](https://peps.python.org/pep-0257/)

### AI usage

**Claude (Anthropic)** was used in this project for the following tasks:

- Structuring and drafting this `README.md` file according to the subject's requirements.
- Reviewing docstring style for PEP 257 compliance.
- Suggesting test cases and edge cases for the maze validator.
- Explaining tradeoffs between BFS and A\* in the context of maze solving.

All AI-generated content was carefully reviewed, tested, and adapted before being included in the project. No code was blindly copy-pasted without full understanding and validation.
