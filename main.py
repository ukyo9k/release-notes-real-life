#!/usr/bin/env python3
"""Release Notes From Real Life — one brutally honest changelog line.

Writes the entry to /output/entry.txt and verifies what was written.
Python 3 standard library only.
"""

import hashlib
import os
import sys

ENTRY = (
    "v0.0.1 \u2014 Gym membership: auto-renew on, visits 0. "
    "Known issue: 'starting Monday' has sat in the backlog since 2021."
)

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 160


def digest(text: str) -> str:
    """sha256 of the entry text as it will be written (with trailing newline)."""
    return sha256_hex((text + "\n").encode("utf-8"))


def validate(text: str) -> None:
    """Check the entry against the competition gate."""
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(text)}"
        )
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    # Reject control characters (other than none allowed here): a changelog
    # line must be printable text, not hidden control bytes.
    bad = [c for c in text if ord(c) < 0x20 or ord(c) == 0x7F]
    if bad:
        raise ValueError(
            f"entry contains control characters: {[hex(ord(c)) for c in bad]}"
        )
    # UTF-8 round-trip: encoding then decoding must give back the same text.
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry is not valid UTF-8 text")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_written(path: str, expected_text: str) -> str:
    """Re-read the written file and confirm it matches the entry exactly.

    Returns the sha256 hex digest of the file bytes.
    """
    with open(path, "rb") as f:
        raw = f.read()
    decoded = raw.decode("utf-8")
    expected_bytes = (expected_text + "\n").encode("utf-8")
    if raw != expected_bytes:
        raise ValueError(
            f"written file differs from entry: {len(raw)} bytes on disk, "
            f"{len(expected_bytes)} bytes expected"
        )
    if decoded.rstrip("\n") != expected_text:
        raise ValueError("written file content does not match entry text")
    return sha256_hex(raw)


def main() -> int:
    validate(ENTRY)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTRY + "\n")
    written_digest = verify_written(OUTPUT_PATH, ENTRY)
    assert written_digest == digest(ENTRY), "digest mismatch between helpers"
    print(f"Wrote {OUTPUT_PATH}")
    print(f"Characters: {len(ENTRY)}")
    print(f"Bytes: {len((ENTRY + chr(10)).encode('utf-8'))}")
    print(f"sha256: {written_digest}")
    print(f"Entry: {ENTRY}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
