"""
Tic-Tac-Toe AI - play against an unbeatable computer (Minimax + alpha-beta pruning).

Board  : list of 9 cells, index 0-8, each " ", "X" or "O"
         0 | 1 | 2
         3 | 4 | 5
         6 | 7 | 8
Moves  : indices of empty cells
Result : "X" or "O" (winner), "draw", or None (game still running)
"""

import math

WIN_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),      # rows
             (0, 3, 6), (1, 4, 7), (2, 5, 8),      # columns
             (0, 4, 8), (2, 4, 6)]                 # diagonals


# ----------------------------------------------------------------- game logic
def new_board():
    return [" "] * 9


def legal_moves(board):
    return [i for i, c in enumerate(board) if c == " "]


def winning_line(board):
    """Return the winning triple of indices, or None."""
    for a, b, c in WIN_LINES:
        if board[a] != " " and board[a] == board[b] == board[c]:
            return (a, b, c)
    return None


def result(board):
    """'X' / 'O' if someone has won, 'draw' if the board is full, else None."""
    line = winning_line(board)
    if line:
        return board[line[0]]
    return "draw" if " " not in board else None


# ------------------------------------------------------------------------ AI
class Stats:
    nodes = 0


def minimax(board, player, ai, human, alpha, beta, depth):
    """
    Score the position from the AI's point of view.
      +10 - depth : AI wins (faster wins score higher)
      depth - 10  : human wins (slower losses score higher)
       0          : draw
    `player` is whoever moves now. Alpha-beta pruning skips branches that
    cannot change the final decision.
    """
    Stats.nodes += 1
    res = result(board)
    if res == ai:
        return 10 - depth
    if res == human:
        return depth - 10
    if res == "draw":
        return 0

    if player == ai:                       # maximising
        best = -math.inf
        for m in legal_moves(board):
            board[m] = ai
            best = max(best, minimax(board, human, ai, human, alpha, beta, depth + 1))
            board[m] = " "
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    else:                                  # minimising
        best = math.inf
        for m in legal_moves(board):
            board[m] = human
            best = min(best, minimax(board, ai, ai, human, alpha, beta, depth + 1))
            board[m] = " "
            beta = min(beta, best)
            if beta <= alpha:
                break
        return best


def best_move(board, ai, human):
    """Pick the legal move with the highest minimax score."""
    Stats.nodes = 0
    best_score, move = -math.inf, None
    for m in legal_moves(board):
        board[m] = ai
        score = minimax(board, human, ai, human, -math.inf, math.inf, 1)
        board[m] = " "
        if score > best_score:
            best_score, move = score, m
    return move


# ------------------------------------------------------------------ terminal UI
def show(board):
    print()
    for r in range(3):
        row = [board[r * 3 + c] if board[r * 3 + c] != " " else str(r * 3 + c + 1) for c in range(3)]
        print("  " + " | ".join(row))
        if r < 2:
            print(" ---+---+---")
    print()


def ask_move(board):
    while True:
        raw = input("Your move (1-9): ").strip()
        if not raw.isdigit() or not 1 <= int(raw) <= 9:
            print("Enter a number from 1 to 9.")
        elif board[int(raw) - 1] != " ":
            print("That cell is taken. Pick an empty one.")
        else:
            return int(raw) - 1


def announce(res, human):
    if res == "draw":
        print("It's a DRAW!")
    elif res == human:
        print("You WIN!")
    else:
        print("Computer WINS. You LOSE!")


def play_round(score):
    human = ""
    while human not in ("X", "O"):
        human = input("Choose your symbol (X goes first) [X/O]: ").strip().upper()
    ai = "O" if human == "X" else "X"
    board, turn = new_board(), "X"
    show(board)

    while result(board) is None:
        if turn == human:
            board[ask_move(board)] = human
        else:
            m = best_move(board, ai, human)
            board[m] = ai
            print(f"Computer plays {m + 1} (evaluated {Stats.nodes} positions)")
        show(board)
        turn = "O" if turn == "X" else "X"

    res = result(board)
    announce(res, human)
    score["draw" if res == "draw" else ("you" if res == human else "computer")] += 1


def main():
    print("=== TIC-TAC-TOE vs MINIMAX AI ===")
    score = {"you": 0, "computer": 0, "draw": 0}
    while True:
        play_round(score)
        print(f"Score -> You: {score['you']} | Computer: {score['computer']} | Draws: {score['draw']}")
        if input("Play again? [y/n]: ").strip().lower() != "y":
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
