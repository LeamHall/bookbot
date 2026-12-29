# Contributing to BookBot

Thank you for offering to help. BookBot collates a directory of plain text chapter files into one manuscript and can report on its readability. It is for writers, and many of them do not program.

BookBot does not check spelling or grammar, does not format the manuscript, and does not build more than one book per run. Changes that add those things will be declined.

## Before You Start

- Pick an open [issue](https://github.com/LeamHall/bookbot/issues), and comment on it to say you are working on it. If someone else already has, ask there before starting.
- If there is no issue for your idea, open one first.
- Ask before building anything large.
- Ask before changing GitHub workflows, the Makefile, the requirements files, or anything else that builds or installs.

## Firm Rules

These keep BookBot usable by writers who do not program.

- Python 3.11 or later. BookBot reads its config file with `tomllib`, which arrived in 3.11.
- `bookbot.py` stays a single file. Do not split it up, and do not add modules for it to import.
- Runtime code uses the Python standard library and nothing else.
- Tests use `unittest`, never pytest.
- Keep the older names near the bottom of `bookbot.py`, such as `Chapter` and `BookBuilder`. Some writers have scripts that use them.

## Setup and Checks

Fork the repository, clone your fork, and make a branch for your change. On some systems the command is `python3` or `py` instead of `python`.

Run the tests from the top directory of the repository. They need nothing installed except Python:

```
python -m unittest
```

A good run ends with `OK`. Run the tests before you change anything, so you know what they looked like at the start. If one already fails, mention it in your pull request.

The developer tools are optional to install, but your change should pass them. Install them in a virtual environment:

```
python -m pip install -r requirements_dev.txt
```

Then check the files you changed, using your file's name in place of `bookbot.py`:

```
python -m black -l 79 --diff bookbot.py
python -m flake8 --ignore E251,E266,W391,W503 bookbot.py
```

The `black` command shows what it would change without changing it. Some existing files are not fully formatted yet. Fix the lines you wrote and leave the rest alone. For the same reason, do not run `make all` for a pull request, because it reformats every file.

## What a Good Pull Request Has

- One purpose, with no unrelated cleanup.
- A link to the issue, such as `Fixes #12`.
- Tests for the new behavior. For a bug, include a test that fails without your fix.
- Updated documentation, if the change affects what a user sees or does.
- Names and patterns that match the code around them.
- A short note on how you tested it, including your operating system and Python version.

## Using AI Tools

AI-assisted contributions are welcome, and are held to the same standard as any other.

- Say which tool you used, and roughly what for. It will not be held against you.
- Read every line before you submit it. You should be able to explain it, and you answer for it.
- Run the tests yourself. Do not rely on a tool saying that they pass.

## License

BookBot's code is under the MIT License. By submitting a contribution, you agree that it is provided under that license, and you confirm that you have the right to submit it.

Do not submit code copied from a source with an incompatible license, whether you or a tool copied it. The files in `data/` have their own terms, which are in `data/README`. If you add a data file, record where it came from and its license there.

## What to Expect

- Every line is read before anything is run, so small changes move faster.
- A new push restarts the review.
- This is a spare-time project, and replies may be slow.
- A good change may still be declined because it does not fit the project.

## Security Problems

Please do not open a public issue for a security problem. [Report it privately](https://github.com/LeamHall/bookbot/security/advisories/new) instead, with the steps to reproduce it.
