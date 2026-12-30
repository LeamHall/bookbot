#!/usr/bin/env python

# name    :  fry_stats.py
# desc    :  Reports how much of a text uses Fry's 1000 Instant Words.
# license :  MIT

"""Fry Instant Word coverage for a word-count file.

Reads a file of {word} {count} lines, the format written by vortolisto.py,
and reports which of Fry's 1000 Instant Words occur (hits) and which do
not (misses).  A custom exclusion list keeps names that happen to look
like a Fry word, such as a character called Will, from counting as hits.
"""

import argparse
import os
import re
import sys


DEFAULT_FRY_LIST = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "data",
    "fry_1000.txt",
)


def normalize_word(word):
    """Lowercases a word and keeps only letters and apostrophes."""
    word = word.lower().replace("\u2019", "'")
    return re.sub(r"[^a-z']", "", word).strip("'")


def load_fry_list(filename):
    """Returns Fry words normalized, in file order, without duplicates."""
    words = []
    seen = set()
    with open(filename, "r", encoding="utf-8") as in_f:
        for line in in_f:
            word = normalize_word(line.strip())
            if word and word not in seen:
                seen.add(word)
                words.append(word)
    return words


def load_word_counts(filename):
    """Reads '{word} {count}' lines into a normalized word -> count dict."""
    counts = {}
    with open(filename, "r", encoding="utf-8-sig") as in_f:
        for line in in_f:
            parts = line.split()
            if not parts:
                continue
            word = normalize_word(parts[0])
            if not word:
                continue
            try:
                count = int(parts[1]) if len(parts) > 1 else 1
            except ValueError:
                count = 1
            counts[word] = counts.get(word, 0) + max(count, 0)
    return counts


def load_exclusions(filename):
    """Returns normalized words from a one-word-per-line list."""
    if not filename:
        return set()
    with open(filename, "r", encoding="utf-8-sig") as in_f:
        return {
            normalize_word(line.strip())
            for line in in_f
            if normalize_word(line.strip())
        }


def fry_report(counts, fry_words, exclude=None):
    """Returns hits, misses and running-word coverage for the Fry list."""
    excluded = set(exclude or ())
    hits = {}
    misses = []
    skipped = []
    for word in fry_words:
        if word in excluded:
            skipped.append(word)
        elif counts.get(word, 0) > 0:
            hits[word] = counts[word]
        else:
            misses.append(word)
    running = sum(counts.values())
    hit_running = sum(hits.values())
    considered = len(fry_words) - len(skipped)
    return {
        "running_words": running,
        "hit_count": len(hits),
        "miss_count": len(misses),
        "considered_count": considered,
        "hit_running_words": hit_running,
        "coverage_percent": (
            round(100.0 * hit_running / running, 1) if running else 0.0
        ),
        "hits": hits,
        "misses": misses,
        "excluded": sorted(skipped),
    }


def format_report(report, show_misses=False):
    """Formats a fry_report() dict for the terminal."""
    considered = report["considered_count"]
    hit_percent = (
        round(100.0 * report["hit_count"] / considered, 1)
        if considered
        else 0.0
    )
    lines = [
        "Fry 1000 Instant Words coverage",
        "Running words:        {}".format(report["running_words"]),
        "Fry words hit:        {} of {} ({:.1f}%)".format(
            report["hit_count"], considered, hit_percent
        ),
        "Fry running words:    {} ({:.1f}% of text)".format(
            report["hit_running_words"], report["coverage_percent"]
        ),
        "Fry words missed:     {}".format(report["miss_count"]),
        "Excluded from report: {}".format(len(report["excluded"])),
    ]
    if show_misses and report["misses"]:
        lines.append("Missed words: " + ", ".join(report["misses"]))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Report Fry 1000 Instant Word hits and misses "
        "for a word-count file (word count per line)."
    )
    parser.add_argument("wordcounts", help="Word-count file to measure")
    parser.add_argument(
        "--fry-list", default=DEFAULT_FRY_LIST,
        help="Fry word list, one per line (default: data/fry_1000.txt)",
    )
    parser.add_argument(
        "--exclude",
        help="Words to leave out of the report, one per line",
    )
    parser.add_argument(
        "--show-misses", action="store_true",
        help="List the Fry words missing from the text",
    )
    args = parser.parse_args(argv)
    counts = load_word_counts(args.wordcounts)
    fry_words = load_fry_list(args.fry_list)
    exclusions = load_exclusions(args.exclude)
    report = fry_report(counts, fry_words, exclusions)
    print(format_report(report, show_misses=args.show_misses))
    return 0


if __name__ == "__main__":
    sys.exit(main())
