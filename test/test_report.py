#!/usr/bin/env python

# name    :  test/test_report.py
# version :  0.0.1
# date    :  20240504
# author  :  Leam Hall
# desc    :  Test the report class.


from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import bookbot as bb


class TestReport(unittest.TestCase):

    def setUp(self):
        data = ["Yo", "One sentence.", "Another!", "Is this anoother?"]
        self.report = bb.Report(data, "fred")

    def tearDown(self):
        pass

    def test_basic_report(self):
        self.assertIn("one sentence.", self.report.lines)
        self.assertEqual(self.report.sentence_count, 3)
        self.assertEqual(self.report.word_count, 7)
        self.assertEqual(self.report.syllable_count, 12)
        self.assertEqual(self.report.grade_level, 5.55)


class TestWriteReportString(unittest.TestCase):

    def test_empty_reports_returns_message(self):
        result = bb.write_report_string([])
        self.assertEqual(result, "No report data available.")


class TestReportCommandLine(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.test_dir.cleanup)
        self.root = Path(self.test_dir.name)
        (self.root / "chapters").mkdir()
        self.bookbot = Path(__file__).resolve().parents[1] / "bookbot.py"

    def write_config(self, text):
        (self.root / "book_config.toml").write_text(text, encoding="utf-8")

    def write_chapter(self, name, text):
        path = self.root / "chapters" / name
        path.write_text(text, encoding="utf-8")

    def run_bookbot(self):
        return subprocess.run(
            [sys.executable, str(self.bookbot)],
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def test_all_empty_chapters_still_write_report(self):
        self.write_config('title = "All Empty"\nreport = true\n')
        self.write_chapter("01_empty.txt", "")
        self.write_chapter("02_blank.txt", "\n\n")

        result = self.run_bookbot()

        self.assertEqual(result.returncode, 0, result.stderr)
        report_file = self.root / "reports" / "report.txt"
        self.assertTrue(report_file.exists())
        self.assertEqual(
            report_file.read_text(encoding="utf-8"),
            "No report data available.",
        )

    def test_empty_chapter_skipped_when_other_chapters_have_stats(self):
        self.write_config('title = "Mixed"\nreport = true\n')
        self.write_chapter("01_empty.txt", "")
        self.write_chapter(
            "02_story.txt", "This is one sentence. Here is another.\n"
        )

        result = self.run_bookbot()

        self.assertEqual(result.returncode, 0, result.stderr)
        report = (self.root / "reports" / "report.txt").read_text(
            encoding="utf-8"
        )
        self.assertIn("Filename: 02_story.txt", report)
        self.assertNotIn("01_empty.txt", report)
        self.assertIn("Average Grade Level:", report)

    def test_report_key_is_optional(self):
        self.write_config('title = "No Report Key"\n')
        self.write_chapter("01_story.txt", "This is one sentence.\n")

        result = self.run_bookbot()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "book" / "no_report_key.txt").exists())
        self.assertFalse((self.root / "reports" / "report.txt").exists())
