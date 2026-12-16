#!/usr/bin/env python3
"""Put the reference (doc-gen4) and the manual (Verso) into the style of the site.

Their pages keep the layout, the navigation and the scripts of their generators. In place of their own header they
get the one of `site_shell.py`, with the search box in it, and after their stylesheets those of the site: theme.css,
docs.css, and reference.css or manual.css. The switch between light and dark is the one of the site.

This is done here and not in SciLeanDocs and SciLeanManual so that a change of the header or the colours needs no
Lean build there. The script also runs on pages it has framed before: what it adds is between markers, and it is
made again.

    frame_docs.py <site dir>
"""
import base64
import hashlib
import re
import sys
from pathlib import Path

from site_shell import FONTS, THEME, header

HEAD = ("<!-- site-head -->", "<!-- /site-head -->")
MARKED_HEAD = re.compile(re.escape(HEAD[0]) + ".*?" + re.escape(HEAD[1]), re.S)
PAGE_HEADER = re.compile(r"<header\b.*?</header>", re.S)
SEARCH = re.compile(r'<form id="search_form">.*?</form>', re.S)
BURGER = '<label class="burger" for="nav_toggle" aria-label="Navigation"></label>'
WRAP = '<div class="wrap">'


def add_head(text, root, style, page):
    """The theme, the fonts and the styles of the site at the end of <head>, after the page's own."""
    links = "\n".join(f'<link rel="stylesheet" href="{root}assets/{s}.css">' for s in ("theme", "docs", style))
    block = f'{HEAD[0]}\n{THEME}\n{FONTS}\n{links}\n<script src="{root}assets/site.js" defer></script>\n{HEAD[1]}'
    text = MARKED_HEAD.sub("", text)
    if "</head>" not in text:
        sys.exit(f"{page}: no </head>")
    return text.replace("</head>", block + "</head>", 1)


def site_header(root, current, extra=""):
    return header(root, current).replace(WRAP, WRAP + extra, 1)


def reference_page(page, reference):
    text = page.read_text(encoding="utf-8")
    root = "../" * len(page.relative_to(reference).parts)
    if page == reference / "navbar.html":
        # The navigation, a frame in every page. Its own switch of the theme would work against the one in the header.
        text = re.sub(r'<script[^>]*src="[^"]*color-scheme\.js"[^>]*></script>', "", text)
        page.write_text(add_head(text, root, "reference", page), encoding="utf-8")
        return True
    old = PAGE_HEADER.search(text)
    if not old:
        return False  # find/, which only redirects
    search = SEARCH.search(old.group())
    if not search:
        sys.exit(f"{page}: no search box in the header")
    form = search.group()
    if HEAD[0] not in text:
        form = form.replace('name="q"', 'name="q" placeholder="Search" aria-label="Search the reference"', 1)
        # The header had the name of the module. The text gets it, unless it says it itself (the search page, the index).
        name = re.search(r'<h2 class="header_filename[^"]*">(.*?)</h2>', old.group(), re.S)
        if not name:
            sys.exit(f"{page}: no name in the header")
        if "MODULE_NAME=" in text:
            text = re.sub(r"(<main\b[^>]*>)", lambda m: f'{m[1]}<p class="module-name break_within">{name[1]}</p>', text, count=1)
        # SciLeanDocs styles the warning on the element, for its pages outside this site.
        text = re.sub(r'(<div class="ai-warning" role="note") style="[^"]*"', r"\1", text)
    text = PAGE_HEADER.sub(lambda _: site_header(root, "reference/", BURGER + form), text, count=1)
    page.write_text(add_head(text, root, "reference", page), encoding="utf-8")
    return True


# The manual allows only the inline scripts whose hash is in its Content-Security-Policy.
THEME_HASH = "'sha256-" + base64.b64encode(hashlib.sha256(
    re.fullmatch(r"<script>(.*)</script>", THEME, re.S)[1].encode()).digest()).decode() + "'"


def manual_page(page):
    text = page.read_text(encoding="utf-8")
    # Links of a page start at its <base>, the top of the manual.
    if "<base " not in text:
        sys.exit(f"{page}: no <base>, so the links of the header would be wrong")
    if not PAGE_HEADER.search(text):
        sys.exit(f"{page}: no <header>")
    text = PAGE_HEADER.sub(lambda _: site_header("../", "manual/"), text, count=1)
    if "script-src" in text and THEME_HASH not in text:
        text = text.replace("script-src 'self'", f"script-src 'self' {THEME_HASH}", 1)
    page.write_text(add_head(text, "../", "manual", page), encoding="utf-8")


def main(site):
    reference, manual = Path(site) / "reference", Path(site) / "manual"
    framed = sum(reference_page(p, reference) for p in sorted(reference.rglob("*.html")))
    pages = sorted(manual.rglob("*.html"))
    for page in pages:
        manual_page(page)
    print(f"{site}: {framed} pages of the reference and {len(pages)} of the manual in the style of the site")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
