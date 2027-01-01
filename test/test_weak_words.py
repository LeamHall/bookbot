import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from bin import weak_words


class TestWeakWords(unittest.TestCase):
    def run_report(self, counts, words=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "counts.txt"
            path.write_text(counts, encoding="utf-8")
            args = [str(path)]
            if words is not None:
                custom = Path(tmp) / "list.txt"
                custom.write_text(words, encoding="utf-8-sig")
                args.extend(["--list", str(custom)])
            output = io.StringIO()
            with redirect_stdout(output):
                weak_words.main(args)
            self.assertEqual(path.read_text(encoding="utf-8"), counts)
            return output.getvalue().splitlines()

    def test_default_list_matches_whole_words(self):
        self.assertEqual(
            self.run_report("Almost 2\nalmost 1\nalmosts 7\n"),
            ["almost 3", "Total: 3 of 10 words (300.0 per 1,000)"],
        )

    def test_custom_list_replaces_defaults_and_orders_ties(self):
        lines = self.run_report(
            "z 2\nb 1\na 1\nalmost 6\n", "Z # note\na\nb\na\n"
        )
        self.assertEqual(lines[:3], ["z 2", "a 1", "b 1"])
        self.assertEqual(lines[3:], ["Total: 4 of 10 words (400.0 per 1,000)"])

    def test_empty_and_no_matches(self):
        self.assertEqual(self.run_report(""), ["Total: 0 of 0 words (0.0 per 1,000)"])
        self.assertEqual(self.run_report("road 3\n", "x"), ["Total: 0 of 3 words (0.0 per 1,000)"])

    def test_bad_input_is_a_command_error(self):
        for data in ("not-a-count", "almost -1\nALMOST 4", "a abc"):
            with self.subTest(data=data), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    self.run_report(data)
                self.assertEqual(error.exception.code, 2)
