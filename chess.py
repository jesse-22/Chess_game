import copy
import tkinter as tk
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
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece.color == color and piece.kind == "k":
                    return row, col
        raise ValueError(f"No {color} king on the board")

    def is_square_attacked(self, row: int, col: int, by_color: str) -> bool:
        pawn_row_delta = -1 if by_color == "w" else 1
        for dc in (-1, 1):
            source_row = row - pawn_row_delta
            source_col = col - dc
            if self.in_bounds(source_row, source_col):
                piece = self.board[source_row][source_col]
                if piece and piece.color == by_color and piece.kind == "p":
                    return True

        for dr, dc in ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
                        (1, -2), (1, 2), (2, -1), (2, 1)):
            r, c = row + dr, col + dc
            if self.in_bounds(r, c):
                piece = self.board[r][c]
                if piece and piece.color == by_color and piece.kind == "n":
                    return True

        for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            r, c = row + dr, col + dc
            while self.in_bounds(r, c):
                piece = self.board[r][c]
                if piece:
                    if piece.color == by_color and piece.kind in ("b", "q"):
                        return True
                    break
                r += dr
                c += dc

        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            r, c = row + dr, col + dc
            while self.in_bounds(r, c):
                piece = self.board[r][c]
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
                if self.in_bounds(r, c):
                    piece = self.board[r][c]
                    if piece and piece.color == by_color and piece.kind == "k":
                        return True
        return False

    def is_in_check(self, color: str) -> bool:
        row, col = self.find_king(color)
        enemy = "b" if color == "w" else "w"
        return self.is_square_attacked(row, col, enemy)

    def pseudo_legal_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        piece = self.board[row][col]
        if not piece:
            return []

        moves: list[tuple[int, int]] = []

        if piece.kind == "p":
            direction = -1 if piece.color == "w" else 1
            start_row = 6 if piece.color == "w" else 1
            next_row = row + direction
            if self.in_bounds(next_row, col) and self.board[next_row][col] is None:
                moves.append((next_row, col))
                next_two = row + 2 * direction
                if row == start_row and self.board[next_two][col] is None:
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

        elif piece.kind == "n":
            for dr, dc in ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
                            (1, -2), (1, 2), (2, -1), (2, 1)):
                r, c = row + dr, col + dc
                if self.in_bounds(r, c):
                    target = self.board[r][c]
                    if target is None or target.color != piece.color:
                        moves.append((r, c))

        elif piece.kind in ("b", "r", "q"):
            directions: tuple[tuple[int, int], ...]
            if piece.kind == "b":
                directions = ((-1, -1), (-1, 1), (1, -1), (1, 1))
            elif piece.kind == "r":
                directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
            else:
                directions = ((-1, -1), (-1, 1), (1, -1), (1, 1),
                              (-1, 0), (1, 0), (0, -1), (0, 1))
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

        elif piece.kind == "k":
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    r, c = row + dr, col + dc
                    if self.in_bounds(r, c):
                        target = self.board[r][c]
                        if target is None or target.color != piece.color:
                            moves.append((r, c))

            enemy = "b" if piece.color == "w" else "w"
            home_row = 7 if piece.color == "w" else 0
            if row == home_row and col == 4 and not self.is_square_attacked(row, col, enemy):
                rights = self.castling_rights[piece.color]
                king_rook = self.board[home_row][7]
                if (rights["K"] and king_rook and king_rook.kind == "r"
                        and king_rook.color == piece.color
                        and self.board[home_row][5] is None
                        and self.board[home_row][6] is None
                        and not self.is_square_attacked(home_row, 5, enemy)
                        and not self.is_square_attacked(home_row, 6, enemy)):
                    moves.append((home_row, 6))

                queen_rook = self.board[home_row][0]
                if (rights["Q"] and queen_rook and queen_rook.kind == "r"
                        and queen_rook.color == piece.color
                        and self.board[home_row][1] is None
                        and self.board[home_row][2] is None
                        and self.board[home_row][3] is None
                        and not self.is_square_attacked(home_row, 3, enemy)
                        and not self.is_square_attacked(home_row, 2, enemy)):
                    moves.append((home_row, 2))

        return moves

    def legal_moves(self, row: int, col: int) -> list[tuple[int, int]]:
        piece = self.board[row][col]
        if not piece or piece.color != self.turn:
            return []

        legal = []
        for destination in self.pseudo_legal_moves(row, col):
            candidate = copy.deepcopy(self)
            candidate.make_move(row, col, destination[0], destination[1], "q")
            if not candidate.is_in_check(piece.color):
                legal.append(destination)
        return legal

    def all_legal_moves(self, color: str) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        moves = []
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece.color == color:
                    original_turn = self.turn
                    self.turn = color
                    destinations = self.legal_moves(row, col)
                    self.turn = original_turn
                    for dest_row, dest_col in destinations:
                        moves.append(((row, col), (dest_row, dest_col)))
        return moves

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
        if not self.all_legal_moves(self.turn):
            if self.is_in_check(self.turn):
                winner = "White" if self.turn == "b" else "Black"
                return f"Checkmate - {winner} wins"
            return "Stalemate"
        if self.is_in_check(self.turn):
            return "Check"
        return None


PIECE_SYMBOLS = {
    ("w", "k"): "\u2654", ("w", "q"): "\u2655",
    ("w", "r"): "\u2656", ("w", "b"): "\u2657",
    ("w", "n"): "\u2658", ("w", "p"): "\u2659",
    ("b", "k"): "\u265a", ("b", "q"): "\u265b",
    ("b", "r"): "\u265c", ("b", "b"): "\u265d",
    ("b", "n"): "\u265e", ("b", "p"): "\u265f",
}


class ChessApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Python Chess")
        self.game = ChessGame()
        self.selected: Optional[tuple[int, int]] = None
        self.legal_destinations: set[tuple[int, int]] = set()

        self.status = tk.Label(root, text="", font=("Helvetica", 14), height=2)
        self.status.pack(fill="x")

        board_frame = tk.Frame(root)
        board_frame.pack(padx=10, pady=10)
        self.buttons: list[list[tk.Button]] = []
        for row in range(8):
            button_row = []
            for col in range(8):
                button = tk.Button(
                    board_frame,
                    width=4,
                    height=2,
                    font=("Arial Unicode MS", 28),
                    relief="flat",
                    command=lambda r=row, c=col: self.on_square(r, c),
                )
                button.grid(row=row, column=col)
                button_row.append(button)
            self.buttons.append(button_row)

        controls = tk.Frame(root)
        controls.pack(pady=(0, 10))
        tk.Button(controls, text="New Game", command=self.new_game).pack(side="left", padx=5)
        tk.Button(controls, text="Quit", command=root.quit).pack(side="left", padx=5)

        self.root.bind("<Escape>", lambda event: self.clear_selection())
        self.draw_board()

    def clear_selection(self) -> None:
        self.selected = None
        self.legal_destinations = set()
        self.draw_board()

    def new_game(self) -> None:
        self.game.reset()
        self.clear_selection()
        self.update_status()

    def on_square(self, row: int, col: int) -> None:
        result = self.game.result()
        if result and ("wins" in result or result == "Stalemate"):
            return

        piece = self.game.board[row][col]
        if self.selected:
            from_row, from_col = self.selected
            if (row, col) in self.legal_destinations:
                moving_piece = self.game.board[from_row][from_col]
                promotion = "q"
                if moving_piece and moving_piece.kind == "p" and row in (0, 7):
                    promotion = self.ask_promotion(moving_piece.color)
                self.game.make_move(from_row, from_col, row, col, promotion)
                self.clear_selection()
                self.update_status()
                return

        if piece and piece.color == self.game.turn:
            self.selected = (row, col)
            self.legal_destinations = set(self.game.legal_moves(row, col))
        else:
            self.clear_selection()
        self.draw_board()

    def ask_promotion(self, color: str) -> str:
        dialog = tk.Toplevel(self.root)
        dialog.title("Promote pawn")
        dialog.transient(self.root)
        dialog.grab_set()
        choice = {"kind": "q"}

        def choose(kind: str) -> None:
            choice["kind"] = kind
            dialog.destroy()

        labels = {"q": "Queen", "r": "Rook", "b": "Bishop", "n": "Knight"}
        for kind in PROMOTION_PIECES:
            tk.Button(
                dialog,
                text=labels[kind],
                width=10,
                command=lambda k=kind: choose(k),
            ).pack(side="left", padx=4, pady=10)
        dialog.wait_window()
        return choice["kind"]

    def draw_board(self) -> None:
        for row in range(8):
            for col in range(8):
                base = "#f0d9b5" if (row + col) % 2 == 0 else "#b58863"
                if self.selected == (row, col):
                    base = "#7fb3d5"
                elif (row, col) in self.legal_destinations:
                    base = "#90c890"

                piece = self.game.board[row][col]
                text = PIECE_SYMBOLS[(piece.color, piece.kind)] if piece else ""
                self.buttons[row][col].config(
                    text=text,
                    bg=base,
                    activebackground=base,
                )

    def update_status(self) -> None:
        result = self.game.result()
        if result:
            self.status.config(text=result)
        else:
            name = "White" if self.game.turn == "w" else "Black"
            self.status.config(text=f"{name} to move")


def main() -> None:
    root = tk.Tk()
    app = ChessApp(root)
    app.update_status()
    root.mainloop()


if __name__ == "__main__":
    main()