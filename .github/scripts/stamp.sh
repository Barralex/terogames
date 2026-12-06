#!/usr/bin/env bash
# Pages caches for ten minutes and asset names never change, so stamp ?v=<commit> on the published copy.
set -euo pipefail

v="${GITHUB_SHA::7}"
pages="index.html"
[ -f en/index.html ] && pages="$pages en/index.html"
for dir in juegos en/games; do
  if [ -d "$dir" ]; then
    pages="$pages $(find "$dir" -name index.html | sort | tr '\n' ' ')"
  fi
done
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
