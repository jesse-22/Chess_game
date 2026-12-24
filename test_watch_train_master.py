import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import watch_train_master


class WatchTrainMasterTests(unittest.TestCase):
    def test_trains_on_stable_pgns_and_resumes_existing_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            dataset = Path(temporary_directory) / "dataset"
            nested_folder = dataset / "subfolder"
            nested_folder.mkdir(parents=True)
            pgn = nested_folder / "new_games.PGN"
            pgn.write_text("[Event \"Test\"]\n", encoding="utf-8")
            duplicate = dataset / "z_duplicate.pgn"
            duplicate.write_text(pgn.read_text(encoding="utf-8"), encoding="utf-8")
            output = Path(temporary_directory) / "master_policy.pt"
            output.touch()

            with (
                patch.object(watch_train_master, "DEFAULT_OUTPUT", output),
                patch.object(watch_train_master, "TRAIN_SCRIPT", Path("train_master.py")),
                patch.object(
                    watch_train_master.sys,
                    "argv",
                    [
                        "watch_train_master.py",
                        str(dataset),
                        "--stable-seconds",
                        "1",
                        "--once",
                    ],
                ),
                patch.object(watch_train_master.time, "monotonic", side_effect=[0, 2]),
                patch.object(
                    watch_train_master.time,
                    "sleep",
                    side_effect=[None],
                ),
                patch.object(
                    watch_train_master.subprocess,
                    "run",
                    return_value=SimpleNamespace(returncode=0),
                ) as run,
            ):
                watch_train_master.main()

            command = run.call_args.args[0]
            self.assertIn(str(pgn.resolve()), command)
            self.assertNotIn(str(duplicate.resolve()), command)
            self.assertIn("--resume", command)

    def test_skips_duplicate_pgn_added_after_training(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            dataset = Path(temporary_directory) / "dataset"
            dataset.mkdir()
            pgn = dataset / "original.pgn"
            pgn.write_text("[Event \"Test\"]\n", encoding="utf-8")
            duplicate = dataset / "duplicate.pgn"

            sleep_count = 0

            def advance_watcher(_: float) -> None:
                nonlocal sleep_count
                sleep_count += 1
                if sleep_count == 2:
                    duplicate.write_text(pgn.read_text(encoding="utf-8"), encoding="utf-8")
                elif sleep_count == 4:
                    raise KeyboardInterrupt

            with (
                patch.object(watch_train_master, "TRAIN_SCRIPT", Path("train_master.py")),
                patch.object(
                    watch_train_master.sys,
                    "argv",
                    ["watch_train_master.py", str(dataset), "--stable-seconds", "1"],
                ),
                patch.object(
                    watch_train_master.time,
                    "monotonic",
                    side_effect=[0, 2, 4, 6],
                ),
                patch.object(watch_train_master.time, "sleep", side_effect=advance_watcher),
                patch.object(
                    watch_train_master.subprocess,
                    "run",
                    return_value=SimpleNamespace(returncode=0),
                ) as run,
            ):
                watch_train_master.main()

            self.assertEqual(run.call_count, 1)


if __name__ == "__main__":
    unittest.main()
