#!/usr/bin/env python3
"""Entry program for the news-image-20261205 bounty.

The repository ships the finished front page as entry.png. This program
just places an exact copy of it at $MAKEFUN_OUTPUT_DIR/entry.png
(/output/entry.png when the variable is unset). It only uses the
standard library, touches no network, and produces identical bytes on
every run, so the grader's two runs agree.
"""

import hashlib
import os
import sys
import tempfile
from pathlib import Path

IMAGE = "entry.png"
JPEG_MAGIC = b"\xff\xd8\xff"


def _fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def run() -> int:
    here = Path(__file__).resolve().parent
    bundled = here / IMAGE
    if not bundled.is_file():
        return _fail(f"missing bundled image: {bundled}")
    try:
        data = bundled.read_bytes()
    except OSError as exc:
        return _fail(f"cannot read bundled image {bundled}: {exc}")
    if len(data) < 3 or data[:3] != JPEG_MAGIC:
        return _fail(f"bundled image {bundled} is not a JPEG (bad magic bytes)")
    digest = hashlib.sha256(data).hexdigest()

    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return _fail(f"cannot create output directory {target_dir}: {exc}")
    target = target_dir / IMAGE
    # Write atomically: a failed or interrupted write must never leave a
    # partial entry.png behind for the grader to read.
    try:
        fd, tmp_name = tempfile.mkstemp(
            prefix=".entry-", suffix=".png", dir=target_dir
        )
        try:
            with os.fdopen(fd, "wb") as tmp:
                tmp.write(data)
            written = Path(tmp_name).read_bytes()
            if len(written) != len(data) or (
                hashlib.sha256(written).hexdigest() != digest
            ):
                return _fail("written copy does not match bundled image")
            os.replace(tmp_name, target)
            # The grader reads /output as a different user, so the entry
            # file must be world-readable. tempfile.mkstemp creates the
            # temp file mode 0600 and os.replace preserves that mode.
            os.chmod(target, 0o644)
        except BaseException:
            try:
                Path(tmp_name).unlink(missing_ok=True)
            except OSError:
                pass
            raise
    except OSError as exc:
        return _fail(f"cannot write output image {target}: {exc}")
    # Post-write verification: the grader reads the output as a different
    # user, so confirm the file is world-readable (mode 0644). Fail loudly
    # instead of ever shipping an unreadable entry again.
    try:
        mode = target.stat().st_mode & 0o777
    except OSError as exc:
        return _fail(f"cannot stat output image {target}: {exc}")
    if mode != 0o644:
        return _fail(
            f"output image {target} has mode {mode:03o}, expected 0644"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
