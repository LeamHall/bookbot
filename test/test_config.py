# name    :  test/test_config.py
# version :  0.0.1
# date    :  20230928
# author  :  Leam Hall
# desc    :  Unittests for bookbot


import os.path
import subprocess
import sys
import tempfile
import tomllib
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
        self.assertFalse(_args["init"])

    def test_parse_args_init(self):
        _args = bb.parse_args(args=["--init"])
        self.assertTrue(_args["init"])


class TestInitBook(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.test_dir.cleanup()

    def test_render_initial_config_is_valid_toml(self):
        text = bb.render_initial_config()
        parsed = tomllib.loads(text)
        for key, value in bb.DEFAULT_CONFIG.items():
            self.assertEqual(parsed[key], value)

    def test_render_initial_config_includes_quoting_guidance(self):
        text = bb.render_initial_config()
        self.assertIn("John 'The Duke' Wayne", text)
        self.assertIn("apostrophe", text.lower())

    def test_render_initial_config_escapes_quotes_and_backslashes(self):
        cfg = {
            "author": "John 'The Duke' Wayne",
            "title": 'O\'Connor said "Hello" \\ path',
        }
        text = bb.render_initial_config(cfg)
        parsed = tomllib.loads(text)
        self.assertEqual(parsed["author"], "John 'The Duke' Wayne")
        self.assertEqual(parsed["title"], 'O\'Connor said "Hello" \\ path')

    def test_render_initial_config_does_not_mutate_default_config(self):
        before = dict(bb.DEFAULT_CONFIG)
        bb.render_initial_config({"title": "Changed"})
        self.assertEqual(bb.DEFAULT_CONFIG, before)

    def test_init_book_creates_dirs_and_config(self):
        result = bb.init_book(root_dir=self.test_dir.name)
        self.assertTrue(result["config_created"])
        for d in ("book", "chapters", "reports"):
            self.assertTrue(
                os.path.isdir(os.path.join(self.test_dir.name, d))
            )
        config_path = os.path.join(self.test_dir.name, "book_config.toml")
        self.assertEqual(result["config_path"], config_path)
        self.assertTrue(os.path.isfile(config_path))
        with open(config_path, "rb") as f:
            parsed = tomllib.load(f)
        self.assertEqual(parsed["book_dir"], "book")
        self.assertEqual(parsed["chapter_dir"], "chapters")
        self.assertEqual(parsed["reports_dir"], "reports")

    def test_init_book_does_not_overwrite_existing_config(self):
        config_path = os.path.join(self.test_dir.name, "book_config.toml")
        original = 'title = "Keep Me"\nauthor = "Jane Doe"\n'
        with open(config_path, "w", encoding="utf-8") as f:
            f.write(original)

        result = bb.init_book(root_dir=self.test_dir.name)
        self.assertFalse(result["config_created"])
        with open(config_path, "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), original)
        for d in ("book", "chapters", "reports"):
            self.assertTrue(
                os.path.isdir(os.path.join(self.test_dir.name, d))
            )

    def test_init_book_respects_custom_config_and_filename(self):
        _args = bb.parse_args(
            args=[
                "--init",
                "-f",
                "custom.toml",
                "-t",
                "My Novel",
                "-a",
                "John 'The Duke' Wayne",
                "-b",
                "out_book",
                "-c",
                "src_chapters",
                "-r",
                "out_reports",
                "--has_header",
                "--doc_type",
                "report",
            ]
        )
        cfg = bb.read_config(_args)
        result = bb.init_book(
            config=cfg,
            config_file=_args["file"],
            root_dir=self.test_dir.name,
        )
        self.assertTrue(result["config_created"])
        for d in ("out_book", "src_chapters", "out_reports"):
            self.assertTrue(
                os.path.isdir(os.path.join(self.test_dir.name, d))
            )
        custom_path = os.path.join(self.test_dir.name, "custom.toml")
        with open(custom_path, "rb") as f:
            parsed = tomllib.load(f)
        self.assertEqual(parsed["title"], "My Novel")
        self.assertEqual(parsed["author"], "John 'The Duke' Wayne")
        self.assertTrue(parsed["has_header"])
        self.assertEqual(parsed["doc_type"], "report")

    def test_cli_init_from_book_directory(self):
        script = os.path.abspath(bb.__file__)
        first = subprocess.run(
            [sys.executable, script, "--init"],
            cwd=self.test_dir.name,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(first.returncode, 0, msg=first.stderr)
        self.assertIn("Created config file:", first.stdout)
        config_path = os.path.join(self.test_dir.name, "book_config.toml")
        self.assertTrue(os.path.isfile(config_path))

        # Running --init again must not overwrite the existing file
        with open(config_path, "a", encoding="utf-8") as f:
            f.write("# custom note\n")
        second = subprocess.run(
            [sys.executable, script, "--init"],
            cwd=self.test_dir.name,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(second.returncode, 0, msg=second.stderr)
        self.assertIn("already exists", second.stdout)
        with open(config_path, "r", encoding="utf-8") as f:
            self.assertIn("# custom note", f.read())
