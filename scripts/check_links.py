#!/usr/bin/env python3
"""Report the links of the hand-written pages (the title page and the blog index) that lead nowhere in the
site. A link leads somewhere when it names a file, or a directory with an index.html.

    check_links.py <site dir>
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

PAGES = ["index.html", "blog/index.html"]


def main(site):
    site = Path(site).resolve()
    missing = []
    for page in PAGES:
        path = site / page
        if not path.exists():
            continue
        for href in re.findall(r'href="([^"]*)"', path.read_text(encoding="utf-8")):
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (path.parent / unquote(url.path)).resolve()
            if not (target.is_file() or (target / "index.html").is_file()):
                missing.append(f"{page}: {href}")
    for m in missing:
        print(f"broken link  {m}")
    if not missing:
        print("links of the title page and the blog index all lead somewhere")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
