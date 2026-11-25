#!/usr/bin/env python3
"""Hide the harness's [RECALL] block from an exported run of the memory explorer.

    python scripts/redact_recall.py assets/demo/<run>/data.json

A life with retrieval on is shown a [RECALL] block in each turn's prompt: lines the harness
computed from episodes/ about what the agent did here before. This removes it from what the
page shows of the run, in place:

  - the block itself, from each turn's prompt (the header line and the lines under it, up
    to the blank line that ends it);
  - the agent's own remarks about it, in the notes it wrote and the prompts that echo them,
    as `[…]`.

Notes that use the word for the agent's own memory ("Lava recalled(...)") are kept. Running
it again changes nothing.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

CUT = "[…]"
BLOCK = re.compile(r"\[RECALL\][^\n]*\n(?:[^\n]+\n)*\n")
REMARKS = [
    re.compile(r"Harness recall attack nochange is misleading:[^.]*\."),
    re.compile(r",? (?:ignore )?inaccurate attack recall"),
    re.compile(r" ?despite ?RECALL ?claim ?nothing"),
    re.compile(r" despite unchanged inventory recall"),
]


def redact(value, prompt=False):
    if isinstance(value, str):
        if prompt:
            value = BLOCK.sub("", value)
        for pat in REMARKS:
            value = pat.sub(CUT, value)
        return value
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, dict):
        return {k: redact(v, prompt=k == "prompt") for k, v in value.items()}
    return value


def main():
    path = Path(sys.argv[1])
    data = redact(json.loads(path.read_text(encoding="utf-8")))
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    path.write_text(blob, encoding="utf-8")
    left = len(re.findall(r"\[RECALL|harness recall|(?<!\w)recall(?!ed)", blob, re.I))
    print(f"{path}: {left} mentions left")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
