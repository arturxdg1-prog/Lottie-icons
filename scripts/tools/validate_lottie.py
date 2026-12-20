#!/usr/bin/env python3
"""Validate the 100 primary Lottie exports in this repository."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STYLES = ("silver", "crystal")
EXPECTED_COUNT = 50
EXPECTED = {"w": 512, "h": 512, "fr": 60, "ip": 0, "op": 73}


def main() -> int:
    errors: list[str] = []
    total = 0

    for style in STYLES:
        folder = ROOT / "lottie" / style
        files = sorted(folder.glob("*.json"))
        if len(files) != EXPECTED_COUNT:
            errors.append(
                f"{folder.relative_to(ROOT)}: expected {EXPECTED_COUNT} JSON files, found {len(files)}"
            )

        for path in files:
            total += 1
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
                continue

            for key, value in EXPECTED.items():
                if data.get(key) != value:
                    errors.append(
                        f"{path.relative_to(ROOT)}: expected {key}={value}, got {data.get(key)!r}"
                    )

    if errors:
        print("Lottie validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Validated {total} Lottie files across {len(STYLES)} styles.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
