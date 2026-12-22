import tkinter as tk
from typing import Optional

from moves import ChessGame, Piece
from user_selection import UserSelection
from window_layout import ChessWindowLayout


# Main chess application using Tkinter.
# Supports two-player and computer modes.
class ChessApp(UserSelection):
    def __init__(
        self,
        root: tk.Tk,
        mode: str = "two_player",
        difficulty: str = "novice",
    ) -> None:
        self.root = root
        self.mode = mode if mode in ("computer", "two_player") else "two_player"
        from computer_difficulty import normalize_difficulty
        self.difficulty = normalize_difficulty(difficulty)
        self.game = ChessGame()
        self.selected: Optional[tuple[int, int]] = None
        self.legal_destinations: set[tuple[int, int]] = set()

        self.window = ChessWindowLayout(
            root,
            on_square=self.on_square,
            on_new_game=self.new_game,
            on_quit=self.return_to_menu,
            on_escape=self.clear_selection,
        )
        self.status = self.window.status
        self.board_widget = self.window.board
        self.buttons = self.board_widget.buttons
        self.draw_board()

    def new_game(self) -> None:
        self.game.reset()
        self.clear_selection()
        self.update_status()

    def return_to_menu(self) -> None:
        self.root.destroy()

        from start_menu import show_start_menu
        show_start_menu()

    def draw_board(self) -> None:
        highlighted_destinations = (
            set()
            if self.mode == "computer"
            and self.difficulty in ("intermediate", "master")
            else self.legal_destinations
        )
        self.board_widget.draw(
            self.game.board,
            selected=self.selected,
            legal_destinations=highlighted_destinations,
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

def main() -> None:
    root = tk.Tk()
    app = ChessApp(root)
    app.update_status()
    root.mainloop()


if __name__ == "__main__":
    main()