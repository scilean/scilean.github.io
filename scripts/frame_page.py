#!/usr/bin/env python3
"""Put a page of another repository (the benchmark viewer of NumLeanPerf, the soundness results of
NumLeanNativeFalse) into the frame of the site: the header, the footer, the fonts and the stylesheet of
`site_shell.py`. Kept from the page are its <main>, its styles, except those marked `data-standalone`, which
are for looking at the page in its own repository, and its scripts after <main>. Run on a fresh copy of the
page, as scripts/assemble.sh does.

    frame_page.py <page> <title> <path from the page to the top of the site, like ../> [<benchmark section>]

A page of the benchmarks names its section, its directory in BENCHMARKS of `site_shell.py` (`""` for the
overview), and gets the bar of the sections on top.
"""
import re
import sys
from pathlib import Path

from site_shell import BENCHMARKS, FONTS, THEME, benchmarks_nav, footer, header

PAGE = """<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · SciLean</title>
{theme}
{fonts}
<link rel="stylesheet" href="{root}assets/site.css">
{styles}
</head>
<body>

{header}

<main class="wrap">
{main}
</main>

{footer}

<script src="{root}assets/site.js"></script>
{scripts}
</body>
</html>
"""


def main(page, title, root, section=None):
    page = Path(page)
    text = page.read_text(encoding="utf-8")
    before, main, after = text.partition("</main>")
    before = re.sub(r"<!--.*?-->", "", before, flags=re.S)
    if not main or before.count("<main") != 1 or "<main>" not in before:
        sys.exit(f"{page}: expected one plain <main>, is it framed already?")
    head, _, content = before.partition("<main>")
    styles = [s for s in re.findall(r'<style[^>]*>.*?</style>|<link rel="stylesheet"[^>]*>', head, re.S)
              if "data-standalone" not in s[:s.index(">")]]
    scripts = re.findall(r"<script[^>]*>.*?</script>", after, re.S)
    main = content.strip("\n")
    if section is not None:
        if section not in [d for _, d in BENCHMARKS]:
            sys.exit(f"{page}: {section!r} is not a section of the benchmarks")
        main = benchmarks_nav(section, root) + main
    page.write_text(PAGE.format(title=title, root=root, theme=THEME, fonts=FONTS, styles="\n".join(styles),
                                header=header(root), footer=footer(root), main=main,
                                scripts="\n".join(scripts)), encoding="utf-8")
    print(f"{page} in the frame of the site")


if __name__ == "__main__":
    main(*sys.argv[1:])
