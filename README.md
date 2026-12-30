# BookBot


A Python tool for assembling book manuscripts from multiple chapter files and generating readability reports.

## Features

- Collates the text files in one directory into a single manuscript, in filename order
- Generates readability reports using Flesch-Kincaid grade level
- Configurable via TOML file
- Supports special chapters (prologue, epilogue, ISBN page, etc.)
- Built with Python standard library only - no external dependencies

## Requirements

- Python 3.11 or higher
- No external dependencies required for core functionality

## What BookBot Does Not Do

- No spell checking and no grammar checking. Use your word processor for those.
- No formatting. BookBot writes plain text and leaves markers such as `__section_break__` for you to resolve in LibreOffice. See `docs/HOWTO`.
- One run produces one manuscript. It does not build several books at once.

Sentence detection assumes standard English punctuation, which is worth knowing when you read the grade level.


## Quick Start:

- Download bookbot.py to a directory in your path.

### Create a directory structure for your masterpiece

- Make a directory for your book, for example:   my_book
- Go into that directory and then make the following directories:  book, chapters, reports, research
- Add your chapter files to the chapters/ directory
- Each file should be named to sort in order (`01_chapter.txt`, `02_chapter.txt`, etc.)

### Create `book_config.toml` (see `sample_book_config.toml`)


```text
    title         = "My Great Novel"
    author        = "Your Name"
    book_dir      = "book"
    chapter_dir   = "chapters"
    reports_dir   = "reports"
    has_header    = true
    section_break = "\n__section_break__\n"
    report        = true
```

### Run BookBot

Run BookBot from inside your book's directory. It reads `book_config.toml` and `chapters/` from the directory you are standing in, not from the directory `bookbot.py` lives in. That is what lets one copy in `/usr/local/bin` serve every book you write.

```
python ../bookbot.py
```


## Usage

### Command Line Options

```
-f, --file            Config file in TOML format (default: book_config.toml)
-a, --author          Author name
-b, --book_dir        Directory for book results (default: book)
-c, --chapter_dir     Directory for chapters (default: chapters)
--has_header          Chapters have headers (default: True)
-p, --section_break   String used to identify section break locations
-r, --reports_dir     Directory for reports (default: reports)
-t, --title           Book title
```

### Leave common words and character names out of a word list

Start with a word-count file from `bin/vortolisto.py`. The examples below
use the sample counts for *Agent*. Run them from the BookBot directory
and substitute your own count file when you are ready.

First, make a list of the 20 most frequent words.

```bash
python bin/filter_words.py data/words__agent.txt --suggest 20 --output common.txt
```

Open `common.txt` in a text editor. Keep only words you want to skip across
books, such as `the` and `a`. The number after each `#` tells you how often
the word appeared. You can add words of your own, one per line.

Next, suggest words for this book from the remaining counts. Edit
`names.txt` to keep just the names or other words you want to skip.

```bash
python bin/filter_words.py data/words__agent.txt --exclude common.txt --suggest 20 --output names.txt
```

Use either list or both to see the filtered counts.

```bash
python bin/filter_words.py data/words__agent.txt --exclude common.txt --exclude names.txt
```

Add `--output filtered.txt` to save a new file. `filter_words.py` refuses
to overwrite existing files. It ignores case, blank lines and comments
starting with `#`. Words match exactly, so listing `oak` leaves `oaks` in
the report.

## Writing Structure

BookBot assumes a simple order for chapter filenames and for chapter formats.

### Chapter Files

- Name files to sort in desired order: `01_chapter.txt`, `02_chapter.txt`, etc.
- Special chapter types (use exact filenames):
  - `title.txt` - Title page
  - `isbn.txt` - ISBN information
  - `prologue.txt` - Prologue
  - `epilogue.txt` - Epilogue
  - `afterward.txt` - Afterward
  - `author_bio.txt` - Author biography
  - `more.txt` - Additional content

### Chapter Format

If `has_header = true` then the first line of each chapter file is treated as a header:

```
[Location and Date]

First paragraph of the chapter.

Second paragraph.
```

## Output

BookBot generates:
- A compiled manuscript in `book/your_title.txt`
- Readability reports in `reports/report.txt`


## For New Python Developers

This project demonstrates:

- **Single-file application** - All code in one place for easy learning
- **Standard library only** - No dependency management complexity
- **Test-driven development** - 28 unit tests with unittest
- **Configuration management** - TOML-based configuration
- **File I/O operations** - Reading and writing text files
- **Object-oriented design** - Classes with clear responsibilities
- **Command-line interfaces** - Using argparse for CLI tools

### Learning Path For New Pythonistas

1. Start with `parse_args()` to understand CLI argument parsing
2. Study `Chapter` class to see OOP in action
3. Examine test files to learn unittest patterns
4. Review `Report` class for algorithm implementation
5. Explore `BookBuilder` class for the builder pattern

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before you start. It covers the project's firm rules, how to run the tests, and what to expect from a review.

BookBot needs Python 3.11 or later, and contributions should work there too.

### Project Structure

```
bookbot/
├── bookbot.py              # Main application
├── test/                   # Unit tests
│   ├── test_book.py
│   ├── test_chapter.py
│   ├── test_collate.py
│   ├── test_config.py
│   └── test_report.py
├── docs/
│   └── HOWTO              # LibreOffice formatting guide
├── requirements_dev.txt    # Developer tools, never runtime dependencies
├── sample_book_config.toml
└── README.md
```

## License

This software is Copyright (c) 2020-2026 by Leam Hall.

The code is free software, licensed under the MIT License. See LICENSE for the full text.

The files in `data/` are data rather than code, and they are not all MIT. Each records its own origin, terms and required attribution in `data/README`. In particular, `data/en_50k.txt` is used under CC BY-SA 4.0:

> Frequency list by Hermit Dave, from the [FrequencyWords project](https://github.com/hermitdave/FrequencyWords), used under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Holding that file alongside MIT code does not make the code share-alike. A published derivative of the list would itself be CC BY-SA 4.0; `data/README` states where that line falls.

## Author

Leam Hall


