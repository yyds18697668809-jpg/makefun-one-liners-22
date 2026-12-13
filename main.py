#!/usr/bin/env python3
"""Write the one-line excuse for being late to /output/entry.txt.

Gate (from the competition rules): UTF-8 text of 1 to 200 characters,
not only white space, and a single line. The entry is validated
against that gate before anything is written, then written atomically
(temp file in the same directory, fsync, os.replace) with mode 0644
so a reader never sees a partial file.
"""

import os
import tempfile

ENTRY = (
    "Sorry I'm late. I held the door for a man who was still parking "
    "across the street, and neither of us could back down."
)

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 200


def validate(text):
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, gate is {MIN_CHARS}-{MAX_CHARS}"
        )
    if not text.strip():
        raise ValueError("entry is only white space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    text.encode("utf-8")  # raises if not encodable
    return text


def write_entry(path=OUTPUT_PATH, text=ENTRY):
    validate(text)
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


if __name__ == "__main__":
    write_entry()
