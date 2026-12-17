import base64
import json
import tempfile
import unittest
from pathlib import Path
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

    def test_add_word_page_is_served(self):
        response = self.client.get("/add_word")
        self.assertEqual(response.status_code, 200)
        self.assertIn('id="word-form"', response.text)

    def test_add_and_edit_word_with_upload(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "media").mkdir()
            level_file = root / "level2.json"
            level_file.write_text('{"general": []}', encoding="utf-8")
            payload = {
                "word": "Example", "meaning": "Meaning", "category": "science",
                "difficulty": 2, "expressions": [" first ", "", "second"],
                "phrase": "A phrase", "media": "media/example.jpg",
                "upload": {"name": "example.jpg", "content": base64.b64encode(b"image").decode()},
            }
            with patch("main.PROJECT_ROOT", root):
                response = self.client.post("/add_word", json=payload)
                self.assertEqual(response.status_code, 200)
                data = json.loads(level_file.read_text(encoding="utf-8"))
                self.assertEqual(data["science"][0]["expressions"], ["first", "second"])
                self.assertEqual((root / "media" / "example.jpg").read_bytes(), b"image")

                payload.update(meaning="Updated", category="general", difficulty=1, original_level=2, upload=None)
                response = self.client.post("/add_word", json=payload)
                self.assertEqual(response.status_code, 200)
                data = json.loads(level_file.read_text(encoding="utf-8"))
                self.assertEqual(data["science"][0]["meaning"], "Updated")
                self.assertEqual(data["general"], [])

    def test_invalid_upload_and_missing_edit_do_not_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "media").mkdir()
            level_file = root / "level1.json"
            original = '{"general": []}'
            level_file.write_text(original, encoding="utf-8")
            with patch("main.PROJECT_ROOT", root):
                payload = {"word": "missing", "meaning": "", "original_level": 1}
                self.assertEqual(self.client.post("/add_word", json=payload).status_code, 404)
                payload.pop("original_level")
                payload["upload"] = {"name": "../bad.jpg", "content": "aW1hZ2U="}
                self.assertEqual(self.client.post("/add_word", json=payload).status_code, 400)
                payload["upload"] = {"name": "bad.jpg", "content": "not-base64!"}
                self.assertEqual(self.client.post("/add_word", json=payload).status_code, 400)
            self.assertEqual(level_file.read_text(encoding="utf-8"), original)
