#!/usr/bin/env bash
# Live check of the two workout app addresses on heatherchappell.com:
#  - both load typed in capitals or small letters, with or without the slash at the end
#  - every response, redirects included, carries X-Robots-Tag: noindex, nofollow, and every page the robots meta tag
#  - private files 404; the addresses are not in the sitemap, robots.txt, llms files or the homepage
# Usage: bash workout4hc/tests/test_addresses.sh [https://heatherchappell.com]
set -u
BASE="${1:-https://heatherchappell.com}"
fail=0; n=0
ok()  { n=$((n+1)); printf 'PASS %s\n' "$1"; }
bad() { n=$((n+1)); fail=$((fail+1)); printf 'FAIL %s\n' "$1"; }

# path | expected final status | html page? (meta tag expected)
while IFS='|' read -r path want html; do
  [ -z "$path" ] && continue
  hdr=$(mktemp); body=$(mktemp)
  code=$(curl -s -L --max-redirs 5 -D "$hdr" -o "$body" -w '%{http_code}' "$BASE$path")
  hops=$(grep -ci '^HTTP/' "$hdr")
  robots=$(grep -ci '^x-robots-tag: *noindex, *nofollow' "$hdr")
  final_url=$(curl -s -L -o /dev/null -w '%{url_effective}' "$BASE$path")
  msg="$path -> $code (${hops} response(s), $robots with X-Robots-Tag) ${final_url#$BASE}"
  if [ "$code" != "$want" ]; then bad "$msg: want $want"
  elif [ "$want" != 404 ] && [ "$robots" -lt "$hops" ]; then bad "$msg: a response without X-Robots-Tag"
  elif [ "$html" = y ] && ! grep -q '<meta name="robots" content="noindex, nofollow">' "$body"; then bad "$msg: no robots meta tag"
  else ok "$msg"; fi
  rm -f "$hdr" "$body"
done <<'EOF'
/workout4hc|200|y
/workout4hc/|200|y
/WORKOUT4HC|200|y
/Workout4HC/|200|y
/workout4hc/index.php|200|y
/workout4eg|200|y
/workout4eg/|200|y
/WORKOUT4EG/|200|y
/WorkOut4eg|200|y
/workout4hc/setup/|200|y
/WORKOUT4HC/setup/|200|y
/workout4hc/import/|200|y
/workout4hc/api/sync.php|401|n
/workout4eg/api/sync.php|401|n
/workout4hc/api/thumb.php?f=SQ1.jpg|401|n
/workout4hc/store.js|200|n
/workout4hc/data/ex.json|200|n
/workout4hc/manifest.webmanifest|200|n
/workout4eg/manifest.webmanifest|200|n
/workout4hc/sw.js|200|n
/workout4eg/sw.js|200|n
/workout4hc/icon-512.png|200|n
/workout4eg/apple-touch-icon.png|200|n
/workout4hc/_app.html|404|n
/workout4eg/_app.html|404|n
/workout4hc/_lib/common.php|404|n
/workout4hc/_src/heather-app.html|404|n
/workout4hc/tests/harness.js|404|n
EOF

for page in /sitemap.xml /robots.txt /llms.txt /llms-full.txt /; do
  if curl -s "$BASE$page" | grep -qi 'workout4'; then bad "$page mentions a workout address"; else ok "$page does not mention either address"; fi
done
echo "$((n-fail)) of $n checks passed"
[ "$fail" = 0 ]
