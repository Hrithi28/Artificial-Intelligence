"""
Water Jug Problem - State Space Search (BFS / DFS)

State  : (a, b) -> litres currently in jug A and jug B
Goal   : either jug (or, with --total, both jugs combined) holds `target` litres
Actions: fill A, fill B, empty A, empty B, pour A->B, pour B->A
"""

import argparse
from collections import deque
from math import gcd


def successors(state, cap_a, cap_b):
    """Yield (action_description, next_state) for every legal move."""
    a, b = state

    yield f"Fill Jug A ({cap_a}L)", (cap_a, b)
    yield f"Fill Jug B ({cap_b}L)", (a, cap_b)
    yield "Empty Jug A", (0, b)
    yield "Empty Jug B", (a, 0)

    pour = min(a, cap_b - b)
    yield "Pour Jug A -> Jug B", (a - pour, b + pour)

    pour = min(b, cap_a - a)
    yield "Pour Jug B -> Jug A", (a + pour, b - pour)


def is_goal(state, target, total_mode=False):
    a, b = state
    if total_mode:
        return a + b == target
    return a == target or b == target


def is_solvable(cap_a, cap_b, target, total_mode=False):
    """Classic number-theory check: target must be a multiple of gcd(a, b)
    and must fit in the jugs."""
    limit = cap_a + cap_b if total_mode else max(cap_a, cap_b)
    return target <= limit and target % gcd(cap_a, cap_b) == 0


def reconstruct(parent, goal_state):
    """Walk parent pointers back to the start and return [(action, state), ...]."""
    path = []
    node = goal_state
    while parent[node] is not None:
        prev, action = parent[node]
        path.append((action, node))
        node = prev
    path.reverse()
    return path


def bfs(cap_a, cap_b, target, total_mode=False):
    """Breadth-first search: guarantees the minimum number of steps."""
    start = (0, 0)
    parent = {start: None}
    queue = deque([start])
    explored = 0

    while queue:
        state = queue.popleft()
        explored += 1
        if is_goal(state, target, total_mode):
            return start, reconstruct(parent, state), explored
        for action, nxt in successors(state, cap_a, cap_b):
            if nxt not in parent:
                parent[nxt] = (state, action)
                queue.append(nxt)
    return start, None, explored


def dfs(cap_a, cap_b, target, total_mode=False):
    """Depth-first search: finds *a* solution, usually not the shortest."""
    start = (0, 0)
    parent = {start: None}
    stack = [start]
    explored = 0

    while stack:
        state = stack.pop()
        explored += 1
        if is_goal(state, target, total_mode):
            return start, reconstruct(parent, state), explored
        # reversed() so moves are tried in the same order as BFS lists them
        for action, nxt in reversed(list(successors(state, cap_a, cap_b))):
            if nxt not in parent:
                parent[nxt] = (state, action)
                stack.append(nxt)
    return start, None, explored


def display(start, path, explored, method, cap_a, cap_b, target):
    print(f"\n=== {method} | Jug A = {cap_a}L, Jug B = {cap_b}L, Target = {target}L ===")
    if path is None:
        print("No solution exists.")
        return
    print(f"Solved in {len(path)} step(s); states explored: {explored}\n")
    print(f"{'Step':<5}{'Action':<24}{'State (A, B)'}")
    print("-" * 46)
    print(f"{0:<5}{'Start':<24}{start}")
    for i, (action, state) in enumerate(path, 1):
        print(f"{i:<5}{action:<24}{state}")


def main():
    p = argparse.ArgumentParser(description="Water Jug Problem solver (BFS/DFS)")
    p.add_argument("--a", type=int, help="capacity of jug A")
    p.add_argument("--b", type=int, help="capacity of jug B")
    p.add_argument("--target", type=int, help="target quantity in litres")
    p.add_argument("--method", choices=["bfs", "dfs", "both"], default="both")
    p.add_argument("--total", action="store_true",
                   help="goal is target across both jugs combined (default: one jug)")
    args = p.parse_args()

    cap_a = args.a if args.a is not None else int(input("Capacity of Jug A: "))
    cap_b = args.b if args.b is not None else int(input("Capacity of Jug B: "))
    target = args.target if args.target is not None else int(input("Target quantity: "))

    if min(cap_a, cap_b) <= 0 or target < 0:
        raise SystemExit("Capacities must be positive and target non-negative.")

    if not is_solvable(cap_a, cap_b, target, args.total):
        print(f"\nImpossible: {target}L cannot be measured with {cap_a}L and {cap_b}L jugs "
              f"(needs target <= capacity and a multiple of gcd = {gcd(cap_a, cap_b)}).")
        return

    if args.method in ("bfs", "both"):
        display(*bfs(cap_a, cap_b, target, args.total), "BFS (shortest path)", cap_a, cap_b, target)
    if args.method in ("dfs", "both"):
        display(*dfs(cap_a, cap_b, target, args.total), "DFS (any path)", cap_a, cap_b, target)


if __name__ == "__main__":
    main()
