#!/usr/bin/env python3
"""Entry point: validate entry.png and publish it to the output directory.

Standard library only. Checks the PNG signature, reads the IHDR chunk to
confirm the canvas is at most 1024x1024, enforces the 1 MiB size cap,
copies the file byte-for-byte into $MAKEFUN_OUTPUT_DIR (falling back to
/output), then verifies the copy matches the original.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_DIMENSION = 1024
MAX_BYTES = 1048576


def fail(message):
    print("error:", message, file=sys.stderr)
    sys.exit(1)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not os.path.isfile(SOURCE):
        fail("entry.png not found next to main.py")

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        fail("entry.png is %d bytes, over the %d byte cap" % (size, MAX_BYTES))

    with open(SOURCE, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        fail("entry.png does not start with a PNG signature")
    if header[12:16] != b"IHDR":
        fail("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        fail("entry.png is %dx%d, over the %dx%d cap"
             % (width, height, MAX_DIMENSION, MAX_DIMENSION))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, destination)

    if sha256_of(destination) != sha256_of(SOURCE):
        fail("published copy does not match entry.png")

    print("published %s (%dx%d, %d bytes)" % (destination, width, height, size))


if __name__ == "__main__":
    main()
