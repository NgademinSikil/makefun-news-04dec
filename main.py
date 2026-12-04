#!/usr/bin/env python3
"""Copy the pre-rendered news image into the grader output directory.

The artwork itself is rendered locally ahead of time and stored as
``entry.png`` next to this script. This program does no drawing at all:
it simply checks the bundled image looks sane and places an exact copy
where the grader expects it, so both runs produce identical bytes.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

# PNG files always begin with this exact 8-byte marker.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Submission limits for the bundled image.
MAX_BYTES = 1_048_576
MAX_SIDE = 1024

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"


def source_path() -> Path:
    """Locate the bundled image beside this script."""
    return Path(__file__).resolve().parent / SOURCE_NAME


def destination_dir() -> Path:
    """Read the grader output directory, defaulting to /output."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(raw) if raw else Path("/output")


def png_dimensions(data: bytes):
    """Return (width, height) parsed from the IHDR chunk, or None.

    The layout is: 8-byte signature, then a 4-byte length, the 4-byte
    "IHDR" tag, then 13 bytes of header data starting with width and
    height as big-endian unsigned 32-bit integers.
    """
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        return None
    tag = data[12:16]
    if tag != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def sanity_report(data: bytes) -> list[str]:
    """Collect human-readable problems with the bundled image."""
    issues: list[str] = []
    if data[:8] != PNG_MAGIC:
        issues.append("source is not a PNG file (bad signature)")
    if len(data) > MAX_BYTES:
        issues.append(
            f"source is {len(data)} bytes, over the {MAX_BYTES} byte limit"
        )
    size = png_dimensions(data)
    if size is None:
        if data[:8] == PNG_MAGIC:
            issues.append("could not read image dimensions from IHDR")
    else:
        width, height = size
        if width > MAX_SIDE or height > MAX_SIDE:
            issues.append(
                f"image is {width}x{height} pixels, but each side "
                f"must be at most {MAX_SIDE}"
            )
    return issues


def main() -> int:
    src = source_path()
    if not src.is_file():
        print(f"error: bundled image not found: {src}", file=sys.stderr)
        return 1

    blob = src.read_bytes()
    for problem in sanity_report(blob):
        print(
            f"warning: {problem} — the image will still be copied as-is",
            file=sys.stderr,
        )

    out_dir = destination_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out_dir / DEST_NAME)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
