"""
Maze Solver using A* Search.

Maze file / built-in format (one row per line):
    #  wall      .  open cell      S  start      G  goal

A* expands the cell with the lowest f(n) = g(n) + h(n):
    g(n) = steps taken from the start
    h(n) = heuristic estimate of the distance to the goal
With 4-directional moves of cost 1, both Manhattan and Euclidean distance never
overestimate the true cost (they are admissible), so the path found is optimal.
"""

import argparse
import heapq
import math
import random

WALL, OPEN, START, GOAL, PATH, SEEN = "#", ".", "S", "G", "*", "·"

SAMPLE_SOLVABLE = """\
S.........
.####.###.
.#....#...
.#.####.#.
.#......#.
.######.#.
........#G
"""

SAMPLE_BLOCKED = """\
S..#.....
...#.###.
...#...#.
####.#.#.
.....#..G
"""


# ------------------------------------------------------------ maze representation
def parse_maze(text):
    """Turn text into (grid, start, goal). grid is a 2D list of characters."""
    grid = [list(line) for line in text.strip("\n").splitlines() if line.strip()]
    if not grid or len({len(r) for r in grid}) != 1:
        raise ValueError("Maze must be a non-empty rectangle.")
    start = goal = None
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == START:
                start = (r, c)
            elif ch == GOAL:
                goal = (r, c)
    if start is None or goal is None:
        raise ValueError("Maze needs exactly one 'S' (start) and one 'G' (goal).")
    return grid, start, goal


def generate_maze(rows, cols, density=0.28, seed=None):
    """Random maze: each cell is a wall with probability `density`."""
    rng = random.Random(seed)
    grid = [[WALL if rng.random() < density else OPEN for _ in range(cols)] for _ in range(rows)]
    start, goal = (0, 0), (rows - 1, cols - 1)
    grid[start[0]][start[1]], grid[goal[0]][goal[1]] = START, GOAL
    return grid, start, goal


def neighbors(grid, pos):
    """Legal moves: up, down, left, right inside the grid and not into a wall."""
    r, c = pos
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != WALL:
            yield (nr, nc)


# ------------------------------------------------------------------- heuristics
def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


HEURISTICS = {"manhattan": manhattan, "euclidean": euclidean}


# ------------------------------------------------------------------------ A*
def astar(grid, start, goal, heuristic="manhattan"):
    """
    Returns (path, explored_order). path is a list of cells from start to goal,
    or None when the goal is unreachable.
    """
    h = HEURISTICS[heuristic]
    counter = 0                                   # tie-breaker so the heap never compares tuples of cells
    open_heap = [(h(start, goal), 0, counter, start)]
    g = {start: 0}
    came_from = {}
    closed = set()
    explored = []

    while open_heap:
        _, _, _, current = heapq.heappop(open_heap)
        if current in closed:
            continue                              # stale entry for an already-finalised cell
        closed.add(current)
        explored.append(current)

        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            return path[::-1], explored

        for nxt in neighbors(grid, current):
            new_g = g[current] + 1
            if nxt not in g or new_g < g[nxt]:
                g[nxt] = new_g
                came_from[nxt] = current
                counter += 1
                heapq.heappush(open_heap, (new_g + h(nxt, goal), new_g, counter, nxt))

    return None, explored                          # open set exhausted: no route exists


# ------------------------------------------------------------------ visualisation
def render(grid, path=None, explored=None):
    out = [row[:] for row in grid]
    for r, c in (explored or []):
        if out[r][c] == OPEN:
            out[r][c] = SEEN
    for r, c in (path or []):
        if out[r][c] == OPEN or out[r][c] == SEEN:
            out[r][c] = PATH
    return "\n".join(" ".join(row) for row in out)


def solve_and_show(grid, start, goal, heuristic):
    print("Maze:")
    print(render(grid))
    print(f"\nStart={start}  Goal={goal}  Heuristic={heuristic}")
    path, explored = astar(grid, start, goal, heuristic)
    if path is None:
        print(f"\nNo path: the goal is blocked / unreachable. "
              f"(Searched {len(explored)} reachable cells before giving up.)")
        print("\nExplored area:")
        print(render(grid, None, explored))
        return
    print(f"\nShortest path found: {len(path) - 1} steps | cells explored: {len(explored)}")
    print("Legend: S start, G goal, * path, · explored, # wall\n")
    print(render(grid, path, explored))


def main():
    p = argparse.ArgumentParser(description="A* maze solver")
    p.add_argument("--file", help="maze text file (# wall, . open, S start, G goal)")
    p.add_argument("--heuristic", choices=HEURISTICS, default="manhattan")
    p.add_argument("--random", metavar="ROWSxCOLS", help="generate a random maze, e.g. 12x20")
    p.add_argument("--density", type=float, default=0.28, help="wall probability for --random")
    p.add_argument("--seed", type=int, help="seed for --random")
    p.add_argument("--blocked", action="store_true", help="run the built-in unreachable demo")
    args = p.parse_args()

    if args.file:
        with open(args.file) as f:
            grid, start, goal = parse_maze(f.read())
    elif args.random:
        rows, cols = map(int, args.random.lower().split("x"))
        grid, start, goal = generate_maze(rows, cols, args.density, args.seed)
    else:
        grid, start, goal = parse_maze(SAMPLE_BLOCKED if args.blocked else SAMPLE_SOLVABLE)

    solve_and_show(grid, start, goal, args.heuristic)


if __name__ == "__main__":
    main()
