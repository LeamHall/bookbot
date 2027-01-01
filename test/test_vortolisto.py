#!/usr/bin/env python

# name    :  test/test_vortolisto.py
# version :  0.0.1
# date    :  20260728
# author  :
# desc    :

from collections import defaultdict
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


from bin import vortolisto as vl


class TestVortolistoGetWords(unittest.TestCase):
    def setUp(self):
        self.data = defaultdict(int)

    def tearDown(self):
        pass

    def test_vortolisto_word(self):
        test_string = "Fred"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_start_quote(self):
        test_string = '"Fred'
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_end_quote(self):
        test_string = '"Fred"'
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_apos_s(self):
        test_string = "Fred's"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_apos_end(self):
        test_string = "Fred's"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_question(self):
        test_string = "Fred?"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_exclaim(self):
        test_string = "Fred!"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_comma(self):
        test_string = "Fred,"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_colon(self):
        test_string = "Fred:"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_semicolon(self):
        test_string = "Fred;"
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 1)
        self.assertEqual(self.data["fred"], 1)

    def test_vortolisto_words(self):
        test_string = (
            "Al and Wilbur are happily married! And Amanda plays happily."
        )
        vl.get_words(test_string, self.data)
        self.assertEqual(len(self.data), 8)
        self.assertIn("married", self.data.keys())
        self.assertEqual(self.data["and"], 2)


class TestVortolistoChapterLists(unittest.TestCase):
    def test_directory_writes_chapter_and_combined_counts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            chapters = project / "chapters"
            chapters.mkdir()
            (chapters / "01.txt").write_text('Fox, fox! "', encoding="utf-8-sig")
            (chapters / "02.txt").write_text("OWL and Fox.", encoding="utf-8")
            (chapters / "notes.md").write_text("Ignore me.", encoding="utf-8")

            subprocess.run(
                [sys.executable, str(Path(vl.__file__).resolve()), "chapters"],
                cwd=project,
                check=True,
            )

            reports = project / "reports" / "word-frequencies"
            first = (reports / "chapters" / "01.txt").read_text(encoding="utf-8")
            second = (reports / "chapters" / "02.txt").read_text(encoding="utf-8")
            book = (reports / "book.txt").read_text(encoding="utf-8")
            self.assertEqual(first, "fox  2\n")
            self.assertEqual(second, "owl  1\nand  1\nfox  1\n")
            self.assertEqual(book, "fox  3\nowl  1\nand  1\n")


class TestContractions(unittest.TestCase):
    def setUp(self):
        self.data = defaultdict(int)
        test_string = "Ain't that I cain't but I don't wanna."
        vl.get_words(test_string, self.data)
        self.contractions = defaultdict(int)

    def tearDown(self):
        pass

    def test_contraction_works(self):
        vl.get_contractions(self.data, self.contractions)
        self.assertEqual(len(self.data), 7)
        # self.assertEqual(len(self.contractions), 3)


class TestProperNouns(unittest.TestCase):
    def test_not_first_word(self):
        test_string = "Al and Wilbur are happily married! Wilbur, Al and Amanda play happily."
        proper_nouns = defaultdict(int)
        vl.get_proper_nouns(test_string, proper_nouns)
        self.assertEqual(len(proper_nouns), 3)


class TestScrubPhrase(unittest.TestCase):
    def test_scrub_poss_s(self):
        test_phrase = "Al's"
        result = vl.scrub_phrase(test_phrase)
        expected = "Al"
        self.assertEqual(result, expected)






