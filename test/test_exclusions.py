"""Exercise the word-list command from a writer's working directory."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bin import vortolisto


class TestWordExclusions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.counts = self.root / "data" / "words__agent.txt"
        self.counts.parent.mkdir()
        self.counts.write_text("original  1\n", encoding="utf-8")
        (self.root / "book.txt").write_text(
            "The fox said Fred's kite flew. Fred said the fox flew.\n",
            encoding="utf-8",
        )
        (self.root / "common.txt").write_text(
            "# Shared between books\nTHE\n\na\nsaid # dialogue\n",
            encoding="utf-8-sig",
        )
        (self.root / "names.txt").write_text("Fred\nthe\n", encoding="utf-8")

    def command(self, *args):
        script = str(Path(vortolisto.__file__).resolve())
        return subprocess.run(
            [sys.executable, script, *args],
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )

    def test_common_and_book_lists_filter_both_outputs(self):
        result = self.command(
            "book.txt",
            "--exclude",
            "common.txt",
            "--exclude",
            "names.txt",
            "--output",
            "filtered.txt",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout,
            "2 : 2 : ['fox', 'flew']\n1 : 1 : ['kite']\nUnique Words: 3\n",
        )
        self.assertEqual(
            (self.root / "filtered.txt").read_text(encoding="utf-8"),
            "fox  2\nkite  1\nflew  2\n",
        )

    def test_filtered_preview_preserves_original_counts(self):
        result = self.command("book.txt", "--exclude", "names.txt")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Unique Words: 4", result.stdout)
        self.assertIn("'said'", result.stdout)
        self.assertEqual(self.counts.read_text(), "original  1\n")

    def test_no_options_keeps_existing_output(self):
        result = self.command("book.txt")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Unique Words: 6", result.stdout)
        self.assertEqual(
            self.counts.read_text(),
            "the  2\nfox  2\nsaid  2\nfred  2\nkite  1\nflew  2\n",
        )

    def test_missing_list_fails_before_writing(self):
        result = self.command("book.txt", "--exclude", "missing.txt")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing.txt", result.stderr)
        self.assertEqual(self.counts.read_text(), "original  1\n")

    def test_output_cannot_replace_an_input(self):
        for name in ("book.txt", "names.txt"):
            with self.subTest(name=name):
                path = self.root / name
                before = path.read_bytes()
                result = self.command(
                    "book.txt", "--exclude", "names.txt", "--output", name
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(path.read_bytes(), before)

    def test_every_word_excluded(self):
        (self.root / "short.txt").write_text("Fred, Fred!", encoding="utf-8")
        result = self.command("short.txt", "--exclude", "names.txt")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Unique Words: 0\n")
