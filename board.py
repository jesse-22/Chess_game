# A simple chessboard GUI component using Tkinter.
# Supports drawing the board, highlighting selected squares and legal moves.
# Uses Unicode chess symbols for piece representation.


import tkinter as tk
import tkinter.font as tkfont
from typing import Callable, Iterable, Optional


SOLID_PIECE_SYMBOLS = {
    "k": "\u265a",
    "q": "\u265b",
    "r": "\u265c",
    "b": "\u265d",
    "n": "\u265e",
    "p": "\u265f",
}

PIECE_SYMBOLS = {
    (color, kind): symbol
    for color in ("w", "b")
    for kind, symbol in SOLID_PIECE_SYMBOLS.items()
}

PIECE_COLORS = {
    "w": "#ffffff",
    "b": "#000000",
}

PIECE_FONT_CANDIDATES = (
    "Segoe UI Symbol",
    "Apple Symbols",
    "DejaVu Sans",
    "Arial Unicode MS",
    "Noto Sans Symbols 2",
    "Noto Sans Symbols",
)


def piece_font_family(parent: tk.Misc) -> str:
    available = {family.casefold() for family in tkfont.families(parent)}
    for family in PIECE_FONT_CANDIDATES:
        if family.casefold() in available:
            return family
    return "TkDefaultFont"


class ChessBoard:
    def __init__(
        self,
        parent: tk.Widget,
        on_square: Callable[[int, int], None],
    ) -> None:
        self.frame = tk.Frame(parent)
        self.frame.pack(padx=10, pady=10)
        self.buttons: list[list[tk.Label]] = []
        piece_font = piece_font_family(parent)

        for row in range(8):
            button_row = []
            for col in range(8):
                square = tk.Label(
                    self.frame,
                    width=4,
                    height=2,
                    font=(piece_font, 28),
                    borderwidth=0,
                    highlightthickness=0,
                    anchor="center",
                )
                square.bind(
                    "<Button-1>",
                    lambda _event, r=row, c=col: on_square(r, c),
                )
                square.grid(row=row, column=col)
                button_row.append(square)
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
                foreground = "#000000"
                if piece is not None:
                    text = PIECE_SYMBOLS[(piece.color, piece.kind)]
                    foreground = PIECE_COLORS[piece.color]

                self.buttons[row][col].config(
                    text=text,
                    bg=base,
                    fg=foreground,
                )
