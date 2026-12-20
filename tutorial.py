from dataclasses import dataclass
import tkinter as tk
from tkinter import ttk

from board import ChessBoard
from moves import Piece


@dataclass(frozen=True)
class ScenarioPiece:
    position: tuple[int, int]
    color: str
    kind: str


@dataclass(frozen=True)
class PieceTutorial:
    name: str
    kind: str
    start: tuple[int, int]
    path: tuple[tuple[int, int], ...]
    description: str
    other_pieces: tuple[ScenarioPiece, ...]


TUTORIAL_DEMOS = (
    PieceTutorial(
        "Pawn",
        "p",
        (6, 4),
        ((5, 4), (4, 5)),
        "Moves forward one square. From its starting row, it may move two "
        "squares. It captures diagonally and can promote at the far side.",
        (
            ScenarioPiece((4, 5), "b", "n"),
            ScenarioPiece((5, 3), "b", "p"),
            ScenarioPiece((6, 2), "w", "b"),
            ScenarioPiece((7, 0), "w", "r"),
        ),
    ),
    PieceTutorial(
        "Knight",
        "n",
        (7, 1),
        ((5, 2),),
        "Moves in an L shape: two squares, then one perpendicular. It can "
        "jump over other pieces.",
        (
            ScenarioPiece((6, 1), "w", "p"),
            ScenarioPiece((6, 2), "w", "p"),
            ScenarioPiece((5, 2), "b", "p"),
            ScenarioPiece((4, 5), "b", "b"),
            ScenarioPiece((7, 7), "w", "r"),
        ),
    ),
    PieceTutorial(
        "Bishop",
        "b",
        (6, 2),
        ((5, 3), (4, 4), (3, 5), (2, 6)),
        "Slides any number of unobstructed squares diagonally.",
        (
            ScenarioPiece((2, 6), "b", "p"),
            ScenarioPiece((5, 1), "b", "n"),
            ScenarioPiece((6, 1), "w", "p"),
            ScenarioPiece((7, 0), "w", "r"),
        ),
    ),
    PieceTutorial(
        "Rook",
        "r",
        (4, 0),
        ((3, 0), (2, 0), (1, 0), (0, 0)),
        "Slides any number of unobstructed squares horizontally or vertically.",
        (
            ScenarioPiece((0, 0), "b", "r"),
            ScenarioPiece((4, 2), "b", "p"),
            ScenarioPiece((6, 1), "w", "p"),
            ScenarioPiece((2, 5), "b", "n"),
        ),
    ),
    PieceTutorial(
        "Queen",
        "q",
        (4, 3),
        ((3, 4), (2, 5), (1, 6), (0, 7)),
        "Slides any number of unobstructed squares horizontally, vertically, "
        "or diagonally.",
        (
            ScenarioPiece((0, 7), "b", "b"),
            ScenarioPiece((4, 1), "b", "p"),
            ScenarioPiece((6, 3), "w", "b"),
            ScenarioPiece((7, 0), "w", "r"),
        ),
    ),
    PieceTutorial(
        "King",
        "k",
        (4, 4),
        ((3, 4),),
        "Moves one square in any direction. It may also castle in eligible "
        "positions.",
        (
            ScenarioPiece((4, 3), "w", "p"),
            ScenarioPiece((5, 5), "w", "b"),
            ScenarioPiece((0, 0), "b", "r"),
            ScenarioPiece((0, 7), "b", "n"),
        ),
    ),
)


class PieceMovementTutorial:
    ANIMATION_DELAY_MS = 900

    def __init__(self, parent: tk.Misc) -> None:
        self.window = tk.Toplevel(parent)
        self.window.title("Piece Movement Tutorial")
        self.window.transient(parent)
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.demo_index = 0
        self.board: list[list[object]] = []
        self.position = (0, 0)
        self.path_index = 0
        self._after_id: str | None = None

        tk.Label(
            self.window,
            text="How the pieces move",
            font=("Helvetica", 18, "bold"),
            pady=8,
        ).pack()
        tk.Label(
            self.window,
            text="Choose a piece to watch, then use Replay or Next at your pace.",
            font=("Helvetica", 11),
            pady=4,
        ).pack()

        self.selected_piece = tk.StringVar(
            value=TUTORIAL_DEMOS[self.demo_index].name
        )
        piece_selector = tk.Frame(self.window)
        piece_selector.pack(pady=5)
        tk.Label(piece_selector, text="Demonstrate:").pack(side="left", padx=5)
        selector = ttk.Combobox(
            piece_selector,
            textvariable=self.selected_piece,
            values=tuple(demo.name for demo in TUTORIAL_DEMOS),
            state="readonly",
            width=14,
        )
        selector.pack(side="left", padx=5)
        selector.bind("<<ComboboxSelected>>", self._select_demo)

        self.board_widget = ChessBoard(self.window, self._ignore_square_click)
        self.description = tk.Label(
            self.window,
            text="",
            font=("Helvetica", 12),
            wraplength=560,
            justify="center",
            height=3,
        )
        self.description.pack(fill="x", padx=20, pady=4)
        self.progress = tk.Label(self.window, text="", font=("Helvetica", 11))
        self.progress.pack(pady=4)

        controls = tk.Frame(self.window)
        controls.pack(pady=10)
        tk.Button(controls, text="Replay", command=self.replay).pack(
            side="left", padx=5
        )
        tk.Button(controls, text="Next", command=self.next_demo).pack(
            side="left", padx=5
        )
        tk.Button(controls, text="Close", command=self.close).pack(
            side="left", padx=5
        )

        self._show_demo(0)
        self.window.update_idletasks()
        width = self.window.winfo_reqwidth()
        height = self.window.winfo_reqheight()
        x = max((self.window.winfo_screenwidth() - width) // 2, 0)
        y = max((self.window.winfo_screenheight() - height - 40) // 2, 0)
        self.window.geometry(f"{width}x{height}+{x}+{y}")

    def _ignore_square_click(self, row: int, col: int) -> None:
        return

    def _schedule(self, callback, delay_ms: int) -> None:
        self._after_id = self.window.after(delay_ms, callback)

    def _cancel_scheduled(self) -> None:
        if self._after_id is not None:
            self.window.after_cancel(self._after_id)
            self._after_id = None

    def _select_demo(self, _event: tk.Event) -> None:
        selected_name = self.selected_piece.get()
        index = next(
            index
            for index, demo in enumerate(TUTORIAL_DEMOS)
            if demo.name == selected_name
        )
        self._show_demo(index)

    def _show_demo(self, index: int) -> None:
        self._cancel_scheduled()
        self.demo_index = index % len(TUTORIAL_DEMOS)
        demo = TUTORIAL_DEMOS[self.demo_index]
        self.selected_piece.set(demo.name)
        self.position = demo.start
        self.path_index = 0
        self.board = [[None for _ in range(8)] for _ in range(8)]
        for other_piece in demo.other_pieces:
            row, col = other_piece.position
            self.board[row][col] = Piece(
                other_piece.color,
                other_piece.kind,
            )
        self.board[demo.start[0]][demo.start[1]] = Piece("w", demo.kind)
        self.description.config(text=f"{demo.name}: {demo.description}")
        self.progress.config(
            text=f"Piece {self.demo_index + 1} of {len(TUTORIAL_DEMOS)}"
        )
        self.board_widget.draw(
            self.board,
            selected=self.position,
            legal_destinations=demo.path,
        )
        self._schedule(self._animate_next_square, self.ANIMATION_DELAY_MS)

    def _animate_next_square(self) -> None:
        self._after_id = None
        demo = TUTORIAL_DEMOS[self.demo_index]
        if self.path_index >= len(demo.path):
            self.progress.config(
                text=f"Piece {self.demo_index + 1} of {len(TUTORIAL_DEMOS)}"
                " - example complete"
            )
            return

        destination = demo.path[self.path_index]
        piece = self.board[self.position[0]][self.position[1]]
        self.board[self.position[0]][self.position[1]] = None
        self.board[destination[0]][destination[1]] = piece
        self.position = destination
        self.path_index += 1
        self.board_widget.draw(
            self.board,
            selected=self.position,
            legal_destinations=demo.path[self.path_index:],
        )
        self.progress.config(
            text=f"Piece {self.demo_index + 1} of {len(TUTORIAL_DEMOS)}"
            f" - step {self.path_index} of {len(demo.path)}"
        )
        self._schedule(self._animate_next_square, self.ANIMATION_DELAY_MS)

    def next_demo(self) -> None:
        self._show_demo(self.demo_index + 1)

    def replay(self) -> None:
        self._show_demo(self.demo_index)

    def close(self) -> None:
        self._cancel_scheduled()
        self.window.destroy()


def show_tutorial(parent: tk.Misc) -> PieceMovementTutorial:
    return PieceMovementTutorial(parent)
