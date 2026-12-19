# A simple chess application using Tkinter for the GUI.
# Supports two-player and computer modes.
# Uses Unicode chess symbols for piece representation.
# Handles user interactions, game state, and rendering the chessboard.
import tkinter as tk
from typing import Optional

from board import ChessBoard, PIECE_SYMBOLS
from computer_logic import make_computer_move
from moves import ChessGame, Piece, PROMOTION_PIECES


class ChessApp:
    def __init__(self, root: tk.Tk, mode: str = "two_player") -> None:
        self.root = root
        self.root.title("Python Chess")
        self.mode = mode if mode in ("computer", "two_player") else "two_player"
        self.game = ChessGame()
        self.selected: Optional[tuple[int, int]] = None
        self.legal_destinations: set[tuple[int, int]] = set()

        self.status = tk.Label(root, text="", font=("Helvetica", 14), height=2)
        self.status.pack(fill="x")

        self.board_widget = ChessBoard(root, self.on_square)
        self.buttons = self.board_widget.buttons

        controls = tk.Frame(root)
        controls.pack(pady=(0, 10))
        tk.Button(controls, text="New Game", command=self.new_game).pack(side="left", padx=5)
        tk.Button(controls, text="Quit", command=self.return_to_menu).pack(side="left", padx=5)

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

    def return_to_menu(self) -> None:
        self.root.destroy()

        from start_menu import show_start_menu
        show_start_menu()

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
                if self.mode == "computer" and self.game.turn == "b":
                    self.root.after(300, self.make_computer_move)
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
        self.board_widget.draw(
            self.game.board,
            selected=self.selected,
            legal_destinations=self.legal_destinations,
        )

    def update_status(self) -> None:
        result = self.game.result()
        if result:
            self.status.config(text=result)
        else:
            if self.mode == "computer":
                name = "Your turn" if self.game.turn == "w" else "Computer to move"
            else:
                name = "White to move" if self.game.turn == "w" else "Black to move"
            self.status.config(text=name)

    def make_computer_move(self) -> None:
        if self.mode != "computer" or self.game.turn != "b":
            return
        if make_computer_move(self.game):
            self.draw_board()
        self.update_status()


def main() -> None:
    root = tk.Tk()
    app = ChessApp(root)
    app.update_status()
    root.mainloop()


if __name__ == "__main__":
    main()