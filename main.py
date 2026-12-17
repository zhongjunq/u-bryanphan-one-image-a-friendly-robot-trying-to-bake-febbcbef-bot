#!/usr/bin/env python3
"""Write the entry picture to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

The picture ships in this repository as entry.png (drawn by compose.py);
this program validates it and copies it out byte for byte, so repeated
runs are identical. Standard library only.
"""
import os
import shutil
import struct
import sys

MAX_BYTES = 1024 * 1024  # 1 MiB


def check_png(path):
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError("entry.png is %dx%d, expected 1024x1024"
                         % (width, height))
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB limit" % size)
    return size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    size = check_png(src)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != size:
        raise IOError("copied entry.png has the wrong size")
    print("wrote %s (%d bytes, 1024x1024)" % (dst, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
