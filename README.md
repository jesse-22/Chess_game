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

The chess rules and move-generation logic are in `moves.py`; `chess.py`
contains the graphical interface and imports the game engine from that module.

Run `python3 start_menu.py` to choose between playing against the computer or
another person.

Computer-opponent move selection is implemented in `computer_logic.py`.
