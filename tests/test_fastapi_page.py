import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import PROJECT_ROOT, app


class FastApiPageTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_root_serves_browsing_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn('id="search"', response.text)

    def test_numeric_levels_use_vocabulary_loader(self):
        with patch("main.load_vocabulary_with_expressions", return_value=[{"word": "test"}]) as load:
            response = self.client.get("/get_all_words/1")
        self.assertEqual(response.json(), {"words": [{"word": "test"}]})
        load.assert_called_once_with("1")

    def test_special_levels_use_project_root_files(self):
        for level in ("learned", "mailed"):
            with self.subTest(level=level):
                with patch(f"main.load_{level}_words", return_value=[{"word": level}]) as load:
                    response = self.client.get(f"/get_all_words/{level}")
                self.assertEqual(response.json(), {"words": [{"word": level}]})
                load.assert_called_once_with(str(PROJECT_ROOT / f"{level}.json"))

    def test_invalid_level_is_rejected(self):
        self.assertEqual(self.client.get("/get_all_words/invalid").status_code, 422)

    def test_health_remains_available(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
