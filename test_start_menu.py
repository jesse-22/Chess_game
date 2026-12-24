import unittest

from start_menu import validation_accuracy_from_output


class StartMenuTrainingResultTests(unittest.TestCase):
    def test_extracts_best_checkpoint_validation_accuracy(self) -> None:
        output = "Best checkpoint validation top-1 accuracy: 72.35%"
        self.assertEqual(validation_accuracy_from_output(output), "72.35%")

    def test_returns_none_when_accuracy_is_missing(self) -> None:
        self.assertIsNone(validation_accuracy_from_output("Training completed."))


if __name__ == "__main__":
    unittest.main()
