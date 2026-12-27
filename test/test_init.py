from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

import bookbot as bb


class TestInit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # Writers can install just the script, outside the book directory.
        self.script = shutil.copy(bb.__file__, tmp.name)
        self.root = Path(tmp.name) / "my_book"
        self.root.mkdir()
        self.config = self.root / "book_config.toml"

    def run_bookbot(self, *args):
        return subprocess.run(
            [sys.executable, self.script, *args],
            cwd=self.root,
            capture_output=True,
        )

    def test_init_creates_a_usable_book_without_chapters(self):
        result = self.run_bookbot("--init")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("book", "chapters", "reports", "research"):
            self.assertEqual(list((self.root / name).iterdir()), [])
        config = self.config.read_text(encoding="utf-8")
        self.assertEqual(tomllib.loads(config), bb.DEFAULT_CONFIG)

        chapter = self.root / "chapters" / "01.txt"
        chapter.write_text("It was raining.", encoding="utf-8")
        result = self.run_bookbot()
        self.assertEqual(result.returncode, 0, result.stderr)
        output = self.root / "book" / "untitled.txt"
        self.assertIn("It was raining.", output.read_text(encoding="utf-8"))

    def test_init_saves_cli_settings_as_toml(self):
        author = "John 'The Duke' Wayne"
        title = 'The "Long" Road \U0001f4da'
        result = self.run_bookbot(
            "--init",
            "-f",
            "config/novel.toml",
            "-a",
            author,
            "-t",
            title,
            "-c",
            "drafts/current",
            "--has_header",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.config.exists())
        self.assertFalse((self.root / "chapters").exists())
        self.assertTrue((self.root / "drafts/current").is_dir())
        with (self.root / "config/novel.toml").open("rb") as f:
            config = tomllib.load(f)
        self.assertEqual(config["author"], author)
        self.assertEqual(config["title"], title)
        self.assertEqual(config["chapter_dir"], "drafts/current")
        self.assertIs(config["has_header"], True)

    def test_init_leaves_existing_config_alone_even_if_invalid(self):
        self.config.write_bytes(b'title = "unfinished')
        result = self.run_bookbot("--init")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"already exists", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertEqual(self.config.read_bytes(), b'title = "unfinished')
        self.assertEqual(list(self.root.iterdir()), [self.config])

    def test_init_reports_a_file_in_place_of_a_directory(self):
        path = self.root / "chapters"
        path.write_bytes(b"My notes")
        result = self.run_bookbot("--init")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"chapters", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertEqual(path.read_bytes(), b"My notes")
        self.assertFalse(self.config.exists())

    def test_init_does_not_build_or_change_existing_files(self):
        (self.root / "chapters").mkdir()
        chapter = self.root / "chapters" / "01.txt"
        sample = self.root / "sample_book_config.toml"
        chapter.write_bytes(b"A draft.")
        sample.write_bytes(b'title = "Example"')
        result = self.run_bookbot("--init")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(chapter.read_bytes(), b"A draft.")
        self.assertEqual(sample.read_bytes(), b'title = "Example"')
        self.assertEqual(list((self.root / "book").iterdir()), [])
