#!/usr/bin/env bash
# Put the whole site together in one directory: what is in this repository (the title page, the assets, and the
# reference, manual and blog posts that scripts/update.sh committed), and the parts that are made here from
# stored results, with no Lean build: the benchmarks (NumLeanPerf) and the soundness results
# (NumLeanNativeFalse). Their repositories are next to this one or under $SCILEAN_SRC.
#
#   scripts/assemble.sh <dir>     .github/workflows/deploy.yml publishes `_site`, scripts/preview.sh serves `_preview`
set -euo pipefail
cd "$(dirname "$0")/.."
dest=${1:?usage: scripts/assemble.sh <dir>}
case $dest in _site|_preview) ;; *) echo "the site is assembled in _site or _preview, not in $dest" >&2; exit 1 ;; esac
src=${SCILEAN_SRC:-..}

mkdir -p "$dest"
rsync -a --delete --delete-excluded --exclude '/.*' --exclude '/_*' --exclude /scripts --exclude /examples --exclude '/*.md' ./ "$dest/"
# The code examples of the title page, kept in assets/hero/ so that index.html stays short.
python3 -B scripts/splice_examples.py "$dest/index.html" assets/hero

# The benchmarks: the overview and the sections, each with the bar of the sections on top. BLAS is the viewer of
# NumLeanPerf, with its results next to it (its data-results says where).
python3 -B scripts/frame_page.py "$dest/benchmarks/index.html" Benchmarks ../ ""
blas=$dest/benchmarks/blas
mkdir -p "$blas"
rsync -a --delete --exclude standalone.css --exclude /results "$src/NumLeanPerf/benchmarks/site/" "$blas/"
rsync -a --delete "$src/NumLeanPerf/benchmarks/results/" "$blas/results/"
grep -q 'data-results="../results"' "$blas/index.html" || { echo "$blas/index.html: no data-results" >&2; exit 1; }
sed -i 's|data-results="../results"|data-results="results"|' "$blas/index.html"
python3 -B scripts/frame_page.py "$blas/index.html" "BLAS benchmarks" ../../ blas/
python3 -B scripts/frame_page.py "$dest/benchmarks/ad/index.html" "AD benchmarks" ../../ ad/

python3 -B "$src/NumLeanNativeFalse/scripts/site.py"
rsync -a --delete "$src/NumLeanNativeFalse/_site/" "$dest/nativefalse/"
python3 -B scripts/frame_page.py "$dest/nativefalse/index.html" "Native soundness" ../

# Every post, old ones too, in the present frame of the site, and the list of them.
python3 -B scripts/blog_posts.py "$dest/blog"
python3 -B scripts/blog_index.py "$dest/blog"
# The reference and the manual, with the present header and colours of the site.
python3 -B scripts/frame_docs.py "$dest"
if [ "$dest" = _site ] && compgen -G "$dest/blog/*/.draft" > /dev/null; then
  echo "drafts in blog/, which must never be published" >&2
  exit 1
fi
touch "$dest/.nojekyll"
# The preview still gets the parts built next to this repository, and checks its links after that.
[ "$dest" = _preview ] || python3 -B scripts/check_links.py "$dest"
