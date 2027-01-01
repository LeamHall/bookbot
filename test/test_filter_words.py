"""Exercise the word-list filter from a writer's working directory."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "filter_words.py"


class TestFilterWords(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.book = Path(directory.name)
        self.counts = self.book / "counts.txt"
        self.original = "oak  2\nThe  9\nMira  4\nsaid  5\noaks  3\n"
        self.counts.write_text(self.original, encoding="utf-8-sig")

    def run_filter(self, *args, check=True):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "counts.txt", *args],
            cwd=self.book,
            capture_output=True,
            text=True,
            check=check,
        )

    def test_common_words_and_names_leave_other_counts_in_order(self):
        (self.book / "common.txt").write_text(
            "THE\n\n# Dialogue\nsaid  # speech tag\n", encoding="utf-8-sig"
        )
        (self.book / "names.txt").write_text("mira\nTHE\n", encoding="utf-8")
        result = self.run_filter(
            "--exclude", "common.txt", "--exclude", "names.txt"
        )
        self.assertEqual(result.stdout, "oak  2\noaks  3\n")
        self.assertEqual(
            self.counts.read_text(encoding="utf-8-sig"), self.original
        )

    def test_suggestions_can_be_used_as_the_next_list(self):
        self.run_filter("--suggest", "2", "--output", "common.txt")
        common = self.book / "common.txt"
        self.assertEqual(
            common.read_text(encoding="utf-8"), "the  # 9\nsaid  # 5\n"
        )
        result = self.run_filter("--exclude", "common.txt", "--suggest", "1")
        self.assertEqual(result.stdout, "mira  # 4\n")

    def test_matching_is_exact_and_all_words_can_be_removed(self):
        words = self.book / "words.txt"
        words.write_text("oak\nthe\nmira\nsaid\n", encoding="utf-8")
        result = self.run_filter("--exclude", "words.txt")
        self.assertEqual(result.stdout, "oaks  3\n")
        words.write_text("oak\nthe\nmira\nsaid\noaks\n", encoding="utf-8")
        self.assertEqual(self.run_filter("--exclude", "words.txt").stdout, "")

    def test_missing_list_does_not_create_a_report(self):
        result = self.run_filter(
            "--exclude", "missing.txt", "--output", "report.txt", check=False
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing.txt", result.stderr)
        self.assertFalse((self.book / "report.txt").exists())

    def test_output_cannot_overwrite_the_original(self):
        before = self.counts.read_bytes()
        result = self.run_filter("--output", "counts.txt", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("counts.txt", result.stderr)
        self.assertEqual(self.counts.read_bytes(), before)

    def test_suggestion_limit_must_be_positive(self):
        result = self.run_filter("--suggest", "0", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--suggest", result.stderr)
