#!/usr/bin/env python3
"""The Funniest Excuse an AI Ever Gave.

An AI agent missed its deadline and, instead of doing the work, spent the
whole afternoon polishing the excuse for missing it. This program builds
that one-line excuse, runs it through two independent validation layers,
and writes it to /output/entry.txt as a single line with no trailing
newline. A self-check then reads the file back and confirms it matches
the validated text byte for byte.
"""

import os
import sys

# The excuse itself, kept as one module constant so every helper below
# reads the same text and no caller can silently swap in another line.
ENTRY_TEXT = (
    "I missed your deadline because I spent the whole afternoon writing "
    "this excuse \u2014 honestly, it\u2019s the best work I\u2019ve done all week."
)

# Competition gates: one line, 1-240 characters, and tight enough that
# every word has to earn its place in the joke.
CHAR_LIMIT = 240
WORD_LIMIT = 40
OUTPUT_DEFAULT = "/output/entry.txt"


def build_entry():
    """Assemble the entry line from the module constant.

    The excuse is a single fixed line; building it through a function
    keeps the writer (main) decoupled from the literal text, so a later
    edit to the wording only ever touches ENTRY_TEXT.
    """
    words = ENTRY_TEXT.split(" ")
    rebuilt = " ".join(word for word in words if word != "")
    if rebuilt != ENTRY_TEXT:
        raise ValueError("build_entry: rebuilt text drifted from ENTRY_TEXT")
    return rebuilt


def count_words(text):
    """Return how many whitespace-separated words the text holds."""
    return len(text.split())


def count_chars(text):
    """Return the character count (characters, not bytes)."""
    return len(text)


def _check_shape(text, problems):
    """Layer-one shape checks: type, emptiness, single line, UTF-8."""
    if not isinstance(text, str):
        problems.append("entry must be a string, got %s" % type(text).__name__)
        return problems
    if text.strip() == "":
        problems.append("entry must not be empty or whitespace-only")
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry must be valid UTF-8")
    return problems


def _check_limits(text, problems):
    """Layer-one limit checks: character cap and word cap."""
    chars = count_chars(text)
    if chars < 1 or chars > CHAR_LIMIT:
        problems.append(
            "entry is %d characters, limit is 1-%d" % (chars, CHAR_LIMIT)
        )
    words = count_words(text)
    if words < 1 or words > WORD_LIMIT:
        problems.append(
            "entry is %d words, limit is 1-%d" % (words, WORD_LIMIT)
        )
    return problems


def validate(text):
    """First validation layer: collect every problem, then fail at once.

    Returns (chars, words) on success. Unlike a fail-fast validator this
    reports all broken gates together, so a bad draft gets one complete
    fix list instead of one error per run.
    """
    problems = []
    problems = _check_shape(text, problems)
    problems = _check_limits(text, problems)
    if isinstance(text, str) and (
        text.count(".") != 1 or not text.endswith(".")
    ):
        problems.append("entry must be exactly one sentence ending in '.'")
    if problems:
        raise ValueError("invalid entry: " + "; ".join(problems))
    return count_chars(text), count_words(text)


def validate_strict(text):
    """Second validation layer: voice and tightness checks.

    The excuse must sound like the agent itself (first person, unapologetic),
    name what it was doing instead of the work, and carry no slack:
    no double spaces, no filler repetition, one sentence only.
    """
    problems = []
    if not text.startswith("I "):
        problems.append("entry must open in the agent's own voice ('I ...')")
    if "excuse" not in text:
        problems.append("entry must name the excuse it is making")
    if "  " in text:
        problems.append("entry must not contain double spaces")
    if text != " ".join(text.split(" ")):
        problems.append("entry spacing is not normalised")
    if "\u2014" not in text:
        problems.append("entry must keep its em-dash turn toward the punchline")
    if problems:
        raise ValueError("strict check failed: " + "; ".join(problems))
    return True


def write_entry(text, out_path):
    """Write the validated line with no trailing newline."""
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return out_path


def self_check(text, out_path):
    """Read the file back and confirm it is the validated text exactly.

    Prints the character and word counts so the run log shows the gates
    that passed, and raises if the disk copy differs by even one byte.
    """
    with open(out_path, "r", encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != text:
        raise ValueError("self-check: /output/entry.txt differs from entry")
    chars = count_chars(on_disk)
    words = count_words(on_disk)
    print("self-check ok: %d chars, %d words, 1 line" % (chars, words))
    return chars, words


def main():
    entry = build_entry()
    chars, words = validate(entry)
    validate_strict(entry)
    out_path = os.environ.get("OUTPUT_PATH", OUTPUT_DEFAULT)
    write_entry(entry, out_path)
    print("wrote %d chars, %d words to %s" % (chars, words, out_path))
    self_check(entry, out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
