#!/usr/bin/env bash
# Link check: every href/src in index.html and 404.html.
# Usage: scripts/check_links.sh [base_url]   (default http://localhost:8765, start the dev server first)
# Local paths must return 200. External links must return 2xx/3xx; LinkedIn (999) and Medium (403)
# block automated clients, and the fonts.googleapis.com / fonts.gstatic.com roots are preconnect origins (404 is fine).
set -u
BASE="${1:-http://localhost:8765}"
cd "$(dirname "$0")/.."
fail=0
{ grep -hoE '(href|src)="[^"#][^"]*"' index.html 404.html | sed -E 's/.*="([^"]*)"/\1/'
  grep -hoE '/public/images/[A-Za-z0-9._-]+\.(webp|png)' index.html; } | sort -u | while read -r u; do
  case "$u" in
    http*) code=$(curl -s -o /dev/null -L --max-time 15 -A "Mozilla/5.0" -w "%{http_code}" "$u") ;;
    *)     code=$(curl -s -o /dev/null --max-time 5 -w "%{http_code}" "$BASE$u") ;;
  esac
  status=ok
  case "$u|$code" in
    *linkedin.com*\|999|*medium.com*\|403|https://fonts.googleapis.com\|404|https://fonts.gstatic.com\|404) status="ok (bot-blocked/preconnect)" ;;
    *\|2??|*\|3??) ;;
    *) status=FAIL ;;
  esac
  echo "$code $status $u"
done | tee /dev/stderr | grep -q " FAIL " && { echo "link check: FAIL"; exit 1; }
echo "link check: PASS"
