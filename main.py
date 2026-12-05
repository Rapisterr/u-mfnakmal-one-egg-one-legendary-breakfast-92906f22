"""One Egg, One Legendary Breakfast -- entry runner.

Copies the dish photograph (dish.png, committed beside this file) to
/output/entry.png and verifies it against the bounty gate before and
after the copy: a whole PNG, at most 1024x1024 pixels, at most 1 MiB.

The only file this program writes is /output/entry.png. It reads the
dish from its own directory (never from the working directory), so it
runs unchanged from a read-only checkout.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "dish.png"
DEST = Path("/output/entry.png")
EXPECTED_SHA256 = "e8c431847381c1f2a7aaee5b4f36c6bbede8159ba2b387af7319272975afddff"
MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a PNG's IHDR chunk, or fail."""
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def verify(data: bytes) -> tuple[int, int, str]:
    """Check the gate: whole PNG, within 1024x1024, within 1 MiB, right bytes."""
    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"image {width}x{height} exceeds {MAX_DIM}x{MAX_DIM}")
    if len(data) > MAX_BYTES:
        raise ValueError(f"image {len(data)} bytes exceeds {MAX_BYTES}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("sha256 mismatch")
    return width, height, digest


def main() -> int:
    data = SOURCE.read_bytes()
    width, height, digest = verify(data)
    os.makedirs(DEST.parent, exist_ok=True)
    DEST.write_bytes(data)
    check = DEST.read_bytes()
    if check != data:
        raise ValueError("copied file differs from the source dish")
    out_width, out_height, out_digest = verify(check)
    print(f"dish: {width}x{height} px, {len(data)} bytes, sha256 {digest}")
    print(f"wrote {DEST} ({out_width}x{out_height} px, {len(check)} bytes)")
    print("copy verified byte-for-byte against the source dish")
    print("entry valid: PNG within the 1024x1024 / 1 MiB gate")
    return 0


if __name__ == "__main__":
    sys.exit(main())
