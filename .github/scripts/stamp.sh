#!/usr/bin/env bash
# Deploy-time cache busting. Pages serves max-age=600 and asset names are stable, so
# browsers keep stale CSS after a deploy. Appends ?v=<commit> to local asset URLs in
# the published copy only; the repo keeps clean URLs.
set -euo pipefail

v="${GITHUB_SHA::7}"
# The landing and every page under juegos/, which design/gen/sitegen.py builds from data/games/.
pages="index.html"
if [ -d juegos ]; then
  pages="$pages $(find juegos -name index.html | sort | tr '\n' ' ')"
fi
fonts="assets/fonts/fonts.css"

sed -E -i "s#((href|src)=\"(\.\./|/)?assets/[^\"?]+)\"#\1?v=$v\"#g" $pages
sed -E -i "s#(url\(/assets/[^)?]+)\)#\1?v=$v)#g" $pages
files="$pages"
if [ -f "$fonts" ]; then
  sed -E -i "s#url\(([a-z0-9-]+\.woff2)\)#url(\1?v=$v)#g" "$fonts"
  files="$files $fonts"
fi

n=$( (grep -Hc "?v=$v" $files || true) | awk -F: '{s+=$NF} END {print s+0}')
echo "stamped $n asset references with v=$v"
[ "$n" -ge 1 ] || { echo "cache busting stamped nothing: the asset URL pattern changed"; exit 1; }
