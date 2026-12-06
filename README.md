# GUST Decomp

An editable source layout for [GUST](https://github.com/CJTG999/GUST). Edit the files under `src/`; GitHub Actions rebuilds the standalone `index.html` after every push.

## How it works

- `src/template.html` is the original HTML with markers where inline CSS and JavaScript blocks used to be.
- `src/css/` contains the extracted inline styles.
- `src/js/` contains the extracted inline scripts. Original script attributes and ordering are recorded in `src/manifest.json`.
- `index.html` is the compiled, self-contained GUST file. **Do not edit it directly**; edits will be overwritten by the next build.
- External scripts, stylesheets, WASM payloads, HTML templates, and other embedded data blocks stay in their original places.

## First setup

The first workflow run downloads the current `index.html` from `CJTG999/GUST`, splits its inline CSS and JavaScript into `src/`, and commits the editable source plus the compiled `index.html`.

Go to **Actions → Build GUST → Run workflow** if the first run does not start automatically.

## Making changes

1. Open the `src/css/` or `src/js/` files you want to change.
2. Edit and commit your changes.
3. The **Build GUST** workflow runs automatically and regenerates the root `index.html`.

You can also build locally with Python 3:

```bash
python scripts/build.py
```

To recreate the source layout from a fresh upstream GUST file:

```bash
python scripts/decompose.py path/to/index.html
python scripts/build.py
```

## Notes

This is a structural split, not a claim that minified third-party vendor bundles have been reverse-engineered. The extracted blocks are kept in their original execution order so the compiled output remains a single-file GUST build. The numbered filenames correspond to their order in the original document.
