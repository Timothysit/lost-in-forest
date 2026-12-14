#!/usr/bin/env bash
# Copy the blog post, its layout, figures and assets into a local clone of
# timothysit.github.io. Usage: blog/sync_to_site.sh /path/to/Timothysit.github.io
set -euo pipefail
SITE="${1:?usage: $0 /path/to/Timothysit.github.io}"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(dirname "$HERE")"

[ -f "$SITE/_config.yml" ] || { echo "$SITE does not look like a Jekyll site" >&2; exit 1; }

mkdir -p "$SITE/_layouts" "$SITE/_includes/lost-in-forest" "$SITE/_posts" \
         "$SITE/assets/css" "$SITE/assets/lost-in-forest"
cp "$HERE/_layouts/explainer.html"             "$SITE/_layouts/"
cp "$HERE"/_includes/lost-in-forest/*.html     "$SITE/_includes/lost-in-forest/"
cp "$HERE"/_posts/*.md                         "$SITE/_posts/"
cp "$HERE/assets/css/explainer.css"            "$SITE/assets/css/"
cp "$HERE/assets/lost-in-forest/forest.js"     "$SITE/assets/lost-in-forest/"
# Figures produced by the Python scripts at the repo root
cp "$REPO"/*.png                               "$SITE/assets/lost-in-forest/"
echo "Synced into $SITE"
