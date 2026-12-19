# Python Chess

## Launching on macOS

Double-click `Python Chess.app` on the Desktop to play. This standalone
Apple-silicon app bundles Python and Tkinter, so Python does not need to be
installed to run it.

To rebuild the app from this source on an Apple-silicon Mac, install PyInstaller
and run:

```sh
python3 -m pip install pyinstaller
python3 -m PyInstaller --windowed --name "Python Chess" chess.py
```

The `.app` bundle is created in `dist/`. `Chess.command` is an alternative
source launcher and requires Python 3 with Tkinter.

Piece move generation and move execution are in `moves.py`; game-state rules,
including check, legal moves, checkmate, and stalemate, are in `rules.py`.
`chess.py` contains the graphical application and interaction handling.
`board.py` contains the Tkinter chess-board rendering.

Individual piece movement functions are in `pieces.py`; `moves.py` dispatches
each piece to the appropriate function.

Run `python3 start_menu.py` to choose between playing against the computer or
another person.

Computer-opponent move selection is implemented in `computer_logic.py`.
