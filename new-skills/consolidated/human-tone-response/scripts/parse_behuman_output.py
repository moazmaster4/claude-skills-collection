#!/usr/bin/env python3
"""Parse Self / Mirror / Conscious Response sections from Show Mode output.

Behavior:
- Section headers are matched case-insensitively at the start of a stripped line.
  Accepted headers: "self", "mirror", "conscious response", "response".
  "conscious response" is checked before "response" so it is not truncated to the
  "response" prefix.
- Content before the first header is discarded.
- Unlabeled text after the last header is attributed to that section.
- Sections never present in the output are returned as empty strings, so callers can
  detect a malformed / quiet-mode reply instead of guessing.

Stdlib only. No dependencies.
"""

from __future__ import annotations

# Longest prefix first so "conscious response" wins over "response".
HEADERS = (
    ("response", "conscious response"),
    ("response", "response"),
    ("self", "self"),
    ("mirror", "mirror"),
)


def parse_behuman_output(text: str) -> dict:
    """Parse Self/Mirror/Response sections from model output."""
    sections = {"self": "", "mirror": "", "response": ""}
    current = None

    for line in text.split("\n"):
        lower = line.lower().strip()
        if not lower:
            if current:
                sections[current] += "\n"
            continue

        matched = False
        for key, prefix in HEADERS:
            if lower.startswith(prefix):
                current = key
                matched = True
                break

        if not matched and current:
            sections[current] += line + "\n"

    return {k: v.strip() for k, v in sections.items()}


if __name__ == "__main__":
    import json
    import sys

    raw = sys.stdin.read()
    print(json.dumps(parse_behuman_output(raw), indent=2))
