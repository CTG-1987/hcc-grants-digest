#!/usr/bin/env python3
"""Publish a weekly Hopkins Community Church grants digest to GitHub Pages.

Usage:
  python3 publish.py FRAGMENT.html YYYY-MM-DD [--no-push] [--message MSG]

FRAGMENT.html is an HTML *body fragment* (no <html>/<head>/<body>): the digest
content only, using <h2> for section headings, <ul><li> for items, <p>,
<strong> for dates, and full-URL links written as
  <a href="https://example.org/page" target="_blank" rel="noopener">text</a>

What it does:
  1. Writes digests/YYYY-MM-DD.html (permanent dated page, links back to latest).
     Re-running with the same date replaces that day's page.
  2. Rebuilds index.html as the newest dated digest plus a "Past digests" list
     of all older dated files (newest first).
  3. Commits and pushes to origin main (unless --no-push).
"""
import argparse
import datetime as dt
import html
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://ctg-1987.github.io/hcc-grants-digest/"
TITLE = "Hopkins Community Church: weekly grants digest"
FOOTER = ("Compiled weekly from public sources. Deadlines and details change, "
          "so please check them on the linked page before relying on them.")
DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.html$")


def pretty(d):
    return f"{d:%b} {d.day}, {d.year}"


def dated_files():
    out = []
    folder = os.path.join(ROOT, "digests")
    for name in os.listdir(folder):
        m = DATE_RE.match(name)
        if m:
            out.append((dt.date.fromisoformat(m.group(1)), name))
    return sorted(out, reverse=True)


def page(fragment, d, *, is_index, latest_date, archive):
    css = "style.css" if is_index else "../style.css"
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="color-scheme" content="light dark">',
        f"<title>{html.escape(TITLE)}, {pretty(d)}</title>",
        f'<link rel="stylesheet" href="{css}">',
        "</head>",
        "<body>",
        "<main>",
    ]
    if not is_index:
        parts.append(f'<p class="back"><a href="{SITE}" target="_blank" rel="noopener">&larr; Latest digest ({pretty(latest_date)})</a></p>')
    parts += [
        '<header class="site">',
        f"<h1>{html.escape(TITLE)}</h1>",
        f'<p class="date">{pretty(d)}{"" if is_index or d == latest_date else " (archived)"}</p>',
        "</header>",
        "<!-- digest:start -->",
        fragment.strip(),
        "<!-- digest:end -->",
    ]
    if is_index:
        parts.append('<section class="archive">')
        parts.append("<h2>Past digests</h2>")
        if archive:
            parts.append("<ul>")
            for ad, name in archive:
                parts.append(f'<li><a href="{SITE}digests/{name}" target="_blank" rel="noopener">{pretty(ad)}</a></li>')
            parts.append("</ul>")
        else:
            parts.append("<p>No earlier digests yet.</p>")
        parts.append("</section>")
    parts += [
        f"<footer>{html.escape(FOOTER)}</footer>",
        "</main>",
        "</body>",
        "</html>",
        "",
    ]
    return "\n".join(parts)


def rebuild():
    files = dated_files()
    if not files:
        sys.exit("No digests/YYYY-MM-DD.html files found.")
    latest_date, latest_name = files[0]
    frags = {}
    for d, name in files:
        with open(os.path.join(ROOT, "digests", name), encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"<!-- digest:start -->\n(.*?)\n<!-- digest:end -->", text, re.S)
        if not m:
            sys.exit(f"Could not find digest markers in digests/{name}")
        frags[name] = m.group(1)
    # Dated pages: each links back to the current latest.
    for d, name in files:
        with open(os.path.join(ROOT, "digests", name), "w", encoding="utf-8") as f:
            f.write(page(frags[name], d, is_index=False, latest_date=latest_date, archive=[]))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page(frags[latest_name], latest_date, is_index=True,
                     latest_date=latest_date, archive=files[1:]))
    return latest_name


def git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, check=check, text=True,
                          capture_output=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fragment", help="HTML body fragment file for the new digest")
    ap.add_argument("date", help="digest date, YYYY-MM-DD")
    ap.add_argument("--no-push", action="store_true", help="build files only; do not commit or push")
    ap.add_argument("--message", help="commit message")
    a = ap.parse_args()

    d = dt.date.fromisoformat(a.date)
    with open(a.fragment, encoding="utf-8") as f:
        fragment = f.read()
    if re.search(r"<\s*(html|head|body)\b", fragment, re.I):
        sys.exit("Fragment must be a body fragment only (no <html>, <head>, or <body>).")
    bad = [h for h in re.findall(r'href="([^"]*)"', fragment) if not h.startswith("https://") and not h.startswith("http://")]
    if bad:
        sys.exit(f"Every link in the fragment must use a full http(s) URL. Bad hrefs: {bad}")
    if "<a " in fragment and 'target="_blank"' not in fragment:
        print("Warning: links should include target=\"_blank\" rel=\"noopener\".", file=sys.stderr)

    os.makedirs(os.path.join(ROOT, "digests"), exist_ok=True)
    target = os.path.join(ROOT, "digests", f"{d.isoformat()}.html")
    with open(target, "w", encoding="utf-8") as f:
        f.write("<!-- digest:start -->\n" + fragment.strip() + "\n<!-- digest:end -->\n")
    latest = rebuild()
    print(f"Wrote digests/{d.isoformat()}.html; index.html now shows digests/{latest}")

    if a.no_push:
        return
    git("pull", "--rebase", "--autostash", "origin", "main", check=False)
    git("add", "-A")
    if not git("status", "--porcelain").stdout.strip():
        print("Nothing changed; nothing to commit.")
        return
    msg = a.message or f"Publish digest {d.isoformat()}"
    if not git("config", "user.email", check=False).stdout.strip():
        git("config", "user.name", "CTG-1987")
        git("config", "user.email", "CTG-1987@users.noreply.github.com")
    git("commit", "-m", msg)
    r = git("push", "origin", "main", check=False)
    if r.returncode != 0:
        sys.exit("Push failed:\n" + r.stderr)
    print("Committed and pushed to origin main.")


if __name__ == "__main__":
    main()
