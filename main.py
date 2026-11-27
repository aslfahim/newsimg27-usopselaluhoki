#!/usr/bin/env python3
"""Deliver the finished poster for "POP! The World in One Day".

The poster itself is already rendered and committed as entry.png (the
PIL renderer gen_image.py is kept in the repo for reference but is never
run by the grader). This entrypoint uses only the standard library so it
works in a bare interpreter: it reads the PNG sitting next to this file,
checks the file really is a PNG of an acceptable size, and drops it into
the output directory the platform provides.
"""

import os
import shutil
import struct
import sys

# Platform limits for the image bounty.
MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_size(path):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if header[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png does not start with the PNG signature")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk where expected")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    size = os.path.getsize(source)
    if size <= 0 or size > MAX_BYTES:
        print(f"entry.png is {size} bytes; must be 1..{MAX_BYTES}", file=sys.stderr)
        return 1

    width, height = read_png_size(source)
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"entry.png is {width}x{height}; sides must be <= {MAX_SIDE}",
              file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, destination)

    copied = os.path.getsize(destination)
    if copied != size:
        print(f"copy incomplete: {copied} of {size} bytes", file=sys.stderr)
        return 1
    print(f"wrote {destination} ({width}x{height}) {copied} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
