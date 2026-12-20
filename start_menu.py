import tkinter as tk

from chess import ChessApp
from guide import show_guide
from tutorial import show_tutorial


def start_game(mode: str) -> None:
    menu_root = getattr(start_game, "_menu_root", None)
    if menu_root is not None:
        menu_root.destroy()

    root = tk.Tk()
    app = ChessApp(root, mode=mode)
    app.update_status()
    root.mainloop()


def show_start_menu() -> None:
    root = tk.Tk()
    root.title("Python Chess")
    root.resizable(False, False)

    start_game._menu_root = root

    tk.Label(
        root,
        text="Choose a game mode",
        font=("Helvetica", 18),
        pady=15,
    ).pack(padx=30)

    buttons = tk.Frame(root)
    buttons.pack(padx=20, pady=(0, 20))

    tk.Button(
        buttons,
        text="Play vs Computer",
        width=18,
        command=lambda: start_game("computer"),
    ).pack(pady=5)
    tk.Button(
        buttons,
        text="Play vs Another Person",
        width=18,
        command=lambda: start_game("two_player"),
    ).pack(pady=5)
    tk.Button(
        buttons,
        text="How to Play Guide",
        width=18,
        command=lambda: show_guide(root),
    ).pack(pady=5)
    tk.Button(
        buttons,
        text="Demonstrations",
        width=18,
        command=lambda: show_tutorial(root),
    ).pack(pady=5)
    tk.Button(
        buttons,
        text="Quit",
        width=18,
        command=root.destroy,
    ).pack(pady=5)

    root.mainloop()


if __name__ == "__main__":
    show_start_menu()
