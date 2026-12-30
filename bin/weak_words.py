"""Report weak words from a BookBot word-count file."""

import argparse
from pathlib import Path

if __package__:
    from .cefr_bands import load_exclusions, load_word_counts
else:
    from cefr_bands import load_exclusions, load_word_counts


DEFAULT_LIST = Path(__file__).resolve().parents[1] / "data" / "weak_words.txt"


def checked_lines(source):
    """Reject negative counts before duplicate entries are combined."""
    for number, line in enumerate(source, 1):
        parts = line.rsplit(None, 1)
        if len(parts) == 2 and int(parts[1]) < 0:
            raise ValueError(f"negative count on line {number}")
        yield line


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("counts", type=Path, help="word count file")
    parser.add_argument(
        "--list", dest="words", type=Path, default=DEFAULT_LIST,
        help="one word per line (default: data/weak_words.txt)",
    )
    args = parser.parse_args(argv)
    try:
        with args.counts.open(encoding="utf-8-sig") as source:
            counts = load_word_counts(checked_lines(source))
        with args.words.open(encoding="utf-8-sig") as source:
            words = load_exclusions(source)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    total = sum(counts.values())
    hits = 0
    for word in sorted(words, key=lambda w: (-counts.get(w, 0), w)):
        count = counts.get(word, 0)
        if count:
            print(word, count)
            hits += count
    rate = hits / total * 1000 if total else 0.0
    print(f"Total: {hits} of {total} words ({rate:.1f} per 1,000)")


if __name__ == "__main__":
    main()
