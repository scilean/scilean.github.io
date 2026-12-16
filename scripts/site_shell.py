"""The frame of the hand-written pages: the fonts and stylesheet in <head>, the header and the footer.
`root` is the path from the page to the top of the site ("../" for blog/index.html; "" for a post, whose
<base> already points at the top). The blog index and every post use it, so they share one header.
"""

FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Code+Pro:wght@400;500;600&family=Source+Sans+3:ital,wght@0,400;0,600;1,400&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap">"""

# Before the page is drawn: the theme remembered by the switch in the header.
THEME = """<script>try{document.documentElement.dataset.theme=localStorage.getItem("theme")==="dark"?"dark":"light"}catch(e){}</script>"""

HEADER = """<header class="top">
  <div class="wrap">
    <a class="mark" href="{root}" aria-label="SciLean home">
      <img class="theme-light" src="{root}assets/brand/mark-light.svg" alt="">
      <img class="theme-dark" src="{root}assets/brand/mark-dark.svg" alt="">
      SciLean
    </a>
    <nav>
      <a href="{root}#libraries">Libraries</a>
      <a href="{root}manual/">Manual</a>
      <a href="{root}reference/">Reference</a>
      <a href="{root}blog/">Blog</a>
      <a href="{root}benchmarks/">Benchmarks</a>
    </nav>
    <button class="icon-button" type="button" data-theme-toggle aria-label="Switch between light and dark">
      <svg class="theme-light" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/></svg>
      <svg class="theme-dark" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
    </button>
    <a class="icon-button" href="https://github.com/scilean" aria-label="SciLean on GitHub">
      <svg viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>
    </a>
  </div>
</header>"""

FOOTER = """<footer>
  <div class="wrap">
    <div class="about">
      <a class="mark" href="{root}">SciLean</a>
      <p>Scientific computing in Lean 4. Questions and ideas are welcome on the
        <a href="https://leanprover.zulipchat.com/">Lean Zulip</a>.</p>
      <p>The libraries are released under the Apache License 2.0.</p>
    </div>
    <div>
      <h4>Libraries</h4>
      <ul>
        <li><a href="https://github.com/scilean/NumLean">NumLean</a></li>
        <li><a href="https://github.com/scilean/NumLeanAD">NumLeanAD</a></li>
        <li><a href="https://github.com/scilean/NumLeanOpenCL">NumLeanOpenCL</a></li>
        <li><a href="https://github.com/scilean/SciLean">SciLean</a></li>
      </ul>
    </div>
    <div>
      <h4>Documentation</h4>
      <ul>
        <li><a href="{root}manual/">Manual</a></li>
        <li><a href="{root}reference/">Reference</a></li>
        <li><a href="{root}blog/">Blog</a></li>
      </ul>
    </div>
    <div>
      <h4>More</h4>
      <ul>
        <li><a href="{root}benchmarks/">Benchmarks</a></li>
        <li><a href="{root}nativefalse/">Native soundness</a></li>
        <li><a href="https://github.com/scilean">GitHub</a></li>
        <li><a href="https://leanprover.zulipchat.com/">Lean Zulip</a></li>
      </ul>
    </div>
  </div>
</footer>"""


# The sections of the benchmarks, in the bar on top of each of their pages: (name, directory under benchmarks/).
# A new section is one more entry here, and one on benchmarks/index.html.
BENCHMARKS = [("Overview", ""), ("BLAS", "blas/"), ("AD", "ad/")]


def benchmarks_nav(current, root):
    links = "\n".join(f'  <a href="{root}benchmarks/{d}"' + (' aria-current="page"' if d == current else "")
                      + f">{name}</a>" for name, d in BENCHMARKS)
    return f'<nav class="subnav" aria-label="Benchmarks">\n{links}\n</nav>\n'


def header(root, current=None):
    """The header; `current` is the directory of the part of the site to mark in it, like "manual/"."""
    text = HEADER.format(root=root)
    if current is None:
        return text
    link = f'<a href="{root}{current}">'
    if link not in text:
        raise ValueError(f"{current} is not in the header")
    return text.replace(link, link[:-1] + ' aria-current="page">')


def footer(root):
    return FOOTER.format(root=root)
