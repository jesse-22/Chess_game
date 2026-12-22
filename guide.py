# Provides a guide window explaining how to play chess.
# The guide includes explanations of the objective, turns, and how each piece moves.
# It is intended to help new players understand the basic rules and gameplay.

import tkinter as tk


def show_guide(parent: tk.Misc) -> None:
    window = tk.Toplevel(parent)
    window.title("How to Play Guide")
    window.geometry("520x560")
    window.minsize(420, 400)
    window.transient(parent)

    content_frame = tk.Frame(window)
    content_frame.pack(fill="both", expand=True, padx=12, pady=12)

    scrollbar = tk.Scrollbar(content_frame)
    scrollbar.pack(side="right", fill="y")

    content = tk.Text(
        content_frame,
        wrap="word",
        yscrollcommand=scrollbar.set,
        padx=12,
        pady=10,
        relief="flat",
        font=("Helvetica", 12),
    )
    content.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=content.yview)

    content.tag_configure("title", font=("Helvetica", 16, "bold"), spacing3=8)
    content.tag_configure(
        "heading",
        font=("Helvetica", 13, "bold"),
        spacing1=10,
        spacing3=4,
    )

    content.insert("end", "How to Play Chess\n", "title")
    content.insert(
        "end",
        "Choose Play vs Computer or Play vs Another Person from the start menu. "
        "White moves first. Click one of your pieces to select it; legal "
        "destination squares are highlighted. Click a highlighted square to "
        "move or capture. Press Escape to clear your selection.\n\n",
    )

    content.insert("end", "Objective and turns\n", "heading")
    content.insert(
        "end",
        "Players take turns moving one piece. The goal is to checkmate the "
        "opponent's king: put it in check with no legal move to escape. You "
        "cannot make a move that leaves your own king in check. If a player "
        "has no legal move and is not in check, the result is a stalemate "
        "draw.\n\n",
    )

    content.insert("end", "How the pieces move\n", "heading")
    content.insert(
        "end",
        "Pawn: Moves forward one square into an empty square, or two squares "
        "from its starting position if both squares are empty. Captures one "
        "square diagonally forward. En passant can capture an opposing pawn "
        "that just moved two squares, but only on the next move. A pawn that "
        "reaches the far side promotes to a queen, rook, bishop, or knight.\n\n"
        "Knight: Moves in an L shape (two squares in one direction, then one "
        "perpendicular). It can jump over other pieces.\n\n"
        "Bishop: Moves any number of unobstructed squares diagonally.\n\n"
        "Rook: Moves any number of unobstructed squares horizontally or "
        "vertically.\n\n"
        "Queen: Moves any number of unobstructed squares horizontally, "
        "vertically, or diagonally.\n\n"
        "King: Moves one square in any direction. It can also castle two "
        "squares toward a rook if neither piece has moved, the squares between "
        "them are empty, and the king is not in check or crossing an attacked "
        "square.\n\n"
        "Pieces cannot move through other pieces, except the knight. A piece "
        "captures an opponent by moving onto its square.",
    )
    content.configure(state="disabled")

    tk.Button(window, text="Close", command=window.destroy).pack(pady=(0, 12))
