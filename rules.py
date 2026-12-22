# Provides functions to determine legal moves, check, checkmate, and game results in chess.
# These functions are used to enforce the rules of chess and validate moves.
# They are essential for implementing the core game logic and ensuring fair play.

from __future__ import annotations

import copy
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from moves import ChessGame

# Finds the position of the king of the given color on the board.
def find_king(game: ChessGame, color: str) -> tuple[int, int]:
    for row in range(8):
        for col in range(8):
            piece = game.board[row][col]
            if piece and piece.color == color and piece.kind == "k":
                return row, col
    raise ValueError(f"No {color} king on the board")

# Determines if a given square is attacked by any piece of the specified color.
def is_square_attacked(game: ChessGame, row: int, col: int, by_color: str) -> bool:
    pawn_row_delta = -1 if by_color == "w" else 1
    for dc in (-1, 1):
        source_row = row - pawn_row_delta
        source_col = col - dc
        if game.in_bounds(source_row, source_col):
            piece = game.board[source_row][source_col]
            if piece and piece.color == by_color and piece.kind == "p":
                return True

    for dr, dc in ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
                   (1, -2), (1, 2), (2, -1), (2, 1)):
        r, c = row + dr, col + dc
        if game.in_bounds(r, c):
            piece = game.board[r][c]
            if piece and piece.color == by_color and piece.kind == "n":
                return True

    for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        r, c = row + dr, col + dc
        while game.in_bounds(r, c):
            piece = game.board[r][c]
            if piece:
                if piece.color == by_color and piece.kind in ("b", "q"):
                    return True
                break
            r += dr
            c += dc

    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        r, c = row + dr, col + dc
        while game.in_bounds(r, c):
            piece = game.board[r][c]
            if piece:
                if piece.color == by_color and piece.kind in ("r", "q"):
                    return True
                break
            r += dr
            c += dc

    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            r, c = row + dr, col + dc
            if game.in_bounds(r, c):
                piece = game.board[r][c]
                if piece and piece.color == by_color and piece.kind == "k":
                    return True
    return False


# Determines if the king of the given color is in check.
def is_in_check(game: ChessGame, color: str) -> bool:
    row, col = find_king(game, color)
    enemy = "b" if color == "w" else "w"
    return is_square_attacked(game, row, col, enemy)


def legal_moves(game: ChessGame, row: int, col: int) -> list[tuple[int, int]]:
    piece = game.board[row][col]
    if not piece or piece.color != game.turn:
        return []

    legal = []
    for dest_row, dest_col in game.pseudo_legal_moves(row, col):
        if piece.kind == "k" and abs(dest_col - col) == 2:
            enemy = "b" if piece.color == "w" else "w"
            if is_square_attacked(game, row, col, enemy):
                continue

            transit = copy.deepcopy(game)
            transit.make_move(row, col, row, col + (1 if dest_col > col else -1))
            if is_in_check(transit, piece.color):
                continue

        candidate = copy.deepcopy(game)
        candidate.make_move(row, col, dest_row, dest_col, "q")
        if not is_in_check(candidate, piece.color):
            legal.append((dest_row, dest_col))
    return legal

# Returns all legal moves for the given color, considering check and special moves like castling.
def all_legal_moves(
    game: ChessGame,
    color: str,
) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    moves = []
    for row in range(8):
        for col in range(8):
            piece = game.board[row][col]
            if piece and piece.color == color:
                candidate = copy.deepcopy(game)
                candidate.turn = color
                for dest_row, dest_col in legal_moves(candidate, row, col):
                    moves.append(((row, col), (dest_row, dest_col)))
    return moves

# Determines the result of the game, such as checkmate, stalemate, or check, for the current player.
def game_result(game: ChessGame) -> Optional[str]:
    if not all_legal_moves(game, game.turn):
        if is_in_check(game, game.turn):
            winner = "White" if game.turn == "b" else "Black"
            return f"Checkmate - {winner} wins"
        return "Stalemate"
    if is_in_check(game, game.turn):
        return "Check"
    return None
