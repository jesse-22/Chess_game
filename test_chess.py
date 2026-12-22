import unittest

import torch

from chess import ChessGame, Piece
from computer_logic import choose_random_move
from computer_difficulty import (
    DIFFICULTY_LEVELS,
    choose_computer_move,
    normalize_difficulty,
)
from tutorial import TUTORIAL_DEMOS
from board import PIECE_COLORS, SOLID_PIECE_SYMBOLS
from master_policy import MODEL_PATH, choose_learned_move, encode_game, move_policy_index


class ChessGameTests(unittest.TestCase):
    def test_pieces_use_solid_symbols_and_player_colors(self):
        self.assertEqual(PIECE_COLORS["w"], "#ffffff")
        self.assertEqual(PIECE_COLORS["b"], "#000000")
        for symbol in SOLID_PIECE_SYMBOLS.values():
            self.assertIn(symbol, ("\u265a", "\u265b", "\u265c", "\u265d", "\u265e", "\u265f"))

    def test_initial_position_has_twenty_legal_moves(self):
        game = ChessGame()
        self.assertEqual(len(game.all_legal_moves("w")), 20)

    def test_pawn_can_move_two_squares_from_start(self):
        game = ChessGame()
        moves = game.legal_moves(6, 4)
        self.assertIn((4, 4), moves)
        self.assertIn((5, 4), moves)

    def test_castling_is_available_for_white(self):
        game = ChessGame()
        game.board[7][5] = None
        game.board[7][6] = None
        moves = game.legal_moves(7, 4)
        self.assertIn((7, 6), moves)

    def test_castling_cannot_cross_attacked_square(self):
        game = ChessGame()
        game.board[7][5] = None
        game.board[7][6] = None
        game.board[1][5] = None
        game.board[6][5] = None
        game.board[0][5] = Piece("b", "r")
        self.assertIn((7, 6), game.pseudo_legal_moves(7, 4))
        self.assertNotIn((7, 6), game.legal_moves(7, 4))

    def test_en_passant_capture_is_available(self):
        game = ChessGame()
        game.board[6][4] = None
        game.board[4][4] = game.board[1][4]
        game.board[1][4] = None
        game.board[3][3] = None
        game.board[3][3] = Piece("w", "p")
        game.en_passant = (2, 4)
        game.turn = "w"
        self.assertIn((2, 4), game.legal_moves(3, 3))

    def test_checkmate_is_reported(self):
        game = ChessGame()
        game.board = [[None for _ in range(8)] for _ in range(8)]
        game.board[7][7] = Piece("w", "k")
        game.board[6][5] = Piece("b", "k")
        game.board[6][6] = Piece("b", "q")
        game.turn = "w"
        self.assertEqual(game.result(), "Checkmate - Black wins")

    def test_white_pawn_attacks_diagonal_square(self):
        game = ChessGame()
        game.board[6][4] = None
        game.board[5][4] = Piece("w", "p")
        self.assertTrue(game.is_square_attacked(4, 3, "w"))
        self.assertTrue(game.is_square_attacked(4, 5, "w"))

    def test_piece_move_helpers_are_distinct(self):
        game = ChessGame()
        self.assertIn((4, 4), game.pawn_moves(6, 4))
        game.board[7][6] = Piece("w", "n")
        self.assertIn((5, 5), game.knight_moves(7, 6))
        game.board[7][6] = Piece("w", "b")
        game.board[6][5] = None
        self.assertIn((6, 5), game.bishop_moves(7, 6))
        game.board[7][7] = Piece("w", "r")
        game.board[6][7] = None
        self.assertIn((6, 7), game.rook_moves(7, 7))
        game.board[7][7] = Piece("w", "q")
        game.board[6][6] = None
        self.assertIn((6, 6), game.queen_moves(7, 7))
        game.board[6][4] = None
        self.assertIn((6, 4), game.king_moves(7, 4))

    def test_tutorial_paths_use_pseudo_legal_piece_moves(self):
        for demo in TUTORIAL_DEMOS:
            with self.subTest(piece=demo.name):
                game = ChessGame()
                game.board = [[None for _ in range(8)] for _ in range(8)]
                occupied = {demo.start}
                self.assertTrue(demo.other_pieces)
                for other_piece in demo.other_pieces:
                    self.assertNotIn(other_piece.position, occupied)
                    occupied.add(other_piece.position)
                    row, col = other_piece.position
                    game.board[row][col] = Piece(
                        other_piece.color,
                        other_piece.kind,
                    )
                game.board[demo.start[0]][demo.start[1]] = Piece("w", demo.kind)
                position = demo.start

                for destination in demo.path:
                    self.assertIn(
                        destination,
                        game.pseudo_legal_moves(*position),
                    )
                    game.board[destination[0]][destination[1]] = (
                        game.board[position[0]][position[1]]
                    )
                    game.board[position[0]][position[1]] = None
                    position = destination

    def test_computer_move_selection_is_legal(self):
        game = ChessGame()
        move = choose_random_move(game, "b")
        self.assertIsNotNone(move)
        (from_row, from_col), (to_row, to_col) = move
        game.turn = "b"
        self.assertIn((to_row, to_col), game.legal_moves(from_row, from_col))

    def test_computer_difficulty_levels(self):
        self.assertEqual(
            DIFFICULTY_LEVELS,
            ("novice", "intermediate", "master"),
        )
        self.assertEqual(normalize_difficulty("intermidiate"), "intermediate")

    def test_computer_move_respects_difficulty(self):
        game = ChessGame()
        for difficulty in DIFFICULTY_LEVELS:
            game.turn = "b"
            move = choose_computer_move(game, "b", difficulty)
            self.assertIsNotNone(move)
            (from_row, from_col), (to_row, to_col) = move
            self.assertIn((to_row, to_col), game.legal_moves(from_row, from_col))

    def test_master_policy_encodes_positions_and_move_indexes(self):
        game = ChessGame()
        features = encode_game(game, torch.device("cpu"))
        self.assertEqual(tuple(features.shape), (1, 18, 8, 8))
        self.assertEqual(move_policy_index(((6, 4), (4, 4))), 12 * 64 + 28)

    def test_trained_master_policy_returns_a_legal_move(self):
        self.assertTrue(MODEL_PATH.is_file())
        game = ChessGame()
        game.turn = "b"
        move = choose_learned_move(game, "b")
        self.assertIsNotNone(move)
        self.assertIn(move, game.all_legal_moves("b"))


if __name__ == "__main__":
    unittest.main()
