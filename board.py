import tkinter as tk
from typing import Callable, Iterable, Optional


PIECE_SYMBOLS = {
    ("w", "k"): "\u2654", ("w", "q"): "\u2655",
    ("w", "r"): "\u2656", ("w", "b"): "\u2657",
    ("w", "n"): "\u2658", ("w", "p"): "\u2659",
    ("b", "k"): "\u265a", ("b", "q"): "\u265b",
    ("b", "r"): "\u265c", ("b", "b"): "\u265d",
    ("b", "n"): "\u265e", ("b", "p"): "\u265f",
}


class ChessBoard:
    def __init__(
        self,
        parent: tk.Widget,
        on_square: Callable[[int, int], None],
    ) -> None:
        self.frame = tk.Frame(parent)
        self.frame.pack(padx=10, pady=10)
        self.buttons: list[list[tk.Button]] = []

        for row in range(8):
            button_row = []
            for col in range(8):
                button = tk.Button(
                    self.frame,
                    width=4,
                    height=2,
                    font=("Arial Unicode MS", 28),
                    relief="flat",
                    command=lambda r=row, c=col: on_square(r, c),
                )
                button.grid(row=row, column=col)
                button_row.append(button)
            self.buttons.append(button_row)

    def draw(
        self,
        board: list[list[object]],
        selected: Optional[tuple[int, int]] = None,
        legal_destinations: Optional[Iterable[tuple[int, int]]] = None,
    ) -> None:
        destinations = set(legal_destinations or ())

        for row in range(8):
            for col in range(8):
                base = "#f0d9b5" if (row + col) % 2 == 0 else "#b58863"
                if selected == (row, col):
                    base = "#7fb3d5"
                elif (row, col) in destinations:
                    base = "#90c890"

                piece = board[row][col]
                text = ""
                if piece is not None:
                    text = PIECE_SYMBOLS[(piece.color, piece.kind)]

                self.buttons[row][col].config(
                    text=text,
                    bg=base,
                    activebackground=base,
                )
