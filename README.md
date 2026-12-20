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
python -m pip install pyinstaller
python -m PyInstaller --windowed --name "Python Chess" start_menu.py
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
