# This module contains the movement logic for each type of chess piece.
# Each function in this module calculates the possible moves 
# For a specific type of chess piece.

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from moves import ChessGame


def pawn_moves(game: ChessGame, row: int, col: int) -> list[tuple[int, int]]:
    piece = game.board[row][col]
    if piece is None:
        return []

    moves: list[tuple[int, int]] = []
    direction = -1 if piece.color == "w" else 1
    start_row = 6 if piece.color == "w" else 1
    next_row = row + direction

    if game.in_bounds(next_row, col) and game.board[next_row][col] is None:
        moves.append((next_row, col))
        next_two = row + 2 * direction
        if (row == start_row
                and game.in_bounds(next_two, col)
                and game.board[next_two][col] is None):
            moves.append((next_two, col))

    for dc in (-1, 1):
        r, c = row + direction, col + dc
        if not game.in_bounds(r, c):
            continue
        target = game.board[r][c]
        if target and target.color != piece.color:
            moves.append((r, c))
        elif (r, c) == game.en_passant:
            moves.append((r, c))
    return moves


def knight_moves(game: ChessGame, row: int, col: int) -> list[tuple[int, int]]:
    piece = game.board[row][col]
    if piece is None:
        return []

    moves: list[tuple[int, int]] = []
    offsets = (
        (-2, -1), (-2, 1), (-1, -2), (-1, 2),
        (1, -2), (1, 2), (2, -1), (2, 1),
    )
    for dr, dc in offsets:
        r, c = row + dr, col + dc
        if not game.in_bounds(r, c):
            continue
        target = game.board[r][c]
        if target is None or target.color != piece.color:
            moves.append((r, c))
    return moves


def bishop_moves(game: ChessGame, row: int, col: int) -> list[tuple[int, int]]:
    return sliding_moves(
        game,
        row,
        col,
        ((-1, -1), (-1, 1), (1, -1), (1, 1)),
    )


def rook_moves(game: ChessGame, row: int, col: int) -> list[tuple[int, int]]:
    return sliding_moves(
        game,
        row,
        col,
        ((-1, 0), (1, 0), (0, -1), (0, 1)),
    )


def queen_moves(game: ChessGame, row: int, col: int) -> list[tuple[int, int]]:
    return sliding_moves(
        game,
        row,
        col,
        (
            (-1, -1), (-1, 1), (1, -1), (1, 1),
            (-1, 0), (1, 0), (0, -1), (0, 1),
        ),
    )


def sliding_moves(
    game: ChessGame,
    row: int,
    col: int,
    directions: tuple[tuple[int, int], ...],
) -> list[tuple[int, int]]:
    piece = game.board[row][col]
    if piece is None:
        return []

    moves: list[tuple[int, int]] = []
    for dr, dc in directions:
        r, c = row + dr, col + dc
        while game.in_bounds(r, c):
            target = game.board[r][c]
            if target is None:
                moves.append((r, c))
            else:
                if target.color != piece.color:
                    moves.append((r, c))
                break
            r += dr
            c += dc
    return moves


def king_moves(game: ChessGame, row: int, col: int) -> list[tuple[int, int]]:
    piece = game.board[row][col]
    if piece is None:
        return []

    moves: list[tuple[int, int]] = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            r, c = row + dr, col + dc
            if not game.in_bounds(r, c):
                continue
            target = game.board[r][c]
            if target is None or target.color != piece.color:
                moves.append((r, c))

    home_row = 7 if piece.color == "w" else 0
    if row == home_row and col == 4:
        rights = game.castling_rights[piece.color]
        king_rook = game.board[home_row][7]
        if (rights["K"] and king_rook and king_rook.kind == "r"
                and king_rook.color == piece.color
                and game.board[home_row][5] is None
                and game.board[home_row][6] is None):
            moves.append((home_row, 6))

        queen_rook = game.board[home_row][0]
        if (rights["Q"] and queen_rook and queen_rook.kind == "r"
                and queen_rook.color == piece.color
                and game.board[home_row][1] is None
                and game.board[home_row][2] is None
                and game.board[home_row][3] is None):
            moves.append((home_row, 2))
    return moves
