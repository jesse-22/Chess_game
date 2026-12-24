from pathlib import Path
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog

from chess import ChessApp
from computer_difficulty import DIFFICULTY_LEVELS
from guide import show_guide
from tutorial import show_tutorial


PROJECT_ROOT = Path(__file__).resolve().parent
WATCH_TRAIN_SCRIPT = PROJECT_ROOT / "watch_train_master.py"
VALIDATION_ACCURACY_PATTERN = re.compile(
    r"Best checkpoint validation top-1 accuracy: ([\d.]+)%"
)


def validation_accuracy_from_output(output: str) -> str | None:
    match = VALIDATION_ACCURACY_PATTERN.search(output)
    return f"{match.group(1)}%" if match is not None else None


def start_game(mode: str, difficulty: str = "novice") -> None:
    menu_root = getattr(start_game, "_menu_root", None)
    if menu_root is not None:
        menu_root.destroy()

    root = tk.Tk()
    app = ChessApp(root, mode=mode, difficulty=difficulty)
    app.update_status()
    root.mainloop()


def choose_computer_difficulty(parent: tk.Tk) -> None:
    dialog = tk.Toplevel(parent)
    dialog.title("Choose Computer Difficulty")
    dialog.transient(parent)
    dialog.grab_set()

    tk.Label(
        dialog,
        text="Choose a difficulty",
        font=("Helvetica", 14),
        pady=10,
    ).pack(padx=20)

    def choose(difficulty: str) -> None:
        dialog.destroy()
        start_game("computer", difficulty)

    for difficulty in DIFFICULTY_LEVELS:
        tk.Button(
            dialog,
            text=difficulty.title(),
            width=18,
            command=lambda level=difficulty: choose(level),
        ).pack(pady=4)

    dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)


def run_pgn_training(root: tk.Tk) -> None:
    folder = simpledialog.askstring(
        "Train from PGNs",
        "Enter the folder containing your PGN files:",
        initialvalue=str(PROJECT_ROOT / "dataset"),
        parent=root,
    )
    if folder is None or not folder.strip():
        return

    dataset = Path(folder.strip()).expanduser()
    if not dataset.is_dir():
        messagebox.showerror(
            "Folder not found",
            f"The selected folder does not exist:\n{dataset}",
            parent=root,
        )
        return

    root.withdraw()
    progress = tk.Toplevel(root)
    progress.title("Training Master")
    progress.resizable(False, False)
    progress.protocol("WM_DELETE_WINDOW", lambda: None)
    tk.Label(
        progress,
        text="Training is running. This may take a while.",
        padx=24,
        pady=20,
    ).pack()

    def finish(
        result: subprocess.CompletedProcess[str] | None,
        error: OSError | None,
    ) -> None:
        progress.destroy()
        if error is not None:
            root.deiconify()
            messagebox.showerror("Training failed", str(error), parent=root)
        elif result is not None and result.returncode == 0:
            accuracy = validation_accuracy_from_output(result.stdout)
            if accuracy is None:
                root.deiconify()
                messagebox.showerror(
                    "Training result unavailable",
                    "Training completed, but its validation accuracy was not reported.",
                    parent=root,
                )
                return

            results = tk.Toplevel(root)
            results.title("Training Complete")
            results.resizable(False, False)
            tk.Label(
                results,
                text="The training session is over.",
                font=("Helvetica", 16),
                pady=12,
            ).pack(padx=24)
            tk.Label(
                results,
                text=f"Best checkpoint validation accuracy: {accuracy}",
                font=("Helvetica", 14),
                pady=8,
            ).pack(padx=24)
            tk.Label(
                results,
                text=(
                    "This measures correct move predictions on held-out games; "
                    "it is not a playing-strength rating."
                ),
                wraplength=360,
                justify="center",
                pady=8,
            ).pack(padx=24)
            tk.Label(
                results,
                text="When you are done viewing, click Return to Main Menu.",
                pady=8,
            ).pack(padx=24)

            def return_to_menu() -> None:
                results.destroy()
                root.deiconify()

            tk.Button(
                results,
                text="Return to Main Menu",
                command=return_to_menu,
            ).pack(pady=(4, 16))
            results.protocol("WM_DELETE_WINDOW", return_to_menu)
        elif result is not None:
            root.deiconify()
            details = (result.stderr or result.stdout).strip()
            message = f"Training exited with code {result.returncode}."
            if details:
                message += "\n\n" + details[-3000:]
            messagebox.showerror("Training failed", message, parent=root)

    def train() -> None:
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    str(WATCH_TRAIN_SCRIPT),
                    str(dataset.resolve()),
                    "--once",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as error:
            root.after(0, finish, None, error)
            return
        root.after(0, finish, result, None)

    threading.Thread(target=train, daemon=True).start()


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
        command=lambda: choose_computer_difficulty(root),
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
        text="Train from PGN Folder",
        width=18,
        command=lambda: run_pgn_training(root),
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
