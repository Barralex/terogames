#!/usr/bin/env bash
# Deploy-time cache busting. Pages serves max-age=600 and asset names are stable, so
# browsers keep stale CSS after a deploy. Appends ?v=<commit> to local asset URLs in
# the published copy only; the repo keeps clean URLs.
set -euo pipefail

v="${GITHUB_SHA::7}"
pages="index.html"
css="assets/css/site.css"

sed -E -i "s#((href|src)=\"(\.\./|/)?assets/[^\"?]+)\"#\1?v=$v\"#g" $pages
files="$pages"
if [ -f "$css" ]; then
  sed -E -i "s#url\(\"([a-z-]+\.css)\"\)#url(\"\1?v=$v\")#g" "$css"
  files="$files $css"
fi

n=$( (grep -Hc "?v=$v" $files || true) | awk -F: '{s+=$NF} END {print s+0}')
echo "stamped $n asset references with v=$v"
[ "$n" -ge 1 ] || { echo "cache busting stamped nothing: the asset URL pattern changed"; exit 1; }
