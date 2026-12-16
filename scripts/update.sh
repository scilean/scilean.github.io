#!/usr/bin/env bash
# Copy the parts of the site that need a Lean build into this repository: the reference, the manual and the
# blog posts. Each is built in its own repository, cloned next to this one (or under $SCILEAN_SRC), and a part
# that is not built is left as it is. Commit and push the result; the push publishes it. The benchmarks and the
# soundness results are not committed here, scripts/assemble.sh takes them from their repositories.
#
# The reference and the manual are replaced as a whole. A blog post replaces only its own directory, so
# published posts stay even when their projects are never built again. `scripts/preview.sh` runs this on a copy
# of the site, with the drafts (DEST=_preview DRAFTS=1).
set -euo pipefail
cd "$(dirname "$0")/.."
src=${SCILEAN_SRC:-..}
dest=${DEST:-.}
drafts=${DRAFTS:-0}

replace() { # <built dir> <dir in the site>
  if [ -e "$1/index.html" ] || [ -e "$1/index.json" ]; then
    mkdir -p "$dest/$2"
    rsync -a --delete "$1/" "$dest/$2/"
    echo "updated $2/"
  else
    echo "skipped $2/, nothing built in $1"
  fi
}

replace "$src/SciLeanDocs/.lake/build/doc" reference
replace "$src/${SCILEAN_MANUAL:-SciLeanManual}/_out/html-multi" manual

for post in "$src"/SciLeanBlog/_out/blog/*/; do
  [ -d "$post" ] && replace "${post%/}" "blog/$(basename "$post")"
done
if [ "$drafts" = 1 ]; then
  for post in "$src"/SciLeanBlog/_out/drafts/*/; do
    [ -d "$post" ] && replace "${post%/}" "blog/$(basename "$post")"
  done
elif compgen -G "$dest/blog/*/.draft" > /dev/null; then
  echo "drafts in blog/, which must never be published:" $(dirname $dest/blog/*/.draft) >&2
  exit 1
fi

python3 scripts/blog_posts.py "$dest/blog"
python3 scripts/blog_index.py "$dest/blog"
python3 -B scripts/frame_docs.py "$dest"
touch "$dest/.nojekyll"
python3 scripts/check_links.py "$dest"
