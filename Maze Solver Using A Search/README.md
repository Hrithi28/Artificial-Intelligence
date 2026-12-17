# Maze Solver Using A* Search

Finds and visualizes the shortest path through a maze using the A* algorithm. Pure Python, no dependencies.

## Maze representation
A maze is a 2D grid (list of lists of characters):

| Symbol | Meaning |
|--------|---------|
| `#` | wall (obstacle) |
| `.` | open cell |
| `S` | start |
| `G` | goal |

Moves are 4-directional (up, down, left, right), each costing 1.

## Algorithm
A* always expands the open cell with the lowest `f(n) = g(n) + h(n)`:
- `g(n)`: steps taken from the start
- `h(n)`: heuristic estimate to the goal, **Manhattan** (`|dr| + |dc|`) or **Euclidean** (`sqrt(dr² + dc²)`)

A priority queue (`heapq`) holds the open set, a `g` dictionary stores the best known cost per cell, and `came_from` is used to rebuild the path. Both heuristics are admissible on a 4-direction grid (they never overestimate), so the returned path is optimal.

## Unreachable goals
If the open set empties before the goal is reached, the solver returns `None` and the program reports that the goal is blocked, along with the reachable area it explored, instead of crashing or looping.

## Run
```bash
python maze_solver.py                         # built-in solvable maze
python maze_solver.py --blocked               # built-in unreachable maze
python maze_solver.py --heuristic euclidean
python maze_solver.py --random 12x24 --seed 7 # random maze
python maze_solver.py --file my_maze.txt      # your own maze file
```

## Sample output
```
Shortest path found: 15 steps | cells explored: 31
Legend: S start, G goal, * path, · explored, # wall

S * * * * * * * * *
· # # # # · # # # *
· # . . . · # . . *
· # . # # # # . # *
· # . . . . . . # *
· # # # # # # . # *
· · · · · · · · # G
```

## Testing
A* was compared against breadth-first search on 500 random mazes with both heuristics. Path lengths matched BFS in every solvable case (222 checks), and A* correctly reported "no path" whenever BFS found none. Paths were also checked to start at S, end at G, avoid walls and move one cell at a time.

## Web version
`astar-demo.html` is an interactive visualizer: draw walls, drag the start and goal markers, pick a heuristic and watch the search expand.
