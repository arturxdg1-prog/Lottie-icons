#!/usr/bin/env python3
"""Validate the core exported assets and preview files."""

from __future__ import annotations

import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STYLES = ("silver", "crystal")
EXPECTED_ICON_COUNT = 50
EXPECTED_LOTTIE = {"w": 512, "h": 512, "fr": 60, "ip": 0, "op": 73}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def main() -> int:
    errors: list[str] = []
    json_files = sorted(ROOT.rglob("*.json"))
    for path in json_files:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            fail(errors, f"Invalid JSON: {path.relative_to(ROOT)} ({exc})")

    for style in STYLES:
        primary_dir = ROOT / "lottie" / style
        primary_files = sorted(primary_dir.glob("*.json"))
        if len(primary_files) != EXPECTED_ICON_COUNT:
            fail(errors, f"{primary_dir.relative_to(ROOT)}: expected 50 files, found {len(primary_files)}")

        demo_dir = ROOT / "demo" / "icons" / ("crystal" if style == "crystal" else "")
        demo_files = sorted(demo_dir.glob("*.json"))
        if len(demo_files) != EXPECTED_ICON_COUNT:
            fail(errors, f"{demo_dir.relative_to(ROOT)}: expected 50 files, found {len(demo_files)}")

        demo_by_name = {p.name: p for p in demo_files}
        for path in primary_files:
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                continue
            for key, value in EXPECTED_LOTTIE.items():
                if data.get(key) != value:
                    fail(errors, f"{path.relative_to(ROOT)}: expected {key}={value}, got {data.get(key)!r}")

            demo_copy = demo_by_name.get(path.name)
            if demo_copy is None:
                fail(errors, f"Missing demo copy for {path.relative_to(ROOT)}")
            elif hashlib.sha256(path.read_bytes()).digest() != hashlib.sha256(demo_copy.read_bytes()).digest():
                fail(errors, f"Demo copy differs from primary export: {demo_copy.relative_to(ROOT)}")

        for view in ("front", "tilt"):
            png_dir = ROOT / "png" / style / view
            png_names = {p.stem for p in png_dir.glob("*.png")}
            lottie_names = {p.stem for p in primary_files}
            missing = sorted(lottie_names - png_names)
            extra = sorted(png_names - lottie_names)
            if missing or extra:
                fail(errors, f"PNG set mismatch in {png_dir.relative_to(ROOT)}: missing={missing}, extra={extra}")

    svg_files = sorted((ROOT / "svg").glob("*.svg"))
    for path in svg_files:
        try:
            ET.parse(path)
        except (OSError, ET.ParseError) as exc:
            fail(errors, f"Invalid SVG: {path.relative_to(ROOT)} ({exc})")

    if errors:
        print("Asset validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        f"Validated {len(json_files)} JSON files, {len(svg_files)} SVG files, "
        f"and 100 primary Lottie exports with matching demo copies and PNG previews."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
