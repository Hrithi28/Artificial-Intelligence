# Tic-Tac-Toe AI (Minimax + Alpha-Beta Pruning)

Play Tic-Tac-Toe in the terminal against an unbeatable computer opponent. Pure Python, no dependencies.

## Representation
- **Board:** list of 9 cells (`" "`, `"X"`, `"O"`), indexed 0-8 left-to-right, top-to-bottom.
- **Legal moves:** indices of empty cells (`legal_moves`).
- **Win / draw validation:** the 8 winning lines (3 rows, 3 columns, 2 diagonals) are checked by `winning_line` / `result`. A full board with no winner is a draw.

## AI strategy: Minimax
The computer explores the full game tree, assuming both sides play optimally:
- AI win: `+10 - depth` (faster wins preferred)
- Human win: `depth - 10` (slower losses preferred)
- Draw: `0`

**Alpha-beta pruning** skips branches that cannot change the result, which cuts the first move from roughly 550,000 positions to about 34,000.

Verified by exhaustive search: the AI never loses, whether it plays first or second. Against perfect play the result is always a draw.

## Run
```bash
python tictactoe.py
```
Choose X (you move first) or O (computer moves first), then enter a cell number 1-9:
```
  1 | 2 | 3
 ---+---+---
  4 | 5 | 6
 ---+---+---
  7 | 8 | 9
```
The outcome (win / loss / draw) is announced as soon as the game ends, and a running score is kept across rounds.

## Web version
`tictactoe-demo.html` is the same algorithm in JavaScript with a clickable board, live status, winning-line highlight and scoreboard.
