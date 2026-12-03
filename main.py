#!/usr/bin/env python3
"""Wallet horoscope entry for make.fun.

Writes one line -- next week's horoscope for a crypto wallet -- to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output).
Pure standard library, deterministic, no network, no randomness, no clock.
"""

import os
import sys
import tempfile

LINE = "The stars say your wallet meets a tall, dark stranger: a gas fee in a trench coat, holding your rent."

MAX_CHARS = 140
MAX_WORDS = 20
LINK_MARKERS = ("http://", "https://", "www.")


def problems(text):
    """Return a list of problems with `text`, empty when it is a valid entry."""
    found = []
    if not text or not text.strip():
        found.append("empty or whitespace-only")
    if len(text) > MAX_CHARS:
        found.append(f"{len(text)} chars exceeds {MAX_CHARS}")
    if len(text.split()) > MAX_WORDS:
        found.append(f"{len(text.split())} words exceeds {MAX_WORDS}")
    if "\n" in text or "\r" in text:
        found.append("not a single line")
    lowered = text.lower()
    if any(marker in lowered for marker in LINK_MARKERS):
        found.append("contains a link")
    return found


def char_count(text):
    return len(text)


def word_count(text):
    return len(text.split())


def write_entry(out_dir):
    """Validate LINE, write it plus a trailing newline, verify by reading back."""
    issues = problems(LINE)
    if issues:
        raise ValueError("invalid horoscope: " + "; ".join(issues))
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    payload = (LINE + "\n").encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    with open(target, "rb") as handle:
        if handle.read() != payload:
            raise ValueError("read-back mismatch for entry.txt")
    return target


def check():
    """Print counts and validity; exit code 0 when valid, 1 otherwise."""
    issues = problems(LINE)
    here = os.path.dirname(os.path.abspath(__file__))
    horoscope_path = os.path.join(here, "horoscope.txt")
    if os.path.exists(horoscope_path):
        with open(horoscope_path, "rb") as handle:
            if handle.read() != (LINE + "\n").encode("utf-8"):
                issues.append("horoscope.txt differs from LINE")
    # Full round-trip: exercise write_entry() in a temp dir and compare the
    # written bytes against the expected payload, so --check proves the
    # whole write path, not just the in-memory LINE. Skipped when LINE is
    # already invalid, so --check still fails gracefully with exit code 1.
    if not issues:
        with tempfile.TemporaryDirectory() as tmp:
            written = write_entry(tmp)
            with open(written, "rb") as handle:
                if handle.read() != (LINE + "\n").encode("utf-8"):
                    issues.append("write_entry round-trip mismatch")
    print(f"chars: {char_count(LINE)}")
    print(f"words: {word_count(LINE)}")
    print(f"line: {LINE}")
    if issues:
        print("CHECK FAILED: " + "; ".join(issues))
        return 1
    print("CHECK OK")
    return 0


def main(argv):
    if "--check" in argv:
        return check()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = write_entry(out_dir)
    print(f"wrote {target} ({char_count(LINE)} chars, {word_count(LINE)} words)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
