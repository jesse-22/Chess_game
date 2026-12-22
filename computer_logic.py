# Computer logic for making moves in the chess game.
# Currently, the computer only makes random moves for the black pieces.

import random
from typing import Optional

from moves import ChessGame

# Chooses a random legal move for the given color. Returns None if no moves are available.
def choose_random_move(
    game: ChessGame,
    color: str,
) -> Optional[tuple[tuple[int, int], tuple[int, int]]]:
    moves = game.all_legal_moves(color)
    if not moves:
        return None
    return random.choice(moves)

# Makes the computer perform a move for the black pieces.
def make_computer_move(game: ChessGame) -> bool:
    move = choose_random_move(game, "b")
    if move is None:
        return False

    (from_row, from_col), (to_row, to_col) = move
    game.make_move(from_row, from_col, to_row, to_col)
    return True
