# Hopkins Community Church: weekly grants digest

Public GitHub Pages site for the weekly grants, free programs, partnerships, and resources digest for Hopkins Community Church (Hopkins, Michigan).

- **Latest digest (always the same address):** https://ctg-1987.github.io/hcc-grants-digest/
- **Permanent dated pages:** https://ctg-1987.github.io/hcc-grants-digest/digests/YYYY-MM-DD.html

Plain static HTML, no build step and no Jekyll (there is an empty `.nojekyll`). Pages is served from the `main` branch root. One shared stylesheet, `style.css` (phone-first, light/dark via `prefers-color-scheme`).

## Layout

| Path | What it is |
| --- | --- |
| `index.html` | The newest digest in full, plus a "Past digests" list of older dated pages (newest first). Regenerated on every publish. |
| `digests/YYYY-MM-DD.html` | Permanent copy of each week's digest, with a link back to the latest digest. |
| `drafts/YYYY-MM-DD.html` | The body fragment that was published that week (kept as a template/example). Not served as part of the digest. |
| `style.css` | Shared stylesheet. |
| `publish.sh` / `publish.py` | Publishing script (see below). |

## Publishing a new weekly digest

1. Make sure the local clone is current:
   ```bash
   cd /workspace/hcc-grants-digest   # or: gh repo clone CTG-1987/hcc-grants-digest
   git pull --rebase origin main
   ```
2. Write the new digest as an **HTML body fragment** (content only: no `<html>`, `<head>`, or `<body>`). Save it as `drafts/YYYY-MM-DD.html`. `drafts/2026-12-14.html` is a working example to copy.
   - `<p>` for paragraphs, `<h2>` for section headings (for example "Deadlines soon", "New opportunities"), `<ul><li>` for items.
   - `<strong>` around dates and key amounts.
   - Every link must be a normal anchor with the **full URL**, opening in a new tab:
     `<a href="https://example.org/page" target="_blank" rel="noopener">Link text</a>`
   - The script refuses fragments that contain `<html>`/`<head>`/`<body>` or links that are not full http(s) URLs.
3. Publish:
   ```bash
   ./publish.sh drafts/YYYY-MM-DD.html YYYY-MM-DD
   ```
   The script writes `digests/YYYY-MM-DD.html`, rebuilds `index.html` as the newest dated digest plus the archive list, commits, and pushes to `origin main`.
   - Add `--no-push` to build the files without committing or pushing.
   - Add `--message "text"` to set the commit message.
   - Re-running with the same date replaces that day's page (use this to fix a digest).
   - Publishing an older date updates that archived page but leaves `index.html` showing the newest date.
4. GitHub Pages usually updates within a minute or two. Check:
   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' https://ctg-1987.github.io/hcc-grants-digest/
   curl -s -o /dev/null -w '%{http_code}\n' https://ctg-1987.github.io/hcc-grants-digest/digests/YYYY-MM-DD.html
   ```

Older digests are never deleted: only `index.html` changes each week, and every week keeps its own dated page listed under "Past digests".
