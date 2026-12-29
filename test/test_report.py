#!/usr/bin/env python

# name    :  test/test_report.py
# version :  0.0.1
# date    :  20240504
# author  :  Leam Hall
# desc    :  Test the report class.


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

    def test_only_levels_above_one_population_std_dev_are_listed(self):
        reports = [
            {"filename": "low.txt", "grade_level": 1},
            {"filename": "middle.txt", "grade_level": 2},
            {"filename": "high.txt", "grade_level": 3},
        ]
        result = bb.write_report_string(reports)
        self.assertTrue(
            result.endswith(
                "Average Grade Level: 2.0\n\n"
                "More than one standard deviation above average:\n"
                "high.txt"
            )
        )

    def test_no_extra_summary_at_or_below_cutoff(self):
        for levels in ([3], [3, 3, 3], [1, 1, 5, 5]):
            with self.subTest(levels=levels):
                reports = [
                    {"filename": str(i), "grade_level": level}
                    for i, level in enumerate(levels)
                ]
                result = bb.write_report_string(reports)
                self.assertTrue(result.endswith("Average Grade Level: 3.0"))

    def test_multiple_high_chapters_keep_manuscript_order(self):
        reports = [
            {"filename": "z.txt", "grade_level": 6.9},
            {"filename": "b.txt", "grade_level": 2.8},
            {"filename": "c.txt", "grade_level": 2.8},
            {"filename": "a.txt", "grade_level": 6.9},
            {"filename": "d.txt", "grade_level": 2.8},
        ]
        result = bb.write_report_string(reports)
        self.assertTrue(result.endswith("\nz.txt\na.txt"))
