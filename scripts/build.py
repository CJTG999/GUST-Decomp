#!/usr/bin/env python3
"""Reassemble the editable GUST source into the standalone root index.html."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

def main() -> None:
    template_path = SRC / "template.html"
    manifest_path = SRC / "manifest.json"
    if not template_path.exists() or not manifest_path.exists():
        raise SystemExit("Editable source is missing. Run scripts/decompose.py first.")
    html = template_path.read_text(encoding="utf-8")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for item in manifest:
        marker = item["marker"]
        asset_path = ROOT / item["file"]
        if not asset_path.is_file():
            raise SystemExit(f"Missing source block: {item['file']}")
        if html.count(marker) != 1:
            raise SystemExit(f"Expected exactly one marker for {marker}")
        content = asset_path.read_text(encoding="utf-8")
        replacement = item["open_tag"] + content + item["close_tag"]
        html = html.replace(marker, replacement, 1)
    if "GUST_DECOMP_" in html:
        raise SystemExit("Unresolved GUST source marker remains in the template.")
    output = ROOT / "index.html"
    output.write_text(html, encoding="utf-8", newline="")
    print(f"Built {output} ({output.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()
