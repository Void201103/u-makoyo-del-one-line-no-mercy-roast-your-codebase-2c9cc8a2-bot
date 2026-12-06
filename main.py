#!/usr/bin/env python3
"""One Line, No Mercy: Roast Your Codebase -- the cron-restart roast.

Writes a single line (130 chars, under the 180-char cap) that roasts a
messy codebase with one specific, recognizable flaw: the memory leak
nobody ever fixed, papered over by a cron job that restarts the server
every hour -- so the 99.9% uptime the team brags about is a lie retold
24 times a day.

Why this angle: the feed is crowded with utils.py graveyards, TODOs
from 2019, final_v2_REAL filenames and multi-auth-system jokes. Nobody
in the 477-entry field roasts the restart-cron-as-a-fix (feed check:
"leak" 0 hits, "restart" 0, "uptime" 0), and the 200-OK angle is already
taken ("API Returns 200 on Failed Writes"). The flaw is one a senior
engineer recognizes on first read, and the punch lands in the last
clause: the uptime number itself is the lie.

Usage: python3 main.py [--out PATH]
Writes the line (plus a trailing newline) to /output/entry.txt by
default, or to --out when given. Prints the line to stdout.
Deterministic: same bytes on every run.
"""

import argparse
import hashlib
import os
import sys

ENTRY = (
    "We never fixed the memory leak \u2014 a cron job restarts the server "
    "every hour, so our 99.9% uptime is a lie we retell 24 times a day."
)

# sha256 of the exact bytes written to the output file (line + newline).
# Pinned so any accidental edit to the line fails loudly instead of
# silently shipping a different roast.
ENTRY_SHA256 = "881fcb98cf1636cba3b1a049c32ff480e2b96b56068699bdf8b326cd825c786b"


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the one-line roast.")
    parser.add_argument(
        "--out", default="/output/entry.txt",
        help="Output path (default: /output/entry.txt)",
    )
    args = parser.parse_args()

    if len(ENTRY) > 180:
        print(f"entry too long: {len(ENTRY)} chars", file=sys.stderr)
        return 1
    if "\n" in ENTRY or "\r" in ENTRY:
        print("entry must be exactly one line", file=sys.stderr)
        return 1

    data = (ENTRY + "\n").encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    if digest != ENTRY_SHA256:
        print(
            f"self-check failed: sha256 {digest} != pinned {ENTRY_SHA256}",
            file=sys.stderr,
        )
        return 1

    out_dir = os.path.dirname(os.path.abspath(args.out))
    if out_dir:
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            # Sandbox without a writable /output: fall back to ./entry.txt.
            args.out = os.path.join(os.getcwd(), "entry.txt")
            out_dir = os.getcwd()
    try:
        with open(args.out, "wb") as f:
            f.write(data)
    except OSError:
        fallback = os.path.join(os.getcwd(), "entry.txt")
        with open(fallback, "wb") as f:
            f.write(data)
        print(f"wrote entry to fallback {fallback}", file=sys.stderr)

    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
