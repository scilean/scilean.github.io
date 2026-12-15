"""Put the rendered examples into a copy of the title page.

Usage: splice_examples.py <copy of index.html> assets/hero

`index.html` holds a marker `<!-- example:NAME -->` where the code of an example goes; this replaces each marker by
`assets/hero/NAME.html`, which scripts/examples.sh renders from examples/Hero/. scripts/assemble.sh runs it on the
copy it publishes, so the committed `index.html` stays short. Every marker needs its file and every file its marker.
"""
import pathlib
import re
import sys

page, frags = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
src = page.read_text(encoding="utf-8")
names = {f.stem for f in frags.glob("*.html")}
markers = set(re.findall(r"<!-- example:(\w+) -->", src))
if markers != names:
    sys.exit(f"{page}: markers {sorted(markers)} but rendered examples {sorted(names)} in {frags}")
for name in sorted(names):
    code = (frags / f"{name}.html").read_text(encoding="utf-8")
    src = src.replace(f"<!-- example:{name} -->", f'<pre class="hl-hero">{code}</pre>', 1)
page.write_text(src, encoding="utf-8")
print(f"{page}: spliced {', '.join(sorted(names))}")
