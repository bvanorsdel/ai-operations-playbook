"""Find phrases that too many messages share.

    python sameness.py sample/messages.csv
    python sameness.py sample/messages.csv --share 0.2

Grading one message at a time cannot show that they all sound alike. This looks
across the whole set and lists any phrase of two to seven words that turns up in a large
share of it, ignoring punctuation and capital letters. It counts exact wording only, so
five versions of one tired line can slip through. Read the messages too. It needs spaces
between words, so it does not suit languages such as Chinese or Thai.
"""
import argparse
import csv
import math
import re
import sys
from collections import defaultdict
from fractions import Fraction

SHORTEST, LONGEST = 2, 7


def words(text):
    return re.findall(r"[^\W_]+(?:'[^\W_]+)?", text.lower().replace("\u2019", "'"))


def needed(total, share, at_least):
    """How many messages must contain a phrase before it is reported."""
    return max(at_least, math.ceil(Fraction(str(share)) * total))


def shared_phrases(texts, share=0.25, at_least=3):
    """[(phrase, number of texts)], most common first, longest form only."""
    found = defaultdict(set)
    for index, text in enumerate(texts):
        # A phrase never runs from the end of one sentence into the next.
        for sentence in re.split(r"[.!?;:\n]+(?=\s|$)", text):
            tokens = words(sentence)
            for size in range(SHORTEST, LONGEST + 1):
                for start in range(len(tokens) - size + 1):
                    found[" ".join(tokens[start:start + size])].add(index)
    limit = needed(len(texts), share, at_least)
    common = {phrase: seen for phrase, seen in found.items() if len(seen) >= limit}
    # Drop "worth a quick" when "worth a quick look" covers the same messages.
    longest = [
        phrase for phrase, seen in common.items()
        if not any(phrase != other and f" {phrase} " in f" {other} " and common[other] == seen for other in common)
    ]
    return sorted(((phrase, len(common[phrase])) for phrase in longest), key=lambda pair: (-pair[1], pair[0]))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Find phrases that too many messages share.")
    parser.add_argument("sheet")
    parser.add_argument("--share", type=float, default=0.25, help="report a phrase found in this share of messages")
    parser.add_argument("--at-least", type=int, default=3, metavar="N", help="and in at least N messages")
    options = parser.parse_args(argv)
    if not 0 < options.share <= 1 or options.at_least < 2:
        parser.error("--share must be above 0 and at most 1, and --at-least must be 2 or more")
    try:
        with open(options.sheet, encoding="utf-8-sig", newline="") as source:
            sheet = csv.DictReader(source, strict=True)
            rows = list(sheet)
        if len(set(sheet.fieldnames or [])) != len(sheet.fieldnames or []):
            raise ValueError("two columns have the same name")
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError("it is empty, or a row does not match the heading")
        texts = [row["text"] for row in rows]
    except KeyError:
        print("Cannot read the sheet: it has no 'text' column.", file=sys.stderr)
        return 1
    except (OSError, ValueError, csv.Error) as error:
        print(f"Cannot read the sheet: {error}", file=sys.stderr)
        return 1
    phrases = shared_phrases(texts, options.share, options.at_least)
    for phrase, count in phrases:
        print(f"{count:>4} of {len(texts)}  {phrase}")
    if not phrases:
        limit = needed(len(texts), options.share, options.at_least)
        print(f"No phrase appears in {limit} or more of the {len(texts)} messages.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows can't print every symbol otherwise
    sys.exit(main())
