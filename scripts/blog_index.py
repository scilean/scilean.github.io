#!/usr/bin/env python3
"""Write blog/index.html, the list of the posts, newest first.

Every post is built by its own Lean project and toolchain (repository SciLeanBlog), so no single Verso
build knows all of them. This page is plain HTML made from what is in blog/. The title of a post is
the <title> of its page. The directory of a post is its number, blog/001/, which is its address, and the
file `.date` there has its date. SciLeanBlog's build_post.sh makes both. Posts of one day are ordered by
their number. A post whose directory has a `.draft` file is a draft, which only the local preview has.

    blog_index.py <blog dir>
"""
import html
import re
import sys
from pathlib import Path

from site_shell import FONTS, THEME, footer, header

MONTHS = "January February March April May June July August September October November December".split()

PAGE = """<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blog · SciLean</title>
{theme}
{fonts}
<link rel="stylesheet" href="../assets/site.css">
</head>
<body>

{header}

<main class="wrap">
  <div class="page-head">
    <h1>Blog</h1>
    <p>News, and longer write-ups on using the libraries.</p>
  </div>
  {posts}
</main>

{footer}

<script src="../assets/site.js"></script>
</body>
</html>
"""


def post(page):
    number = page.parent.name
    date = page.parent / ".date"
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", date.read_text().strip()) if date.exists() else None
    if not re.fullmatch(r"\d{3}", number) or not m:
        sys.exit(f"{page.parent}: a post is a directory named by its number, with its date in .date")
    y, mo, d = map(int, m.groups())
    t = re.search(r"<title>(.*?)</title>", page.read_text(encoding="utf-8"), re.S)
    if not t:
        sys.exit(f"{page}: no <title>")
    title = html.unescape(t.group(1).strip()).removesuffix(" · SciLean")  # framed by blog_posts.py
    return (y, mo, d), number, title, (page.parent / ".draft").exists()


def main(blog):
    blog = Path(blog)
    posts = sorted((post(p) for p in blog.glob("*/index.html")), reverse=True)
    if posts:
        items = "\n".join(
            f'    <li><time datetime="{y:04}-{mo:02}-{d:02}">{d} {MONTHS[mo - 1]} {y}</time>'
            f'<div><a href="{number}/">{html.escape(title)}</a>'
            + ('<span class="draft">Draft, only in the local preview</span>' if draft else "") + "</div></li>"
            for (y, mo, d), number, title, draft in posts)
        body = f'<ol class="posts">\n{items}\n  </ol>'
    else:
        body = '<p class="empty">No posts yet.</p>'
    blog.mkdir(parents=True, exist_ok=True)
    (blog / "index.html").write_text(PAGE.format(theme=THEME, fonts=FONTS, header=header("../"), footer=footer("../"), posts=body), encoding="utf-8")
    drafts = sum(1 for p in posts if p[3])
    print(f"{blog}/index.html lists {len(posts)} posts" + (f", {drafts} of them drafts" if drafts else ""))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "blog")
