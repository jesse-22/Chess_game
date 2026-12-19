# This module contains the chess data structures and piece movement logic.


from dataclasses import dataclass
from typing import Optional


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
            return self.pawn_moves(row, col)
        if piece.kind == "n":
            return self.knight_moves(row, col)
        if piece.kind == "b":
            return self.bishop_moves(row, col)
        if piece.kind == "r":
            return self.rook_moves(row, col)
        if piece.kind == "q":
            return self.queen_moves(row, col)
        if piece.kind == "k":
            return self.king_moves(row, col)
        return []

    def pawn_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        piece = self.board[row][col]
        if piece is None:
            return []

        moves: list[tuple[int, int]] = []
        direction = -1 if piece.color == "w" else 1
        start_row = 6 if piece.color == "w" else 1
        next_row = row + direction

        if self.in_bounds(next_row, col) and self.board[next_row][col] is None:
            moves.append((next_row, col))
            next_two = row + 2 * direction
            if (row == start_row
                    and self.in_bounds(next_two, col)
                    and self.board[next_two][col] is None):
                moves.append((next_two, col))

        for dc in (-1, 1):
            r, c = row + direction, col + dc
            if not self.in_bounds(r, c):
                continue
            target = self.board[r][c]
            if target and target.color != piece.color:
                moves.append((r, c))
            elif (r, c) == self.en_passant:
                moves.append((r, c))
        return moves

    def knight_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        piece = self.board[row][col]
        if piece is None:
            return []

        moves: list[tuple[int, int]] = []
        offsets = (
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1),
        )
        for dr, dc in offsets:
            r, c = row + dr, col + dc
            if not self.in_bounds(r, c):
                continue
            target = self.board[r][c]
            if target is None or target.color != piece.color:
                moves.append((r, c))
        return moves

    def bishop_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return self.sliding_moves(
            row,
            col,
            ((-1, -1), (-1, 1), (1, -1), (1, 1)),
        )

    def rook_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return self.sliding_moves(
            row,
            col,
            ((-1, 0), (1, 0), (0, -1), (0, 1)),
        )

    def queen_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        return self.sliding_moves(
            row,
            col,
            (
                (-1, -1), (-1, 1), (1, -1), (1, 1),
                (-1, 0), (1, 0), (0, -1), (0, 1),
            ),
        )

    def sliding_moves(
        self,
        row: int,
        col: int,
        directions: tuple[tuple[int, int], ...],
    ) -> list[tuple[int, int]]:
        piece = self.board[row][col]
        if piece is None:
            return []

        moves: list[tuple[int, int]] = []
        for dr, dc in directions:
            r, c = row + dr, col + dc
            while self.in_bounds(r, c):
                target = self.board[r][c]
                if target is None:
                    moves.append((r, c))
                else:
                    if target.color != piece.color:
                        moves.append((r, c))
                    break
                r += dr
                c += dc
        return moves

    def king_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        piece = self.board[row][col]
        if piece is None:
            return []

        moves: list[tuple[int, int]] = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                r, c = row + dr, col + dc
                if not self.in_bounds(r, c):
                    continue
                target = self.board[r][c]
                if target is None or target.color != piece.color:
                    moves.append((r, c))

        home_row = 7 if piece.color == "w" else 0
        if row == home_row and col == 4:
            rights = self.castling_rights[piece.color]
            king_rook = self.board[home_row][7]
            if (rights["K"] and king_rook and king_rook.kind == "r"
                    and king_rook.color == piece.color
                    and self.board[home_row][5] is None
                    and self.board[home_row][6] is None):
                moves.append((home_row, 6))

            queen_rook = self.board[home_row][0]
            if (rights["Q"] and queen_rook and queen_rook.kind == "r"
                    and queen_rook.color == piece.color
                    and self.board[home_row][1] is None
                    and self.board[home_row][2] is None
                    and self.board[home_row][3] is None):
                moves.append((home_row, 2))
        return moves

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
