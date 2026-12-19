# Chess window layout module.

import tkinter as tk
from typing import Callable

from board import ChessBoard

# Layout for the main chess window, including the status label, chess board, and control buttons.
class ChessWindowLayout:
    def __init__(
        self,
        root: tk.Tk,
        on_square: Callable[[int, int], None],
        on_new_game: Callable[[], None],
        on_quit: Callable[[], None],
        on_escape: Callable[[], None],
    ) -> None:
        root.title("Python Chess")

        self.status = tk.Label(root, text="", font=("Helvetica", 14), height=2)
        self.status.pack(fill="x")

        self.board = ChessBoard(root, on_square)

        controls = tk.Frame(root)
        controls.pack(pady=(0, 10))
        tk.Button(controls, text="New Game", command=on_new_game).pack(
            side="left", padx=5
        )
        tk.Button(controls, text="Quit", command=on_quit).pack(
            side="left", padx=5
        )

        root.bind("<Escape>", lambda event: on_escape())
