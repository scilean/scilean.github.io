#!/usr/bin/env bash
# Browse the site locally, at http://localhost:8000/ (or $PORT). `_preview/` is put together like the published
# site, then gets everything built in the repositories next to it, drafts of blog posts included.
# It shows what is published plus what is built here, and is never committed.
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/assemble.sh _preview
DEST=_preview DRAFTS=1 scripts/update.sh
port=${PORT:-8000}
echo "serving http://localhost:$port/ (Ctrl-C stops it)"
exec python3 scripts/serve.py "$port" _preview
