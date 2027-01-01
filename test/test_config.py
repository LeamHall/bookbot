# name    :  test/test_config.py
# version :  0.0.1
# date    :  20230928
# author  :  Leam Hall
# desc    :  Unittests for bookbot


import os.path
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import bookbot as bb


class TestConfig(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.config_file = os.path.join(self.test_dir.name, "book_config.toml")
        with open(self.config_file, "w") as f:
            f.write("title = 'Agent'\n")
            f.write("author = 'Leam Hall'\n")

    def tearDown(self):
        self.test_dir.cleanup()

    def test_default_config(self):
        config = bb.read_config()
        self.assertEqual(config["author"], "")
        self.assertEqual(config["book_dir"], "book")
        self.assertEqual(config["reports_dir"], "reports")
        self.assertEqual(config["chapter_dir"], "chapters")
        self.assertEqual(config["title"], "")
        self.assertNotIn("stuff", config.keys())

    def test_read_config(self):
        _args = bb.parse_args(args=["-f", self.config_file])
        config = bb.read_config(_args)
        self.assertEqual(config["author"], "Leam Hall")
        self.assertEqual(config["book_dir"], "book")
        self.assertEqual(config["reports_dir"], "reports")
        self.assertEqual(config["chapter_dir"], "chapters")
        self.assertEqual(config["title"], "Agent")

    def test_setup_dirs_no_config(self):
        with self.assertRaises(TypeError):
            bb.setup_dirs()

    def test_setup_dirs_no_root_dir(self):
        _args = bb.parse_args(
            args=[
                "-f",
                self.config_file,
                "-b",
                "book",
                "-c",
                "chapters",
                "-r",
                "reports",
            ]
        )
        test_config = bb.read_config(_args)
        bb.setup_dirs(conf=test_config)
        dirs = ["book", "reports", "chapters"]
        for d in dirs:
            self.assertTrue(os.path.exists(d))
        for d in dirs:
            os.rmdir(d)

    def test_setup_dirs_pass(self):
        _args = bb.parse_args(
            args=[
                "-f",
                self.config_file,
                "-b",
                "book",
                "-c",
                "chapters",
                "-r",
                "reports",
            ]
        )
        test_config = bb.read_config(_args)
        bb.setup_dirs(conf=test_config, root_dir=self.test_dir.name)
        dirs = ["book", "reports", "chapters"]
        for d in dirs:
            test_dir = os.path.join(self.test_dir.name, d)
            self.assertTrue(os.path.exists(test_dir))

    def test_parse_args(self):
        _args = bb.parse_args(
            args=[
                "-f",
                self.config_file,
                "-b",
                "book",
                "-c",
                "chapters",
                "-r",
                "reports",
            ]
        )
        self.assertEqual(_args["file"], self.config_file)
        self.assertEqual(_args["author"], None)
        self.assertEqual(_args["book_dir"], "book")
        self.assertEqual(_args["chapter_dir"], "chapters")
        self.assertIsNone(_args["has_header"])
        self.assertIsNone(_args["section_break"])
        self.assertEqual(_args["reports_dir"], "reports")
        self.assertEqual(_args["title"], None)


class TestValidateDirs(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.test_dir.cleanup)
        self.root = Path(self.test_dir.name)
        (self.root / "chapters").mkdir()

    def test_distinct_dirs_pass(self):
        config = bb.read_config()
        bb.validate_dirs(config, root_dir=self.root)

    def test_book_dir_matching_chapter_dir_raises(self):
        config = bb.read_config()
        config["book_dir"] = "chapters"
        with self.assertRaises(ValueError):
            bb.validate_dirs(config, root_dir=self.root)

    def test_book_dir_relative_dot_path_raises(self):
        config = bb.read_config()
        config["book_dir"] = "./chapters"
        with self.assertRaises(ValueError):
            bb.validate_dirs(config, root_dir=self.root)

    def test_book_dir_absolute_path_raises(self):
        config = bb.read_config()
        config["book_dir"] = str(self.root / "chapters")
        with self.assertRaises(ValueError):
            bb.validate_dirs(config, root_dir=self.root)

    def test_book_dir_empty_string_matching_dot_chapter_dir_raises(self):
        config = bb.read_config()
        config["chapter_dir"] = "."
        config["book_dir"] = ""
        with self.assertRaises(ValueError):
            bb.validate_dirs(config, root_dir=self.root)

    def test_book_dir_symlink_matching_chapter_dir_raises(self):
        link = self.root / "chapters_link"
        try:
            link.symlink_to(self.root / "chapters", target_is_directory=True)
        except OSError as err:
            self.skipTest("symlinks unavailable: {}".format(err))
        config = bb.read_config()
        config["book_dir"] = "chapters_link"
        with self.assertRaises(ValueError):
            bb.validate_dirs(config, root_dir=self.root)

    def test_reports_dir_matching_chapter_dir_when_report_enabled_raises(self):
        config = bb.read_config()
        config["reports_dir"] = "chapters"
        config["report"] = True
        with self.assertRaises(ValueError):
            bb.validate_dirs(config, root_dir=self.root)

    def test_reports_dir_matching_chapter_dir_when_report_disabled_passes(
        self,
    ):
        config = bb.read_config()
        config["reports_dir"] = "chapters"
        config["report"] = False
        bb.validate_dirs(config, root_dir=self.root)

    def test_book_dir_subdirectory_of_chapter_dir_passes(self):
        config = bb.read_config()
        config["book_dir"] = os.path.join("chapters", "out")
        bb.validate_dirs(config, root_dir=self.root)


class TestOutputDirSafetyCommandLine(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.test_dir.cleanup)
        self.root = Path(self.test_dir.name)
        self.chapters = self.root / "chapters"
        self.chapters.mkdir()
        self.bookbot = Path(__file__).resolve().parents[1] / "bookbot.py"

    def write_config(self, text):
        (self.root / "book_config.toml").write_text(text, encoding="utf-8")

    def write_chapter(self, name, text):
        path = self.chapters / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_bookbot(self, *cli_args):
        return subprocess.run(
            [sys.executable, str(self.bookbot), *cli_args],
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def test_toml_book_dir_same_as_chapter_dir_preserves_chapters(self):
        self.write_config('title = "01"\nbook_dir = "chapters"\n')
        ch1 = self.write_chapter("01.txt", "First chapter text.\n")
        ch2 = self.write_chapter("02.txt", "Second chapter text.\n")

        result = self.run_bookbot()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("book_dir", result.stderr)
        self.assertEqual(
            ch1.read_text(encoding="utf-8"), "First chapter text.\n"
        )
        self.assertEqual(
            ch2.read_text(encoding="utf-8"), "Second chapter text.\n"
        )

    def test_toml_relative_and_absolute_book_dir_rejected(self):
        ch1 = self.write_chapter("01.txt", "First chapter text.\n")
        for book_dir in ("./chapters", str(self.chapters)):
            with self.subTest(book_dir=book_dir):
                escaped = book_dir.replace("\\", "\\\\")
                self.write_config(
                    'title = "01"\nbook_dir = "{}"\n'.format(escaped)
                )
                result = self.run_bookbot()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("book_dir", result.stderr)
                self.assertEqual(
                    ch1.read_text(encoding="utf-8"), "First chapter text.\n"
                )

    def test_cli_book_dir_matching_chapter_dir_rejected(self):
        self.write_config('title = "01"\n')
        ch1 = self.write_chapter("01.txt", "First chapter text.\n")

        result = self.run_bookbot("--book_dir", "chapters")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("book_dir", result.stderr)
        self.assertEqual(
            ch1.read_text(encoding="utf-8"), "First chapter text.\n"
        )

    def test_cli_chapter_dir_matching_default_book_dir_rejected(self):
        book_as_chapters = self.root / "book"
        book_as_chapters.mkdir()
        ch1 = book_as_chapters / "01.txt"
        ch1.write_text("First chapter text.\n", encoding="utf-8")
        self.write_config('title = "01"\n')

        result = self.run_bookbot("--chapter_dir", "book")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("book_dir", result.stderr)
        self.assertEqual(
            ch1.read_text(encoding="utf-8"), "First chapter text.\n"
        )

    def test_reports_dir_same_as_chapter_dir_stops_before_writing(self):
        self.write_config(
            'title = "My Book"\nreports_dir = "chapters"\nreport = true\n'
        )
        rep = self.write_chapter("report.txt", "Original chapter text.\n")

        result = self.run_bookbot()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("reports_dir", result.stderr)
        self.assertEqual(
            rep.read_text(encoding="utf-8"), "Original chapter text.\n"
        )
        self.assertFalse((self.root / "book" / "my_book.txt").exists())

    def test_cli_reports_dir_matching_chapter_dir_rejected(self):
        self.write_config('title = "My Book"\nreport = true\n')
        rep = self.write_chapter("report.txt", "Original chapter text.\n")

        result = self.run_bookbot("--reports_dir", "chapters")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("reports_dir", result.stderr)
        self.assertEqual(
            rep.read_text(encoding="utf-8"), "Original chapter text.\n"
        )
        self.assertFalse((self.root / "book" / "my_book.txt").exists())

    def test_symlink_book_dir_to_chapter_dir_rejected(self):
        link = self.root / "out_link"
        try:
            link.symlink_to(self.chapters, target_is_directory=True)
        except OSError as err:
            self.skipTest("symlinks unavailable: {}".format(err))
        self.write_config('title = "01"\nbook_dir = "out_link"\n')
        ch1 = self.write_chapter("01.txt", "First chapter text.\n")

        result = self.run_bookbot()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("book_dir", result.stderr)
        self.assertEqual(
            ch1.read_text(encoding="utf-8"), "First chapter text.\n"
        )
