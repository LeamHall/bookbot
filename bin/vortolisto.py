#!/usr/bin/env python

# name    :  vortolisto.py
# version :  0.0.1
# date    :  20260728
# author  :
# desc    :


#### Notes
# Creates lists
# - contractions
# - potential possessives
# - potential proper nouns
# - domain specific terms
# - percentage of text words known by most used to least

# What if the dicts was built first, then the lists above were
# pulled from that?

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import string

s1 = "My, how nice those roses's are!"

# symbols = ['"', "'", '.', '?', '!', ',', '(', ')']


def get_words(line, data):
    """
    Takes a string and an existing dictionary of word:count,
    Adds to the dict.
    """
    symbols = ['"', "'", ".", "?", "!", ",", "(", ")"]
    line = line.lower()
    line_data = line.split()
    for datum in line_data:
        if datum[0] in symbols:
            datum = datum[1:]
        if datum and datum[-1] in symbols:
            datum = datum[:-1]
        base = ""

        for d in datum:
            if d not in string.ascii_lowercase:
                break
            if d in string.ascii_lowercase:
                base += d
        if len(base) == 0:
            continue
        if base not in data.keys():
            data[base] = 1
        else:
            data[base] += 1


def get_contractions(data, contractions):
    """
    Takes a dict and copies the potential contractions to contractions dict.
    """
    for datum in data.keys():
        if "'" in datum:  # and datum[-1] != "'":
            contractions[datum] = data[datum]


def get_phrases(data, phrases):
    """
    Takes the line and removes punctuation
    """
    pass


def scrub_phrase(phrase):
    """Removes all symbols from a phrase"""
    result = ""
    for c in phrase:
        if c in string.ascii_letters:
            result += c
        elif c not in string.ascii_letters:
            break
    return result


def get_proper_nouns(data, storage):
    """
    Takes a string and returns words that start with an uppercase
    that are not the first word.
    """

    symbols = ['"', "'", ".", "?", "!", ",", "(", ")"]
    punctuation = [".", "?", "!"]
    data_list = data.split()
    for i in range(0, len(data_list)):
        if scrub_phrase(data_list[i]) in storage.keys():
            storage[scrub_phrase(data_list[i])] += 1
        elif i == 0:
            continue
        elif (
            data_list[i][0] in string.ascii_uppercase
            and data_list[i - 1][-1] not in punctuation
        ):
            storage[data_list[i]] += 1


def count_file(path):
    """Count words in a UTF-8 chapter or manuscript."""
    counts = Counter()
    with path.open(encoding="utf-8-sig") as source:
        for line in source:
            get_words(line, counts)
    return counts


def write_counts(path, counts):
    with path.open("w", encoding="utf-8") as output:
        for word, count in counts.items():
            output.write("{}  {}\n".format(word, count))


def main():
    parser = argparse.ArgumentParser(
        description="Count words in a manuscript or a directory of chapters."
    )
    parser.add_argument("source", type=Path, help="Manuscript or chapter directory.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory for chapter and book lists (directory mode only).",
    )
    args = parser.parse_args()

    if args.source.is_dir():
        chapters = sorted(path for path in args.source.glob("*.txt") if path.is_file())
        if not chapters:
            parser.error("no .txt chapter files in {}".format(args.source))
        output_dir = args.output_dir or Path("reports/word-frequencies")
        chapter_dir = output_dir / "chapters"
        inputs = {path.resolve() for path in chapters}
        destinations = [output_dir / "book.txt"]
        destinations.extend(chapter_dir / chapter.name for chapter in chapters)
        if any(path.resolve() in inputs for path in destinations):
            parser.error("an output path would overwrite an input chapter")
        chapter_dir.mkdir(parents=True, exist_ok=True)
        book = Counter()
        for chapter in chapters:
            counts = count_file(chapter)
            write_counts(chapter_dir / chapter.name, counts)
            book.update(counts)
        write_counts(output_dir / "book.txt", book)
        return

    if args.output_dir is not None:
        parser.error("--output-dir requires a chapter directory")
    data = count_file(args.source)
    reversed_data = defaultdict(list)
    for word, count in data.items():
        reversed_data[count].append(word)
    for count, words in reversed_data.items():
        print(count, ":", len(words), ":", words)
    print("Unique Words:", len(data))
    write_counts(Path("data/words__agent.txt"), data)


if __name__ == "__main__":
    main()



