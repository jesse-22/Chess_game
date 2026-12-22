# Handles user interactions and selections on the chessboard.
# Supports both the user and computer 
 # Provides the base class for managing user selections and interactions.

import tkinter as tk
from typing import Optional

from computer_logic import make_computer_move
from moves import PROMOTION_PIECES

# Base class for handling user selection and interaction with the chessboard.

class UserSelection:
    def clear_selection(self) -> None:
        self.selected: Optional[tuple[int, int]] = None
        self.legal_destinations: set[tuple[int, int]] = set()
        self.draw_board()

    # Handle a click on a square.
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
                    self.root.after(300, self.run_computer_move)
                return

        if piece and piece.color == self.game.turn:
            self.selected = (row, col)
            self.legal_destinations = set(self.game.legal_moves(row, col))
        else:
            self.clear_selection()
        self.draw_board()

    # Executes the computer's move if in computer mode and it's the computer's turn.
     # This method is called after a short delay to allow the GUI to update before the computer moves.
     # This ensures that the user sees the move being made before the computer's move is executed.
    def run_computer_move(self) -> None:
        if self.mode != "computer" or self.game.turn != "b":
            return
        if make_computer_move(self.game, getattr(self, "difficulty", "novice")):
            self.draw_board()
        self.update_status()
        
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
