# Training script for the Master-level chess move policy.
# This script collects training data from PGN files and trains the Master-level move policy neural network.

"""Train the Master-level move policy from rated standard PGN games."""

import argparse
from hashlib import sha256
import random
import sys
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

_project_root = Path(__file__).resolve().parent
_original_sys_path = sys.path
# The app's local chess.py shadows python-chess during this training script.
sys.path = [
    entry
    for entry in sys.path
    if Path(entry or ".").resolve() != _project_root
]
try:
    import chess
    import chess.pgn
finally:
    sys.path = _original_sys_path

from master_policy import (
    MODEL_PATH,
    STATE_SIZE,
    MasterPolicyNet,
    _features_from_encoded,
)

# Dataset class for training the Master-level move policy neural network.
class PolicyDataset(Dataset[tuple[torch.Tensor, torch.Tensor]]):
    def __init__(self, states: bytearray, labels: bytearray) -> None:
        if not states:
            raise ValueError("The PGN contains no eligible moves for training.")
        self.states_buffer = states
        self.labels_buffer = labels
        self.states = torch.frombuffer(states, dtype=torch.uint8).view(-1, STATE_SIZE)
        self.labels = torch.frombuffer(labels, dtype=torch.int16).long()

    def __len__(self) -> int:
        return self.labels.shape[0]

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        return self.states[index], self.labels[index]

# Encodes the current board state into a compact byte representation for the neural network input.
def encode_board(board: chess.Board) -> bytes:
    squares = bytearray(64)
    for square, piece in board.piece_map().items():
        code = piece.piece_type + (6 if piece.color == chess.BLACK else 0)
        squares[square] = code

    turn = int(board.turn == chess.WHITE)
    rights = (
        int(board.has_kingside_castling_rights(chess.WHITE))
        | (int(board.has_queenside_castling_rights(chess.WHITE)) << 1)
        | (int(board.has_kingside_castling_rights(chess.BLACK)) << 2)
        | (int(board.has_queenside_castling_rights(chess.BLACK)) << 3)
    )
    en_passant = board.ep_square if board.ep_square is not None else 64
    return bytes(squares) + bytes((turn, rights, en_passant))

# Collects games from the given PGN files, encodes the board states and moves, and splits them into training and validation datasets.
def collect_games(
    pgn_paths: list[Path],
    min_rating: int,
    validation_fraction: float,
    seed: int,
) -> tuple[PolicyDataset, PolicyDataset, int, int, int]:
    training_states = bytearray()
    training_labels = bytearray()
    validation_states = bytearray()
    validation_labels = bytearray()
    eligible_games = 0
    skipped_games = 0
    duplicate_games = 0
    rng = random.Random(seed)
    seen_games: set[bytes] = set()

    for pgn_path in pgn_paths:
        with pgn_path.open(encoding="utf-8", errors="replace") as pgn_file:
            while game := chess.pgn.read_game(pgn_file):
                if game.errors:
                    skipped_games += 1
                    continue
                if game.headers.get("Variant", "Standard") != "Standard":
                    continue

                try:
                    white_rating = int(game.headers["WhiteElo"])
                    black_rating = int(game.headers["BlackElo"])
                except (KeyError, ValueError):
                    continue
                if min(white_rating, black_rating) < min_rating:
                    continue

                board = game.board()
                moves = list(game.mainline_moves())
                fingerprint = sha256(
                    (board.fen() + "|" + " ".join(move.uci() for move in moves)).encode()
                ).digest()
                if fingerprint in seen_games:
                    duplicate_games += 1
                    continue
                seen_games.add(fingerprint)

                is_validation = rng.random() < validation_fraction
                states = validation_states if is_validation else training_states
                labels = validation_labels if is_validation else training_labels
                for move in moves:
                    states.extend(encode_board(board))
                    policy_index = move.from_square * 64 + move.to_square
                    labels.extend(policy_index.to_bytes(2, byteorder="little"))
                    board.push(move)
                if moves:
                    eligible_games += 1

    training = PolicyDataset(training_states, training_labels)
    validation = PolicyDataset(validation_states, validation_labels)
    return training, validation, eligible_games, skipped_games, duplicate_games

# Train the Master-level move policy neural network using collected PGN games.
def train(
    pgn_paths: list[Path],
    output_path: Path,
    epochs: int,
    batch_size: int,
    min_rating: int,
    validation_fraction: float,
    seed: int,
    patience: int,
    resume: bool,
) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    (
        training,
        validation,
        eligible_games,
        skipped_games,
        duplicate_games,
    ) = collect_games(
        pgn_paths,
        min_rating,
        validation_fraction,
        seed,
    )
    device = torch.device(
        "mps"
        if torch.backends.mps.is_available()
        else "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )
    print(
        f"Loaded {eligible_games} rated games "
        f"({len(training)} training moves, {len(validation)} validation moves); "
        f"skipped {skipped_games} malformed games and "
        f"{duplicate_games} duplicate games. Device: {device}"
    )
    print("PGN sources: " + ", ".join(str(path) for path in pgn_paths))

    train_loader = DataLoader(
        training,
        batch_size=batch_size,
        shuffle=True,
    )
    validation_loader = DataLoader(validation, batch_size=batch_size)
    model = MasterPolicyNet().to(device)
    learning_rate = 0.0003 if resume else 0.001
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer,
        mode="min",
        factor=0.5,
        patience=2,
        min_lr=0.00001,
    )
    loss_function = nn.CrossEntropyLoss()

    completed_epochs = 0
    best_validation_loss = float("inf")
    best_validation_accuracy = 0.0
    if resume:
        if not output_path.is_file():
            raise FileNotFoundError(f"Cannot resume; model checkpoint not found: {output_path}")
        checkpoint = torch.load(
            output_path,
            map_location="cpu",
            weights_only=True,
        )
        if checkpoint.get("min_rating") != min_rating:
            raise ValueError("Cannot resume with a different minimum player rating.")
        previous_games = checkpoint.get("training_games", 0)
        if previous_games != eligible_games:
            print(
                f"Continuing from a checkpoint trained on {previous_games} games "
                f"with the current {eligible_games}-game dataset."
            )
        model.load_state_dict(checkpoint["model_state_dict"])
        completed_epochs = checkpoint.get("epochs", 0)

    def evaluate() -> tuple[float, float]:
        model.eval()
        total_loss = 0.0
        correct = 0
        total_samples = 0
        with torch.inference_mode():
            for states, labels in validation_loader:
                states = states.to(device)
                labels = labels.to(device)
                logits = model(_features_from_encoded(states))
                total_loss += loss_function(logits, labels).item() * labels.shape[0]
                correct += (logits.argmax(dim=1) == labels).sum().item()
                total_samples += labels.shape[0]
        return total_loss / total_samples, correct / total_samples

    if resume:
        best_validation_loss, best_validation_accuracy = evaluate()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    epochs_without_improvement = 0
    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        total_samples = 0
        for states, labels in train_loader:
            states = states.to(device)
            labels = labels.to(device)
            features = _features_from_encoded(states)
            optimizer.zero_grad(set_to_none=True)
            loss = loss_function(model(features), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * labels.shape[0]
            total_samples += labels.shape[0]

        average_loss = total_loss / total_samples
        validation_loss, accuracy = evaluate()
        scheduler.step(validation_loss)
        current_epoch = completed_epochs + epoch + 1
        print(
            f"Epoch {current_epoch} "
            f"(run {epoch + 1}/{epochs}): "
            f"training loss {average_loss:.4f}, "
            f"validation loss {validation_loss:.4f}, "
            f"validation top-1 accuracy {accuracy:.2%}, "
            f"learning rate {optimizer.param_groups[0]['lr']:.6f}"
        )

        if validation_loss < best_validation_loss:
            best_validation_loss = validation_loss
            best_validation_accuracy = accuracy
            epochs_without_improvement = 0
            torch.save(
                {
                    "model_state_dict": {
                        name: value.detach().cpu()
                        for name, value in model.state_dict().items()
                    },
                    "min_rating": min_rating,
                    "training_games": eligible_games,
                    "training_samples": len(training),
                    "validation_samples": len(validation),
                    "epochs": current_epoch,
                    "validation_loss": validation_loss,
                    "validation_accuracy": accuracy,
                },
                output_path,
            )
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= patience:
                print(f"Early stopping after {patience} epochs without improvement.")
                break

    print(
        f"Saved best checkpoint to {output_path} "
        f"(validation loss {best_validation_loss:.4f})"
    )
    print(
        "Best checkpoint validation top-1 accuracy: "
        f"{best_validation_accuracy:.2%}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pgn",
        type=Path,
        nargs="+",
        help="One or more standard PGN files",
    )
    parser.add_argument("--output", type=Path, default=MODEL_PATH)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--min-rating", type=int, default=2500)
    parser.add_argument("--validation-fraction", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Continue training from the existing output checkpoint",
    )
    args = parser.parse_args()

    missing_pgns = [path for path in args.pgn if not path.is_file()]
    if missing_pgns:
        parser.error("PGN file(s) do not exist: " + ", ".join(map(str, missing_pgns)))
    if args.epochs < 1:
        parser.error("--epochs must be at least 1")
    if args.batch_size < 1:
        parser.error("--batch-size must be at least 1")
    if args.patience < 1:
        parser.error("--patience must be at least 1")
    if not 0 < args.validation_fraction < 1:
        parser.error("--validation-fraction must be between 0 and 1")

    train(
        args.pgn,
        args.output,
        args.epochs,
        args.batch_size,
        args.min_rating,
        args.validation_fraction,
        args.seed,
        args.patience,
        args.resume,
    )


if __name__ == "__main__":
    main()
