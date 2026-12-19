# This module contains the chess data structures and piece movement logic.


from dataclasses import dataclass
from typing import Optional

from pieces import (
    bishop_moves,
    king_moves,
    knight_moves,
    pawn_moves,
    queen_moves,
    rook_moves,
)


FILES = "abcdefgh"
PROMOTION_PIECES = ("q", "r", "b", "n")


@dataclass
class Piece:
    color: str
    kind: str
    has_moved: bool = False


class ChessGame:
    def __init__(self) -> None:
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.turn = "w"
        self.castling_rights = {
            "w": {"K": True, "Q": True},
            "b": {"K": True, "Q": True},
        }
        self.en_passant: Optional[tuple[int, int]] = None
        self.move_history: list[str] = []
        self.reset()

    def reset(self) -> None:
        self.board = [[None for _ in range(8)] for _ in range(8)]
        back_rank = ("r", "n", "b", "q", "k", "b", "n", "r")
        for col, kind in enumerate(back_rank):
            self.board[0][col] = Piece("b", kind)
            self.board[1][col] = Piece("b", "p")
            self.board[6][col] = Piece("w", "p")
            self.board[7][col] = Piece("w", kind)
        self.turn = "w"
        self.castling_rights = {
            "w": {"K": True, "Q": True},
            "b": {"K": True, "Q": True},
        }
        self.en_passant = None
        self.move_history = []

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < 8 and 0 <= col < 8

    def square_name(self, row: int, col: int) -> str:
        return f"{FILES[col]}{8 - row}"

    def find_king(self, color: str) -> tuple[int, int]:
        from rules import find_king
        return find_king(self, color)

    def is_square_attacked(self, row: int, col: int, by_color: str) -> bool:
        from rules import is_square_attacked
        return is_square_attacked(self, row, col, by_color)

    def is_in_check(self, color: str) -> bool:
        from rules import is_in_check
        return is_in_check(self, color)

    def pseudo_legal_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        piece = self.board[row][col]
        if not piece:
            return []

        if piece.kind == "p":
            return pawn_moves(self, row, col)
        if piece.kind == "n":
            return knight_moves(self, row, col)
        if piece.kind == "b":
            return bishop_moves(self, row, col)
        if piece.kind == "r":
            return rook_moves(self, row, col)
        if piece.kind == "q":
            return queen_moves(self, row, col)
        if piece.kind == "k":
            return king_moves(self, row, col)
        return []

    def pawn_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return pawn_moves(self, row, col)

    def knight_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return knight_moves(self, row, col)

    def bishop_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return bishop_moves(self, row, col)

    def rook_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return rook_moves(self, row, col)

    def queen_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return queen_moves(self, row, col)

    def king_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return king_moves(self, row, col)

    def legal_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        from rules import legal_moves
        return legal_moves(self, row, col)

    def all_legal_moves(self, color: str) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        from rules import all_legal_moves
        return all_legal_moves(self, color)

    def make_move(self, from_row: int, from_col: int, to_row: int, to_col: int,
                  promotion: str = "q") -> str:
        piece = self.board[from_row][from_col]
        if not piece:
            raise ValueError("No piece at the starting square")

        captured = self.board[to_row][to_col]
        move_name = f"{self.square_name(from_row, from_col)}"
        move_name += f"{'x' if captured or (piece.kind == 'p' and to_col != from_col and captured is None) else '-'}"
        move_name += self.square_name(to_row, to_col)

        if piece.kind == "p" and to_col != from_col and captured is None:
            captured = self.board[from_row][to_col]
            self.board[from_row][to_col] = None

        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = None

        if piece.kind == "k" and abs(to_col - from_col) == 2:
            if to_col == 6:
                rook = self.board[to_row][7]
                self.board[to_row][5] = rook
                self.board[to_row][7] = None
            else:
                rook = self.board[to_row][0]
                self.board[to_row][3] = rook
                self.board[to_row][0] = None

        if piece.kind == "p" and abs(to_row - from_row) == 2:
            self.en_passant = ((from_row + to_row) // 2, from_col)
        else:
            self.en_passant = None

        if piece.kind == "p" and to_row in (0, 7):
            piece.kind = promotion if promotion in PROMOTION_PIECES else "q"
            move_name += f"={piece.kind.upper()}"

        if piece.kind == "k":
            self.castling_rights[piece.color]["K"] = False
            self.castling_rights[piece.color]["Q"] = False
        if piece.kind == "r":
            if from_row == 7 and from_col == 0:
                self.castling_rights["w"]["Q"] = False
            elif from_row == 7 and from_col == 7:
                self.castling_rights["w"]["K"] = False
            elif from_row == 0 and from_col == 0:
                self.castling_rights["b"]["Q"] = False
            elif from_row == 0 and from_col == 7:
                self.castling_rights["b"]["K"] = False
        if captured and captured.kind == "r":
            if to_row == 7 and to_col == 0:
                self.castling_rights["w"]["Q"] = False
            elif to_row == 7 and to_col == 7:
                self.castling_rights["w"]["K"] = False
            elif to_row == 0 and to_col == 0:
                self.castling_rights["b"]["Q"] = False
            elif to_row == 0 and to_col == 7:
                self.castling_rights["b"]["K"] = False

        piece.has_moved = True
        self.move_history.append(move_name)
        self.turn = "b" if self.turn == "w" else "w"
        return move_name

    def result(self) -> Optional[str]:
        from rules import game_result
        return game_result(self)
