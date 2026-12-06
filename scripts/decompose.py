#!/usr/bin/env python3
"""Split inline CSS and JavaScript blocks out of a standalone GUST HTML file."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PATTERN = re.compile(r"<(style|script)\b([^>]*)>(.*?)</\1\s*>", re.I | re.S)
ATTR = re.compile(r"""([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)

def attrs(text: str) -> dict[str, str]:
    return {m.group(1).lower(): next(v for v in m.groups()[1:] if v is not None) for m in ATTR.finditer(text)}

def load_source(value: str) -> str:
    if value.startswith(("https://", "http://")):
        req = Request(value, headers={"User-Agent": "GUST-Decomp/1.0"})
        with urlopen(req, timeout=90) as response:
            return response.read().decode("utf-8-sig")
    return Path(value).read_text(encoding="utf-8-sig")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default="https://raw.githubusercontent.com/CJTG999/GUST/main/index.html")
    args = parser.parse_args()
    html = load_source(args.input)
    css_dir, js_dir = SRC / "css", SRC / "js"
    css_dir.mkdir(parents=True, exist_ok=True)
    js_dir.mkdir(parents=True, exist_ok=True)
    for folder in (css_dir, js_dir):
        for old in folder.glob("block-*"):
            old.unlink()

    manifest = []
    counters = {"style": 0, "script": 0}
    pieces = []
    cursor = 0
    for match in PATTERN.finditer(html):
        kind = match.group(1).lower()
        opening_attrs = match.group(2)
        body = match.group(3)
        parsed = attrs(opening_attrs)

        if kind == "style":
            if parsed.get("type", "text/css").lower() not in ("text/css", ""):
                continue
            ext, folder = "css", css_dir
        else:
            if "src" in parsed:
                continue
            script_type = parsed.get("type", "").lower().split(";")[0].strip()
            if script_type not in ("", "module", "text/javascript", "application/javascript", "text/ecmascript", "application/ecmascript"):
                continue
            ext, folder = "js", js_dir

        counters[kind] += 1
        filename = f"block-{counters[kind]:03d}.{ext}"
        (folder / filename).write_text(body, encoding="utf-8")
        marker = f"<!-- GUST_DECOMP_{kind.upper()}_{counters[kind]:03d} -->"
        pieces.append(html[cursor:match.start()])
        pieces.append(marker)
        cursor = match.end()
        manifest.append({
            "marker": marker,
            "kind": kind,
            "file": f"src/{ext}/{filename}",
            "open_tag": f"<{match.group(1)}{opening_attrs}>",
            "close_tag": f"</{match.group(1)}>",
        })
    pieces.append(html[cursor:])
    if not manifest:
        raise SystemExit("No inline CSS or JavaScript blocks were found; refusing to create an empty source layout.")

    SRC.mkdir(exist_ok=True)
    (SRC / "template.html").write_text("".join(pieces), encoding="utf-8")
    (SRC / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Extracted {counters['style']} CSS blocks and {counters['script']} JavaScript blocks.")

if __name__ == "__main__":
    main()
