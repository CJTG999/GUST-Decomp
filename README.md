# GUST Decomp

Editable GUST source and generated standalone build.

## Build

Run `python tools/build.py` from the repository root. It assembles src/template.html using the ordered entries in src/manifest.json and writes the standalone result to index.html.

GitHub Actions performs this build when src/, tools/, or the workflow changes, then commits an updated index.html when needed.

## Layout

- index.html — generated standalone GUST file; do not edit directly.
- src/template.html — HTML shell with insertion markers.
- src/manifest.json — ordered marker-to-file mapping and wrapper tags.
- src/scripts/app.js — GUST application logic.
- src/scripts/runtime/ — runtime support scripts.
- src/scripts/vendor/ — bundled third-party libraries.
- src/styles/ — stylesheets.
- tools/build.py — local build script.
- .github/workflows/build.yml — automatic rebuild.

Edit files under src/, keep manifest paths in sync, and preserve the markers in the template.