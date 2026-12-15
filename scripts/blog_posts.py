#!/usr/bin/env python3
"""Put every post in blog/ into the frame of the site: its header, footer, fonts and stylesheet.

A post comes from Verso's blog genre (repository SciLeanBlog), whose page has Verso's own header and
styles. This keeps from it the <head> (Verso's scripts, KaTeX, the colours of the code, and the <base>
that points at the top of the site) without the genre's page style, and the contents of its <main>.
The page is then written again in the frame of `site_shell.py`.

The frame is made here and not in the posts because a post is frozen at the toolchain it was written
for and never built again, while the header of the site keeps changing. So the script also runs on
posts it has framed before: the parts it keeps are between markers, and it frames them again.

    blog_posts.py <blog dir>
"""
import json
import re
import sys
from pathlib import Path

from site_shell import FONTS, THEME, footer, header

HEAD = ("<!-- verso-head -->", "<!-- /verso-head -->")
POST = ("<!-- post -->", "<!-- /post -->")

PAGE = """<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · SciLean</title>
{theme}
{head_begin}
{verso_head}
{head_end}
{fonts}
<link rel="stylesheet" href="assets/site.css">
</head>
<body>

{header}

<main class="wrap">
<article class="post">
{post_begin}
{post}
{post_end}
</article>
</main>

{footer}

<script src="assets/site.js"></script>
</body>
</html>
"""


def between(text, begin, end, what, page):
    m = re.search(re.escape(begin) + r"(.*?)" + re.escape(end), text, re.S)
    if not m:
        sys.exit(f"{page}: no {what}")
    return m.group(1).strip()


def from_verso(text, page):
    """The <head> without the genre's page style and the tags the frame writes, and the <main>."""
    head = between(text, "<head>", "</head>", "<head>", page)
    # The page style of the blog genre: body width, fonts, its nav bar. The frame has its own.
    head = re.sub(r"<style>(?:(?!</style>).)*nav\.top(?:(?!</style>).)*</style>", "", head, count=1, flags=re.S)
    head = re.sub(r'<meta (?:charset|name="viewport"|name="color-scheme")[^>]*>', "", head)
    head = re.sub(r'<link rel="icon"[^>]*>', "", head)
    head = re.sub(r"<title>.*?</title>", "", head, flags=re.S)
    if "<base " not in head:
        sys.exit(f"{page}: no <base>, so the links of the frame would be wrong")
    post = between(text, "<main>", "</main>", "<main>", page)
    return head.strip(), post


GISCUS = re.compile(r'<script src="https://giscus\.app/client\.js"(.*?)></script>', re.S)

# giscus reads its theme once, from the script's data-theme. The post asks for the theme of the
# operating system, which is wrong when the site's switch says otherwise. So the script is made in
# the page, with the theme of the site; site.js tells the comments when the switch changes it.
GISCUS_LOADER = """<div class="giscus"></div>
<script>
(() => {{
  const s = document.createElement("script");
  s.src = "https://giscus.app/client.js";
  for (const [k, v] of Object.entries({attrs})) s.setAttribute(k, v);
  s.setAttribute("data-theme", document.documentElement.dataset.theme === "dark" ? "dark" : "light");
  s.crossOrigin = "anonymous";
  s.async = true;
  document.currentScript.after(s);
}})();
</script>"""


def giscus_follows_site(post):
    def loader(m):
        attrs = dict(re.findall(r'(data-[a-z-]+)="([^"]*)"', m.group(1)))
        attrs.pop("data-theme", None)
        return GISCUS_LOADER.format(attrs=json.dumps(attrs))
    return GISCUS.sub(loader, post)


def frame(page):
    text = page.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    if not title:
        sys.exit(f"{page}: no <title>")
    title = title.group(1).strip()
    if HEAD[0] in text:
        title = title.removesuffix(" · SciLean")
        head = between(text, *HEAD, "framed <head>", page)
        post = between(text, *POST, "framed post", page)
    else:
        head, post = from_verso(text, page)
    post = giscus_follows_site(post)
    page.write_text(PAGE.format(
        title=title, theme=THEME, fonts=FONTS, header=header(""), footer=footer(""),
        head_begin=HEAD[0], verso_head=head, head_end=HEAD[1],
        post_begin=POST[0], post=post, post_end=POST[1]), encoding="utf-8")


def main(blog):
    pages = sorted(Path(blog).glob("*/index.html"))
    for page in pages:
        frame(page)
    print(f"{blog}: {len(pages)} posts in the frame of the site")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "blog")
