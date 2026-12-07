#!/usr/bin/env python3
"""Assemble the standalone GUST HTML file from src/."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src"
OUTPUT = ROOT / "index.html"

def main():
    template = (SOURCE / "template.html").read_text(encoding="utf-8")
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, list):
        raise SystemExit("src/manifest.json must contain a list.")
    for entry in manifest:
        marker = entry["marker"]
        source_file = ROOT / entry["file"]
        if not source_file.is_file():
            raise SystemExit("Missing source file: " + entry["file"])
        count = template.count(marker)
        if count != 1:
            raise SystemExit("Expected exactly one marker " + marker + "; found " + str(count))
        source = source_file.read_text(encoding="utf-8")
        replacement = entry["open_tag"] + source
        if not replacement.endswith("\n"):
            replacement += "\n"
        replacement += entry["close_tag"]
        template = template.replace(marker, replacement, 1)
    OUTPUT.write_text(template, encoding="utf-8")
    print("Built index.html (" + format(OUTPUT.stat().st_size, ",") + " bytes)")

if __name__ == "__main__":
    try:
        main()
    except (KeyError, json.JSONDecodeError, OSError) as error:
        print("Build error: " + str(error), file=sys.stderr)
        raise SystemExit(1)
