# Water Jug Problem – State Space Search

Solves the classic water jug puzzle using **Breadth-First Search (BFS)** and **Depth-First Search (DFS)**, and prints the exact sequence of state transitions that reaches the target.

## State representation
A state is a tuple `(a, b)`: litres currently in Jug A and Jug B. The start state is `(0, 0)`.

## Operations (transitions)
1. Fill Jug A
2. Fill Jug B
3. Empty Jug A
4. Empty Jug B
5. Pour A → B (until A is empty or B is full)
6. Pour B → A (until B is empty or A is full)

## Goal
Either jug contains the target quantity (use `--total` to require the target across both jugs combined).

## Run
Requires Python 3.8+, no external libraries.

```bash
python water_jug.py --a 4 --b 3 --target 2
python water_jug.py --a 5 --b 3 --target 4 --method bfs
python water_jug.py            # interactive prompts
```

Options: `--method bfs|dfs|both` (default `both`), `--total`.

## Sample output
```
=== BFS (shortest path) | Jug A = 4L, Jug B = 3L, Target = 2L ===
Solved in 4 step(s); states explored: 10

Step Action                  State (A, B)
0    Start                   (0, 0)
1    Fill Jug B (3L)         (0, 3)
2    Pour Jug B -> Jug A     (3, 0)
3    Fill Jug B (3L)         (3, 3)
4    Pour Jug B -> Jug A     (4, 2)
```

## Design notes
- A `parent` dictionary doubles as the visited set and lets the path be rebuilt from the goal back to the start.
- BFS guarantees the minimum number of steps; DFS finds a valid but often longer solution.
- Solvability is pre-checked: the target must be ≤ the larger jug (or sum with `--total`) and divisible by `gcd(a, b)`. Otherwise the program reports "Impossible" instead of searching.
- The state space is at most `(a+1)(b+1)` states, so both searches are O(a·b).
