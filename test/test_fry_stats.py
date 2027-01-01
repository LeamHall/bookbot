# name    :  test/test_fry_stats.py
# desc    :  Unittests for bin/fry_stats.py

import io
import os.path
import tempfile
import unittest
from contextlib import redirect_stdout

from bin import fry_stats


class TestFryStats(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.fry_file = os.path.join(self.tmp.name, "fry.txt")
        self.write(self.fry_file, "the\nand\ndog\ndon't\n")

    def write(self, name, text):
        with open(name, "w", encoding="utf-8") as out_f:
            out_f.write(text)
        return name

    def test_normalize_word_strips_case_and_punctuation(self):
        self.assertEqual(fry_stats.normalize_word("Don’t,"), "don't")
        self.assertEqual(fry_stats.normalize_word("THE"), "the")

    def test_shipped_fry_list_has_1000_unique_words(self):
        words = fry_stats.load_fry_list(fry_stats.DEFAULT_FRY_LIST)
        self.assertEqual(len(words), 1000)
        self.assertEqual(len(set(words)), 1000)
        self.assertIn("the", words)
        self.assertIn("don't", words)

    def test_load_word_counts_normalizes_and_sums(self):
        path = self.write(
            os.path.join(self.tmp.name, "wc.txt"),
            "The  3\ndog 2\nDOG 1\n--\n",
        )
        counts = fry_stats.load_word_counts(path)
        self.assertEqual(counts, {"the": 3, "dog": 3})

    def test_report_counts_hits_misses_and_coverage(self):
        counts = {"the": 3, "dog": 1, "ran": 6}
        report = fry_stats.fry_report(counts, [
            "the", "and", "dog", "don't",
        ])
        self.assertEqual(report["hit_count"], 2)
        self.assertEqual(report["miss_count"], 2)
        self.assertEqual(report["hit_running_words"], 4)
        self.assertEqual(report["running_words"], 10)
        self.assertEqual(report["coverage_percent"], 40.0)
        self.assertEqual(report["misses"], ["and", "don't"])
        self.assertEqual(report["hits"], {"the": 3, "dog": 1})

    def test_exclusions_are_not_hits_or_misses(self):
        counts = {"will": 2, "the": 2}
        report = fry_stats.fry_report(
            counts, ["will", "the", "and"], exclude={"will"}
        )
        self.assertEqual(report["hit_count"], 1)
        self.assertEqual(report["miss_count"], 1)
        self.assertEqual(report["considered_count"], 2)
        self.assertEqual(report["excluded"], ["will"])
        self.assertEqual(report["hit_running_words"], 2)

    def test_exclusion_file_is_optional(self):
        self.assertEqual(fry_stats.load_exclusions(None), set())
        path = self.write(os.path.join(self.tmp.name, "ex.txt"),
                          "Will\n\nGrace\n")
        self.assertEqual(fry_stats.load_exclusions(path),
                         {"will", "grace"})

    def test_format_report_lists_misses_only_when_asked(self):
        report = fry_stats.fry_report({"the": 4}, ["the", "and"])
        plain = fry_stats.format_report(report)
        self.assertIn("Fry words hit:        1 of 2 (50.0%)", plain)
        self.assertIn("Fry running words:    4 (100.0% of text)", plain)
        self.assertNotIn("Missed words:", plain)
        verbose = fry_stats.format_report(report, show_misses=True)
        self.assertIn("Missed words: and", verbose)

    def test_main_reports_on_word_count_file(self):
        counts = self.write(
            os.path.join(self.tmp.name, "wc.txt"),
            "the 4\nran 6\n",
        )
        ex = self.write(os.path.join(self.tmp.name, "ex.txt"), "and\n")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = fry_stats.main([
                counts, "--fry-list", self.fry_file, "--exclude", ex,
                "--show-misses",
            ])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("Running words:        10", out)
        self.assertIn("Fry words hit:        1 of 3 (33.3%)", out)
        self.assertIn("Excluded from report: 1", out)
        self.assertIn("Missed words: dog, don't", out)


if __name__ == "__main__":
    unittest.main()
