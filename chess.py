import tkinter as tk
from typing import Optional

from computer_logic import make_computer_move
from moves import ChessGame, Piece, PROMOTION_PIECES


PIECE_SYMBOLS = {
    ("w", "k"): "\u2654", ("w", "q"): "\u2655",
    ("w", "r"): "\u2656", ("w", "b"): "\u2657",
    ("w", "n"): "\u2658", ("w", "p"): "\u2659",
    ("b", "k"): "\u265a", ("b", "q"): "\u265b",
    ("b", "r"): "\u265c", ("b", "b"): "\u265d",
    ("b", "n"): "\u265e", ("b", "p"): "\u265f",
}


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