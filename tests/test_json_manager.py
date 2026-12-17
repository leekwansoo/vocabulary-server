import os
import unittest
from unittest.mock import mock_open, patch

from utils.json_manager import load_vocabulary_with_expressions


class LoadVocabularyTests(unittest.TestCase):
    def test_numeric_levels_accept_integers_and_strings(self):
        data = '{"general": [{"word": "example"}]}'
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for level in (1, 2, 3):
            for value in (level, str(level)):
                with self.subTest(value=value):
                    with patch("utils.json_manager.os.path.exists", return_value=True):
                        with patch("builtins.open", mock_open(read_data=data)) as file:
                            words = load_vocabulary_with_expressions(value)
                    file.assert_called_once_with(
                        os.path.join(root, f"level{level}.json"),
                        "r",
                        encoding="utf-8",
                    )
                    self.assertEqual(words, [{"word": "example", "category": "general"}])

    def test_special_levels_use_existing_loaders(self):
        for level in ("learned", "mailed"):
            with self.subTest(level=level):
                with patch(f"utils.json_manager.load_{level}_words", return_value=[level]):
                    self.assertEqual(load_vocabulary_with_expressions(level), [level])

    def test_invalid_level_is_reported(self):
        with patch("builtins.print") as output:
            self.assertEqual(load_vocabulary_with_expressions("4"), [])
        output.assert_any_call("Invalid vocabulary level: 4")
