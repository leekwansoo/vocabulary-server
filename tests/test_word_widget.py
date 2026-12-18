import json
import subprocess
import sys
import unittest
from unittest.mock import MagicMock, mock_open, patch

from streamlit_word_widget import create_word_widget
from word_widget import parse_expressions


class WordWidgetTests(unittest.TestCase):
    def test_widget_logic_imports_without_site_packages(self):
        subprocess.run(
            [sys.executable, "-S", "-c", "import word_widget"],
            check=True,
            capture_output=True,
            text=True,
        )

    def test_parse_expressions_handles_commas_newlines_and_empty_items(self):
        self.assertEqual(parse_expressions(" one, \n two,, three \n"), ["one", "two", "three"])

    def test_expression_editor_saves_only_first_five(self):
        entry = {"word": "test", "category": "general", "expressions": []}
        source = json.dumps({"general": [entry]})
        file_mock = mock_open(read_data=source)
        ui = MagicMock()
        ui.session_state = {}
        ui.text_area.return_value = "one, two, three\nfour, five, six"
        ui.button.return_value = True

        with patch("streamlit_word_widget.st", ui), \
             patch("streamlit_word_widget.os.path.exists", return_value=True), \
             patch("streamlit_word_widget.open", file_mock):
            create_word_widget(entry, current_level=1)

        written = "".join(call.args[0] for call in file_mock().write.call_args_list)
        self.assertEqual(
            json.loads(written)["general"][0]["expressions"],
            ["one", "two", "three", "four", "five"],
        )
        ui.warning.assert_called_once()
        ui.success.assert_called_once()
        ui.rerun.assert_called_once()

    def test_read_only_widget_does_not_show_editor(self):
        ui = MagicMock()
        with patch("streamlit_word_widget.st", ui):
            create_word_widget({"word": "test", "expressions": ["example"]}, current_level="learned")
        ui.text_area.assert_not_called()
        self.assertTrue(any("example" in call.args[0] for call in ui.markdown.call_args_list))


if __name__ == "__main__":
    unittest.main()
