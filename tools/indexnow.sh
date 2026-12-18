#!/bin/sh
# Tells Bing, Yandex, Seznam, Naver and the other IndexNow engines that every URL in sitemap.xml is new or changed.
# Free, no account. The key is the file <key>.txt at the site root (found automatically below).
# Run after a push has gone live:   sh tools/indexnow.sh            (all sitemap URLs)
#                                   sh tools/indexnow.sh URL [URL…] (just these)
set -eu
cd "$(dirname "$0")/.."
HOST=archistudioai.com
KEYFILE=$(ls | grep -E '^[0-9a-f]{32}\.txt$' | head -1)
[ -n "$KEYFILE" ] || { echo "no IndexNow key file at the site root" >&2; exit 1; }
KEY=${KEYFILE%.txt}
if [ $# -gt 0 ]; then URLS=$(printf '%s\n' "$@"); else URLS=$(grep -o '<loc>[^<]*</loc>' sitemap.xml | sed 's#</*loc>##g'); fi
LIST=$(printf '%s\n' "$URLS" | python3 -c 'import json,sys; print(json.dumps([l.strip() for l in sys.stdin if l.strip()]))')
BODY=$(printf '{"host":"%s","key":"%s","keyLocation":"https://%s/%s","urlList":%s}' "$HOST" "$KEY" "$HOST" "$KEYFILE" "$LIST")
echo "IndexNow: $(printf '%s\n' "$URLS" | grep -c .) URLs"
curl -sS -o /dev/null -w "HTTP %{http_code}\n" -X POST https://api.indexnow.org/indexnow \
  -H 'Content-Type: application/json; charset=utf-8' --data "$BODY"
# 200 = accepted, 202 = accepted (key check pending), 403 = key file not reachable, 422 = URL not on this host
