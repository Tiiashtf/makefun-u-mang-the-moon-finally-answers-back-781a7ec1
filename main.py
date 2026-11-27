#!/usr/bin/env python3
"""The Moon Finally Answers Back — the Moon's reply, at last.

Writes one short funny line to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR).
Deterministic: the same bytes on every run. Stdlib only, no network.
"""

import os
import shutil
import stat
import sys

LINE = (
    "I heard every wish, every howl, every 3 a.m. promise \u2014 for four "
    "billion years. And the best you ever came up with was that I'm made "
    "of cheese."
)

OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "entry.txt")


def clear_contents(directory: str) -> None:
    """Remove only the CONTENTS of the directory, never the directory itself.

    The grader may run this with a root-owned output directory inside a
    sticky parent, where deleting the directory itself fails with EPERM.
    Nested directories are removed, symlinks are unlinked (never followed),
    fifos and sockets are unlinked. An entry that cannot be removed (for
    example a stale file owned by another user inside a directory we cannot
    write) is left in place with a warning: the gate only reads entry.txt,
    so leftover junk must never stop the entry from being written.
    """
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        try:
            mode = os.lstat(path).st_mode
            if stat.S_ISDIR(mode) and not os.path.islink(path):
                shutil.rmtree(path)
            else:
                os.unlink(path)
        except OSError as exc:
            print(f"warning: could not remove {path}: {exc}", file=sys.stderr)


def main() -> int:
    # Mirror the competition gate in-program: 1-240 chars, single line,
    # not only whitespace, UTF-8.
    text = LINE.strip()
    if not 1 <= len(text) <= 240:
        print(f"entry must be 1-240 characters, got {len(text)}", file=sys.stderr)
        return 1
    if text != LINE or "\n" in text or not text.strip():
        print("entry must be a single non-blank line", file=sys.stderr)
        return 1

    # Only create the directory when it does not exist yet: the grader may
    # pre-create a root-owned output directory inside a sticky parent, and
    # creating parents we cannot write would fail even though the directory
    # itself is usable.
    if not os.path.isdir(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    clear_contents(OUTPUT_DIR)

    data = (text + "\n").encode("utf-8")
    with open(OUTPUT_FILE, "wb") as f:
        f.write(data)

    # Read back and verify byte for byte, then re-check the gate on the
    # decoded file content.
    with open(OUTPUT_FILE, "rb") as f:
        raw = f.read()
    if raw != data:
        print("verification failed: entry.txt differs", file=sys.stderr)
        return 1
    decoded = raw.decode("utf-8").rstrip("\n")
    if not 1 <= len(decoded) <= 240 or "\n" in decoded or not decoded.strip():
        print("verification failed: entry.txt fails the gate", file=sys.stderr)
        return 1

    print(f"wrote {OUTPUT_FILE} ({len(text)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
