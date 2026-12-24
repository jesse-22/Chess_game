"""Watch a dataset directory and retrain the Master policy when PGNs arrive."""

import argparse
import hashlib
import subprocess
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
TRAIN_SCRIPT = PROJECT_ROOT / "train_master.py"
DEFAULT_DATASET = PROJECT_ROOT / "dataset"
DEFAULT_OUTPUT = PROJECT_ROOT / "models" / "master_policy.pt"
RETRY_SECONDS = 60


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as pgn_file:
        while chunk := pgn_file.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dataset",
        nargs="?",
        type=Path,
        default=DEFAULT_DATASET,
        help="Directory to watch for PGN files (default: ./dataset)",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Polling interval in seconds",
    )
    parser.add_argument(
        "--stable-seconds",
        type=float,
        default=5.0,
        help="Wait this long without file changes before training",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--min-rating", type=int, default=2500)
    parser.add_argument("--validation-fraction", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument(
        "--once",
        action="store_true",
        help="Exit after the first training attempt",
    )
    args = parser.parse_args()

    if args.interval <= 0:
        parser.error("--interval must be greater than 0")
    if args.stable_seconds < 0:
        parser.error("--stable-seconds cannot be negative")

    dataset = args.dataset.resolve()
    dataset.mkdir(parents=True, exist_ok=True)
    output = args.output.resolve()
    print(f"Watching {dataset} for PGN files. Press Ctrl+C to stop.", flush=True)

    observed: dict[Path, tuple[tuple[int, int], float]] = {}
    processed: dict[Path, tuple[int, int]] = {}
    file_digests: dict[Path, tuple[tuple[int, int], str]] = {}
    trained_digests: set[str] = set()
    announced_duplicates: set[tuple[Path, tuple[int, int]]] = set()
    failed_snapshot: tuple[tuple[str, tuple[int, int], str], ...] | None = None
    retry_at = 0.0

    try:
        while True:
            now = time.monotonic()
            files = sorted(
                (
                    path
                    for path in dataset.rglob("*")
                    if path.is_file() and path.suffix.lower() == ".pgn"
                ),
                key=lambda path: str(path).lower(),
            )
            signatures = {
                path: (path.stat().st_size, path.stat().st_mtime_ns)
                for path in files
            }
            observed = {
                path: state for path, state in observed.items() if path in signatures
            }
            file_digests = {
                path: item for path, item in file_digests.items() if path in signatures
            }
            processed = {
                path: signature
                for path, signature in processed.items()
                if path in signatures
            }

            stable = True
            for path, signature in signatures.items():
                previous = observed.get(path)
                if previous is None or previous[0] != signature:
                    observed[path] = (signature, now)
                    stable = False
                elif now - previous[1] < args.stable_seconds:
                    stable = False

            if stable:
                for path, signature in signatures.items():
                    cached_digest = file_digests.get(path)
                    if cached_digest is not None and cached_digest[0] == signature:
                        continue
                    digest = sha256_file(path)
                    current_signature = (path.stat().st_size, path.stat().st_mtime_ns)
                    if current_signature != signature:
                        observed[path] = (current_signature, time.monotonic())
                        stable = False
                        break
                    file_digests[path] = (signature, digest)

            if stable:
                files_by_digest: dict[str, list[Path]] = {}
                for path in files:
                    digest = file_digests[path][1]
                    files_by_digest.setdefault(digest, []).append(path)

                training_files: list[Path] = []
                training_digests: dict[Path, str] = {}
                for digest, matching_files in files_by_digest.items():
                    if digest in trained_digests:
                        for path in matching_files:
                            if processed.get(path) == signatures[path]:
                                continue
                            duplicate_key = (path, signatures[path])
                            if duplicate_key not in announced_duplicates:
                                print(
                                    f"Skipping already-trained duplicate PGN: {path}",
                                    flush=True,
                                )
                                announced_duplicates.add(duplicate_key)
                        processed.update(
                            {
                                path: signatures[path]
                                for path in matching_files
                            }
                        )
                    else:
                        training_file = matching_files[0]
                        training_files.append(training_file)
                        training_digests[training_file] = digest
                        for duplicate in matching_files[1:]:
                            duplicate_key = (duplicate, signatures[duplicate])
                            if duplicate_key not in announced_duplicates:
                                print(
                                    f"Skipping duplicate PGN: {duplicate}",
                                    flush=True,
                                )
                                announced_duplicates.add(duplicate_key)

                needs_training = any(
                    processed.get(path) != signatures[path]
                    for path in training_files
                )
                snapshot = tuple(
                    (
                        str(path),
                        signatures[path],
                        file_digests[path][1],
                    )
                    for path in training_files
                )
            else:
                training_files = []
                training_digests = {}
                needs_training = False
                snapshot = ()

            if stable and needs_training:
                if snapshot != failed_snapshot:
                    retry_at = 0.0
                if now >= retry_at:
                    command = [
                        sys.executable,
                        str(TRAIN_SCRIPT),
                        *(str(path) for path in training_files),
                        "--output",
                        str(output),
                        "--epochs",
                        str(args.epochs),
                        "--batch-size",
                        str(args.batch_size),
                        "--min-rating",
                        str(args.min_rating),
                        "--validation-fraction",
                        str(args.validation_fraction),
                        "--seed",
                        str(args.seed),
                        "--patience",
                        str(args.patience),
                    ]
                    if output.is_file():
                        command.append("--resume")

                    print(
                        f"Training with {len(training_files)} unique PGN file(s)...",
                        flush=True,
                    )
                    result = subprocess.run(command, check=False)
                    if result.returncode == 0:
                        processed.update(signatures)
                        trained_digests.update(training_digests.values())
                        failed_snapshot = None
                        print("Training finished successfully.", flush=True)
                        if args.once:
                            return
                    else:
                        if args.once:
                            print(
                                f"Training failed with exit code {result.returncode}.",
                                file=sys.stderr,
                                flush=True,
                            )
                            return
                        failed_snapshot = snapshot
                        retry_at = time.monotonic() + RETRY_SECONDS
                        print(
                            f"Training failed with exit code {result.returncode}; "
                            f"retrying in {RETRY_SECONDS} seconds.",
                            file=sys.stderr,
                            flush=True,
                        )

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped watching.", flush=True)


if __name__ == "__main__":
    main()
