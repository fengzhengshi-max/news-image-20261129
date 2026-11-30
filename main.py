#!/usr/bin/env python3
"""Entry point for the news-image-20261129 bounty (program/v1).

Copies the pre-drawn front page (entry.png, built by draw.py in this
same repository) to $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
and verifies it before writing: PNG magic bytes and a 1024x1024 IHDR.

Standard library only. No network, no randomness, no timestamps:
two runs write byte-identical output.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
EXPECTED_W, EXPECTED_H = 1024, 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def check_png(path):
    """Return (width, height) after verifying magic + IHDR, else raise."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file: bad magic bytes")
    if head[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        raise ValueError(
            "expected %dx%d, got %dx%d"
            % (EXPECTED_W, EXPECTED_H, width, height)
        )
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    with open(SRC, "rb") as fh:
        data = fh.read()
    if data[:8] != PNG_MAGIC:
        raise ValueError("entry.png: bad PNG magic bytes")
    width, height = check_png(SRC)
    if len(data) > 1048576:
        raise ValueError("entry.png is %d bytes, over the 1 MiB limit"
                         % len(data))
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    digest = hashlib.sha256(data).hexdigest()
    with open(dest, "rb") as fh:
        written = fh.read()
    if hashlib.sha256(written).hexdigest() != digest:
        raise ValueError("written file failed re-read check")
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (dest, width, height, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
