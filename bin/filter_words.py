"""Filter a word-count report or make an editable list of words to skip."""

import argparse
from collections import Counter
from pathlib import Path
import sys

if __package__:
    from .cefr_bands import load_exclusions, load_word_counts
else:
    from cefr_bands import load_exclusions, load_word_counts


def write_words(counts, suggest, output):
    if suggest is not None:
        # The count is a comment so the list works as an exclusion file.
        for word, count in counts.most_common(suggest):
            print(f"{word}  # {count}", file=output)
    else:
        for word, count in counts.items():
            print(f"{word}  {count}", file=output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "counts", type=Path, help="word counts from vortolisto.py"
    )
    parser.add_argument(
        "--exclude",
        type=Path,
        action="append",
        default=[],
        metavar="FILE",
        help="file of words to skip, one per line (repeat for more lists)",
    )
    parser.add_argument(
        "--suggest",
        type=int,
        metavar="N",
        help="make an exclusion list from the N most frequent remaining words",
    )
    parser.add_argument(
        "--output", type=Path, help="write a new file instead of printing"
    )
    args = parser.parse_args()
    if args.suggest is not None and args.suggest < 1:
        parser.error("--suggest needs a positive number of words")

    try:
        with args.counts.open(encoding="utf-8-sig") as source:
            counts = Counter(load_word_counts(source))
        for path in args.exclude:
            with path.open(encoding="utf-8-sig") as source:
                for word in load_exclusions(source):
                    counts.pop(word, None)

        if args.output is None:
            write_words(counts, args.suggest, sys.stdout)
        else:
            with args.output.open("x", encoding="utf-8") as output:
                write_words(counts, args.suggest, output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
