"""Wallet Horoscopes for Next Week — make.fun entry.

Writes a single horoscope line (at most 20 words) forecasting the
week ahead for a crypto wallet, to $MAKEFUN_OUTPUT_DIR/entry.txt.

Pure Python standard library only. Deterministic, no network.
"""

import os
import sys
import tempfile

LINE = "The stars say your wallet meets a tall, dark stranger: a gas fee in a trench coat, holding your rent."


def problems(text):
    """Return a list of problems with *text*, empty when it is valid."""
    found = []
    if not text or not text.strip():
        found.append("empty")
    if len(text) > 140:
        found.append("too long: %d chars (max 140)" % len(text))
    if len(text.split()) > 20:
        found.append("too many words: %d (max 20)" % len(text.split()))
    if "\n" in text or "\r" in text:
        found.append("contains newline")
    if "http://" in text or "https://" in text or "www." in text:
        found.append("contains link")
    return found


def write_entry(out_dir):
    """Validate LINE and write it (plus a trailing newline) to entry.txt."""
    bad = problems(LINE)
    if bad:
        raise ValueError("invalid line: " + "; ".join(bad))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = (LINE + "\n").encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        back = handle.read()
    if back != data:
        raise IOError("round-trip mismatch writing %s" % path)
    return path


def check():
    """Print counts, verify the line on disk, and report CHECK OK/FAILED."""
    print("chars: %d" % len(LINE))
    print("words: %d" % len(LINE.split()))
    print("line: %s" % LINE)
    bad = problems(LINE)
    if bad:
        print("CHECK FAILED: " + "; ".join(bad))
        return 1
    here = os.path.dirname(os.path.abspath(__file__))
    horoscope_path = os.path.join(here, "horoscope.txt")
    with open(horoscope_path, "rb") as handle:
        disk = handle.read()
    if disk != (LINE + "\n").encode("utf-8"):
        print("CHECK FAILED: horoscope.txt does not match LINE")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        path = write_entry(tmp)
        with open(path, "rb") as handle:
            back = handle.read()
        if back != (LINE + "\n").encode("utf-8"):
            print("CHECK FAILED: round-trip mismatch")
            return 1
    print("CHECK OK")
    return 0


def main(argv):
    if "--check" in argv:
        return check()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = write_entry(out_dir)
    print("wrote %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
