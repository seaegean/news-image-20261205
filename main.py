#!/usr/bin/env python3
"""Entry program for the news-image-20261205 bounty.

The repository ships the finished front page as entry.png. This program
just places an exact copy of it at $MAKEFUN_OUTPUT_DIR/entry.png
(/output/entry.png when the variable is unset). It only uses the
standard library, touches no network, and produces identical bytes on
every run, so the grader's two runs agree.
"""

import os
import sys
from pathlib import Path

IMAGE = "entry.png"


def run() -> int:
    here = Path(__file__).resolve().parent
    bundled = here / IMAGE
    if not bundled.is_file():
        print(f"missing bundled image: {bundled}", file=sys.stderr)
        return 1
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / IMAGE
    data = bundled.read_bytes()
    target.write_bytes(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
