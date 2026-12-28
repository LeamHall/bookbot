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
from collections import defaultdict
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
        if datum[-1] in symbols:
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


def main():
    parser = argparse.ArgumentParser(
        description="Count words in a manuscript."
    )
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "--exclude",
        action="append",
        type=Path,
        default=[],
        metavar="FILE",
        help="Skip words in FILE (one per line). Repeat to combine lists.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Save single-file counts here. Filtered previews only print.",
    )
    args = parser.parse_args()

    # A copy of this script alone can still count unfiltered manuscripts.
    if args.exclude:
        if __package__:
            from .cefr_bands import load_exclusions
        else:
            from cefr_bands import load_exclusions

    excluded = set()
    for path in args.exclude:
        try:
            with path.open(encoding="utf-8-sig") as source:
                excluded.update(load_exclusions(source))
        except (OSError, UnicodeError) as error:
            parser.error("cannot read {}: {}".format(path, error))

    output = args.output
    if output is None and not args.exclude:
        output = Path("data/words__agent.txt")
    if output and output.exists():
        if any(output.samefile(path) for path in [args.source] + args.exclude):
            parser.error("output would overwrite an input file")

    data = defaultdict(int)
    with args.source.open() as in_f:
        for line in in_f:
            get_words(line, data)
    for word in excluded:
        data.pop(word, None)

    reversed_data = defaultdict(str)
    for k, v in data.items():
        if v not in reversed_data.keys():
            reversed_data[v] = list()
        reversed_data[v].append(k)

    for k, v in reversed_data.items():
        print(k, ":", len(v), ":", v)

    print("Unique Words:", len(data))

    if output:
        with output.open("w", encoding="utf-8") as out_f:
            for word, count in data.items():
                out_f.write("{}  {}\n".format(word, count))


if __name__ == "__main__":
    main()
