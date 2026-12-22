# Computer difficulty levels and move-selection behavior.

import copy
import random
from typing import Optional

from moves import ChessGame


NOVICE = "novice"
INTERMEDIATE = "intermediate"
MASTER = "master"
DIFFICULTY_LEVELS = (NOVICE, INTERMEDIATE, MASTER)
COMPUTER_DIFFICULTIES = DIFFICULTY_LEVELS
LEVELS = DIFFICULTY_LEVELS
DIFFICULTIES = DIFFICULTY_LEVELS
DIFFICULTY_OPTIONS = DIFFICULTY_LEVELS

# Keep the user's misspelling accepted while storing/displaying the standard name.
DIFFICULTY_ALIASES = {
    "novice": NOVICE,
    "intermidiate": INTERMEDIATE,
    "intermediate": INTERMEDIATE,
    "master": MASTER,
}

PIECE_VALUES = {
    "p": 1,
    "n": 3,
    "b": 3,
    "r": 5,
    "q": 9,
    "k": 0,
}


def normalize_difficulty(difficulty: str) -> str:
    return DIFFICULTY_ALIASES.get(difficulty.casefold(), NOVICE)


def material_score(game: ChessGame, color: str) -> int:
    score = 0
    for row in game.board:
        for piece in row:
            if piece is not None:
                value = PIECE_VALUES[piece.kind]
                score += value * (1 if piece.color == color else -1)
    return score


def move_value(game: ChessGame, move: tuple[tuple[int, int], tuple[int, int]],
               color: str) -> int:
    (from_row, from_col), (to_row, to_col) = move
    captured = game.board[to_row][to_col]
    score = PIECE_VALUES[captured.kind] if captured is not None else 0

    piece = game.board[from_row][from_col]
    if piece is not None and piece.kind == "p" and to_row in (0, 7):
        score += PIECE_VALUES["q"] - PIECE_VALUES["p"]

    trial = copy.deepcopy(game)
    trial.make_move(from_row, from_col, to_row, to_col, "q")
    result = trial.result()
    if result == "Checkmate - Black wins":
        score += 100
    elif result == "Checkmate - White wins":
        score -= 100
    elif trial.is_in_check(color):
        score += 1

    return score


def choose_novice_move(
    game: ChessGame,
    color: str,
) -> Optional[tuple[tuple[int, int], tuple[int, int]]]:
    moves = game.all_legal_moves(color)
    return random.choice(moves) if moves else None


def choose_intermediate_move(
    game: ChessGame,
    color: str,
) -> Optional[tuple[tuple[int, int], tuple[int, int]]]:
    moves = game.all_legal_moves(color)
    if not moves:
        return None

    scored = [(move_value(game, move, color), move) for move in moves]
    best_value = max(value for value, _ in scored)
    if best_value <= 0:
        return random.choice(moves)
    return random.choice([move for value, move in scored if value == best_value])


def choose_master_move(
    game: ChessGame,
    color: str,
) -> Optional[tuple[tuple[int, int], tuple[int, int]]]:
    from master_policy import choose_learned_move

    learned_move = choose_learned_move(game, color)
    if learned_move is not None:
        return learned_move

    moves = game.all_legal_moves(color)
    if not moves:
        return None

    best_move = None
    best_score = float("-inf")
    for move in moves:
        (from_row, from_col), (to_row, to_col) = move
        trial = copy.deepcopy(game)
        trial.make_move(from_row, from_col, to_row, to_col, "q")

        score = move_value(game, move, color)
        score += material_score(trial, color)

        if trial.result() is None:
            replies = trial.all_legal_moves("w" if color == "b" else "b")
            reply_scores = []
            for reply in replies:
                (reply_from_row, reply_from_col), (reply_to_row, reply_to_col) = reply
                reply_trial = copy.deepcopy(trial)
                reply_trial.make_move(
                    reply_from_row,
                    reply_from_col,
                    reply_to_row,
                    reply_to_col,
                    "q",
                )
                reply_scores.append(material_score(reply_trial, color))
            if reply_scores:
                score -= max(reply_scores)

        if score > best_score:
            best_score = score
            best_move = move

    return best_move


def choose_computer_move(
    game: ChessGame,
    color: str,
    difficulty: str,
) -> Optional[tuple[tuple[int, int], tuple[int, int]]]:
    level = normalize_difficulty(difficulty)
    if level == INTERMEDIATE:
        return choose_intermediate_move(game, color)
    if level == MASTER:
        return choose_master_move(game, color)
    return choose_novice_move(game, color)


get_computer_move = choose_computer_move
