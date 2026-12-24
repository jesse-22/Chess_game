# Python Chess

## Run from source

The game uses Python 3 and Tkinter, and runs on Windows, macOS, and Linux.
Tkinter is included with the standard Python installer; on Windows, make sure
the Tcl/Tk support option is selected during installation.

- **Windows:** double-click `Chess.bat`.
- **macOS/Linux:** run `python3 start_menu.py` from a terminal.

## Build a standalone app

PyInstaller creates a standalone build for the operating system where it is
run; build separately on Windows, macOS, or Linux. From the project directory:

```sh
python -m pip install -r requirements.txt pyinstaller
# macOS/Linux
python -m PyInstaller --windowed --name "Python Chess" --add-data "models/master_policy.pt:models" start_menu.py
# Windows (use a semicolon in --add-data)
python -m PyInstaller --windowed --name "Python Chess" --add-data "models/master_policy.pt;models" start_menu.py
```

On macOS/Linux, use `python3` instead of `python` if needed. The build is placed
in `dist/`. On Windows, the launcher is `dist\Python Chess\Python Chess.exe`.

## How to play

Choose **Play vs Computer** or **Play vs Another Person** from the start menu.
Select **How to Play Guide** for the rules guide or **Piece Movement Tutorial**
to watch an animation of each piece's movement.
White moves first. Click one of your pieces to select it; legal destination
squares are highlighted. Click a highlighted square to move or capture. Press
Escape to clear your selection. Use **New Game** to restart or **Quit** to
return to the mode menu.

The goal is to checkmate the opponent's king: put it under attack (in check)
with no legal move to escape. You may not make a move that leaves your own king
in check. If the player to move has no legal move and is not in check, the game
is a stalemate and ends in a draw.

### How the pieces move

- **Pawn:** Moves forward one square into an empty square. On its first move,
  it may move forward two squares if both are empty. It captures one square
  diagonally forward. If an opposing pawn just moved two squares past it, it
  may capture that pawn en passant on the next move. A pawn reaching the far
  side promotes to a queen, rook, bishop, or knight.
- **Knight:** Moves in an L shape: two squares in one direction and one square
  perpendicular. It is the only piece that can jump over other pieces.
- **Bishop:** Moves any number of unobstructed squares diagonally.
- **Rook:** Moves any number of unobstructed squares horizontally or vertically.
- **Queen:** Moves any number of unobstructed squares horizontally, vertically,
  or diagonally.
- **King:** Moves one square in any direction. It may also castle two squares
  toward a rook if neither piece has moved, the squares between them are empty,
  and the king is not in check or crossing an attacked square.

Except for the knight, pieces cannot move through other pieces. A piece captures
an opposing piece by moving onto its square.

Piece move generation and move execution are in `moves.py`; game-state rules,
including check, legal moves, checkmate, and stalemate, are in `rules.py`.
`chess.py` contains the graphical application and interaction handling.
`board.py` contains the Tkinter chess-board rendering.
`user_selection.py` contains piece selection, move execution, and promotion UI.
`window_layout.py` builds the main window's Tkinter widget layout.
`guide.py` displays the in-game how-to-play guide.
`tutorial.py` provides animated movement examples for each piece.

Individual piece movement functions are in `pieces.py`; `moves.py` dispatches
each piece to the appropriate function.

Run `python3 start_menu.py` to choose between playing against the computer or
another person.

Computer-opponent move selection is implemented in `computer_logic.py`.
The Master level uses a PyTorch policy trained on high-rated standard PGN
games when `models/master_policy.pt` exists; it scores only legal moves. Without
a trained model, it falls back to the built-in two-ply evaluator.

Install the chess and PyTorch dependencies, then train the model from a PGN:

```sh
python3 -m pip install -r requirements.txt
python3 train_master.py /path/to/Carlsen.pgn /path/to/Caruana.pgn --epochs 20
```

By default, training uses games where both players are rated at least 2500,
reserves 10% of games for validation, and writes the best validation checkpoint
to `models/master_policy.pt`. Training runs up to 20 epochs and stops early if
validation loss stops improving. Add `--resume --epochs 15` to continue training
an existing checkpoint. Multiple PGN files can be supplied; duplicate games
are removed before splitting. Use `--min-rating`, `--epochs`, `--batch-size`,
or `--patience` to adjust the training run.
This is supervised move imitation, not engine-based analysis, so the trained
policy is not guaranteed to play at grandmaster strength.

To automatically retrain whenever PGNs are added to `dataset/`, run:

```sh
python3 watch_train_master.py
```

The watcher creates `dataset/` if needed, searches it and its subfolders for
PGNs, waits for each file to finish copying, and trains using all found PGNs.
Identical PGN files are only included once. It also picks up PGNs already
there when it starts. When a checkpoint exists, training resumes from it.
Pass a different dataset directory as the first argument, or use `--epochs`,
`--min-rating`, and the other `train_master.py` options to adjust training.

The start menu also has a **Train from PGN Folder** button. Enter the folder
path when prompted; the menu waits for the first training attempt, then reports
the best checkpoint's validation accuracy. Click **Return to Main Menu** when
you are done viewing the result.
