"""PyTorch policy model used to imitate moves from high-rated PGN games."""

from pathlib import Path
from typing import Optional

import torch
from torch import nn
from torch.nn import functional as F

from moves import ChessGame


INPUT_PLANES = 18
MODEL_PATH = Path(__file__).resolve().parent / "models" / "master_policy.pt"
PIECE_CODES = {"p": 1, "n": 2, "b": 3, "r": 4, "q": 5, "k": 6}
STATE_SIZE = 67


class ResidualBlock(nn.Module):
    def __init__(self, channels: int) -> None:
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.norm1 = nn.BatchNorm2d(channels)
        self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1)
        self.norm2 = nn.BatchNorm2d(channels)

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        residual = F.relu(self.norm1(self.conv1(inputs)))
        residual = self.norm2(self.conv2(residual))
        return F.relu(inputs + residual)


class MasterPolicyNet(nn.Module):
    def __init__(self, channels: int = 64, residual_blocks: int = 3) -> None:
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv2d(INPUT_PLANES, channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(channels),
            nn.ReLU(),
        )
        self.blocks = nn.Sequential(
            *(ResidualBlock(channels) for _ in range(residual_blocks))
        )
        self.policy_head = nn.Conv2d(channels, 64, kernel_size=1)

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        features = self.blocks(self.stem(inputs))
        logits = self.policy_head(features).permute(0, 2, 3, 1)
        return logits.reshape(inputs.shape[0], 64 * 64)


def _encoded_game_state(game: ChessGame) -> bytes:
    squares = bytearray(64)
    for row in range(8):
        for col in range(8):
            piece = game.board[row][col]
            if piece is not None:
                square = (7 - row) * 8 + col
                squares[square] = PIECE_CODES[piece.kind] + (
                    6 if piece.color == "b" else 0
                )

    turn = 1 if game.turn == "w" else 0
    rights = (
        int(game.castling_rights["w"]["K"])
        | (int(game.castling_rights["w"]["Q"]) << 1)
        | (int(game.castling_rights["b"]["K"]) << 2)
        | (int(game.castling_rights["b"]["Q"]) << 3)
    )
    en_passant = 64
    if game.en_passant is not None:
        row, col = game.en_passant
        en_passant = (7 - row) * 8 + col
    return bytes(squares) + bytes((turn, rights, en_passant))


def _features_from_encoded(states: torch.Tensor) -> torch.Tensor:
    squares = states[:, :64].long()
    pieces = F.one_hot(squares, num_classes=13)[:, :, 1:]
    pieces = pieces.permute(0, 2, 1).reshape(-1, 12, 8, 8).float()

    turn = states[:, 64].float().view(-1, 1, 1, 1).expand(-1, 1, 8, 8)
    rights_bits = states[:, 65].long()
    rights = torch.stack(
        [((rights_bits >> bit) & 1) for bit in range(4)],
        dim=1,
    ).float().view(-1, 4, 1, 1).expand(-1, 4, 8, 8)

    en_passant = F.one_hot(states[:, 66].long(), num_classes=65)
    en_passant = en_passant[:, :64].reshape(-1, 1, 8, 8).float()
    return torch.cat((pieces, turn, rights, en_passant), dim=1)


def encode_game(game: ChessGame, device: torch.device) -> torch.Tensor:
    encoded = torch.tensor(
        list(_encoded_game_state(game)),
        dtype=torch.uint8,
        device=device,
    ).view(1, STATE_SIZE)
    return _features_from_encoded(encoded)


def move_policy_index(
    move: tuple[tuple[int, int], tuple[int, int]],
) -> int:
    (from_row, from_col), (to_row, to_col) = move
    from_square = (7 - from_row) * 8 + from_col
    to_square = (7 - to_row) * 8 + to_col
    return from_square * 64 + to_square


_cached_model_path: Optional[Path] = None
_cached_model: Optional[MasterPolicyNet] = None


def _load_model() -> Optional[MasterPolicyNet]:
    global _cached_model_path, _cached_model
    if not MODEL_PATH.is_file():
        return None
    if _cached_model is None or _cached_model_path != MODEL_PATH:
        checkpoint = torch.load(
            MODEL_PATH,
            map_location="cpu",
            weights_only=True,
        )
        model = MasterPolicyNet()
        model.load_state_dict(checkpoint["model_state_dict"])
        model.eval()
        _cached_model_path = MODEL_PATH
        _cached_model = model
    return _cached_model


def choose_learned_move(
    game: ChessGame,
    color: str,
) -> Optional[tuple[tuple[int, int], tuple[int, int]]]:
    model = _load_model()
    if model is None:
        return None

    moves = game.all_legal_moves(color)
    if not moves:
        return None

    with torch.inference_mode():
        logits = model(encode_game(game, torch.device("cpu")))[0]
        return max(moves, key=lambda move: logits[move_policy_index(move)].item())
