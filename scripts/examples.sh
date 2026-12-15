#!/usr/bin/env bash
# Regenerates the code examples on the front page from examples/Hero/*.lean.
#
# Each example is elaborated by SubVerso in a Lake workspace that has the libraries it imports, so
# that its hovers, proof states and #eval output come from Lean. Verso renders the part between
# `-- ANCHOR: hero` and `-- ANCHOR_END: hero` to HTML in assets/hero/NAME.html, which scripts/assemble.sh puts
# at the marker `<!-- example:NAME -->` of index.html (scripts/splice_examples.py). Run it after changing an
# example or bumping a library; it needs the workspace below to be built (scripts/build_reference.sh there), and
# an OpenCL device for the NumLeanOpenCL example.
#
#   scripts/examples.sh            all examples
#   scripts/examples.sh numlean    only the named ones
set -euo pipefail

SITE="$(cd "$(dirname "$0")/.." && pwd)"
# The workspace of the reference (SciLeanDocs), which has all four libraries at the release tag, so the
# title page shows the released code.
WS="${SCILEAN_WORKSPACE:-$HOME/scilean/SciLeanDocs}"
TC=v4.37.0-rc2
TOOLS="$SITE/.tools"
OUT="$SITE/_examples"

# name  module
EXAMPLES=(
  "numlean  Hero.NumLean"
  "rounding Hero.Rounding"
  "ad       Hero.AD"
  "opencl   Hero.OpenCL"
  "scilean  Hero.SciLean"
)

SUBVERSO_REV=verso-v4.37.0-rc2
VERSO_TOOLCHAIN=v4.37.0-rc2

# SubVerso's module extractor, built once per toolchain. It is patched to load the native code
# that Lake's module setup lists, as `lean` does, so that #eval can run compiled code.
extractor() {
  local tc="$1" dir="$TOOLS/subverso-$1"
  if [ ! -x "$dir/.lake/build/bin/subverso-extract-mod" ]; then
    [ -d "$TOOLS/subverso-src" ] ||
      git clone -q --depth 1 --branch "$SUBVERSO_REV" https://github.com/leanprover/subverso "$TOOLS/subverso-src"
    rm -rf "$dir"; cp -r "$TOOLS/subverso-src" "$dir"
    echo "leanprover/lean4:$tc" > "$dir/lean-toolchain"
    python3 "$SITE/scripts/patch_subverso.py" "$dir/ExtractModule.lean"
    (cd "$dir" && lake build subverso-extract-mod >&2)
  fi
  echo "$dir/.lake/build/bin/subverso-extract-mod"
}

render() {
  local dir="$SITE/scripts/hero-render"
  (cd "$dir" && lake build -q hero-render >&2)
  echo "$dir/.lake/build/bin/hero-render"
}

mkdir -p "$OUT"
specs=()
for line in "${EXAMPLES[@]}"; do
  read -r name mod <<<"$line"
  specs+=("$name=$OUT/$name.json")
  if [ $# -gt 0 ] && [[ ! " $* " =~ " $name " ]]; then continue; fi
  file="$SITE/examples/${mod//.//}.lean"
  echo "== $name: $mod in $WS ($TC)"
  exe="$(extractor "$TC")"
  (cd "$WS" && lake setup-file "$file" > "$OUT/$name.setup.json")
  (cd "$WS" && lake env sh -c 'cd "$1" && "$2" --setup "$3" "$4" "$5"' _ \
    "$SITE/examples" "$exe" "$OUT/$name.setup.json" "$mod" "$OUT/$name.json")
done

"$(render)" "$SITE/assets/hero" "${specs[@]}"
