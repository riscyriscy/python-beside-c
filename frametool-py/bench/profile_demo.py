"""A byte stream for a profiler to measure: make it, then decode it with frametool's FrameSplitter.

    python bench/profile_demo.py make capture.bin
    python -m cProfile -s tottime bench/profile_demo.py decode capture.bin

20,000 COBS frames, each ended by 0x00. Run from frametool-py with PYTHONPATH=src.
"""

import random
import sys
from pathlib import Path

from frametool import cobs
from frametool.link import FrameSplitter
from frametool.protocol import Frame

FRAMES = 20_000


def make(path: Path) -> None:
    rng = random.Random(1)
    out = bytearray()
    for seq in range(FRAMES):
        payload = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 33)))
        frame = Frame(type=rng.randrange(1, 5), seq=seq & 0xFF, payload=payload)
        out += cobs.encode(frame.to_bytes()) + b"\x00"
    path.write_bytes(out)
    print(f"wrote {len(out)} bytes")


def decode(path: Path) -> None:
    splitter = FrameSplitter()
    count = sum(1 for _ in splitter.feed(path.read_bytes()))
    print(f"{count} frames, {splitter.stats.bad_crc} bad CRC")


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[1] not in ("make", "decode"):
        sys.exit("usage: profile_demo.py make|decode FILE")
    {"make": make, "decode": decode}[sys.argv[1]](Path(sys.argv[2]))


if __name__ == "__main__":
    main()
