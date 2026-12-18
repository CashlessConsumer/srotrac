#!/usr/bin/env bash
# SROTrac daily refresh: re-fetch source pages, rebuild data + site, commit & push on change.
# Designed to be run by the daily automation agent (and safe to run by hand).
set -uo pipefail
cd "$(dirname "$0")/.."

UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
RAW=data/raw
# fetch <url> <outfile>: keeps the previous copy when the response is a hosting/WAF
# interstitial (e.g. the "Site Unavailable" 429 page unifiedfintech.in serves to
# datacenter IPs) instead of overwriting good raw data with an error page.
fetch() {
  local tmp; tmp="$(mktemp)"
  if curl -sL --max-time 40 -A "$UA" "$1" -o "$tmp" && [ -s "$tmp" ] \
     && ! grep -qiE "site unavailable|site is currently unavailable|access denied" "$tmp"; then
    mv "$tmp" "$2"; return 0
  fi
  rm -f "$tmp"; return 1
}

FAILED=0
fetch "https://faceofindia.org/membership/"                "$RAW/face_membership.html" || { echo "FETCH FAIL face"; FAILED=1; }
fetch "https://unifiedfintech.in/"                          "$RAW/uff_home.html"        || { echo "FETCH FAIL uff (js-rendered, may be stale)"; }
fetch "https://srpa.org.in/"                                "$RAW/srpa_home.html"       || { echo "FETCH FAIL srpa"; FAILED=1; }
fetch "https://mfinindia.org/members"                       "$RAW/mfin_members.html"    || { echo "FETCH FAIL mfin"; FAILED=1; }
fetch "https://www.fedai.org.in/InnerPageContent.aspx?Cid=2&SCid=1&SSCid=0" "$RAW/fedai_members.html" || { echo "FETCH FAIL fedai"; FAILED=1; }
fetch "https://www.fidcindia.org.in"                        "$RAW/fidc_home.html"       || { echo "FETCH FAIL fidc home"; }
fetch "https://www.sa-dhan.net"                             "$RAW/sadhan_home.html"     || { echo "FETCH FAIL sadhan home"; }
fetch "https://sahamati.org.in"                             "$RAW/sahamati_home.html"   || { echo "FETCH FAIL sahamati home"; }
fetch "https://www.fimmda.org"                              "$RAW/fimmda_home.html"     || { echo "FETCH FAIL fimmda home"; }

# The fimmda/fidc/sadhan/sahamati homepages fetched above also back the
# social-presence drift check — one fetch serves both purposes.

# /usr/local/bin/python3 has duckdb; the linuxbrew python3 on PATH does not.
PY=/usr/local/bin/python3; [ -x "$PY" ] || PY=python3
$PY scripts/build.py  || exit 1
$PY scripts/site.py   || exit 1
$PY scripts/bloggen.py || exit 1
$PY scripts/social_check.py || echo "SOCIAL CHECK FAIL (non-fatal)"

if [ -n "$(git status --porcelain -- data docs ':(exclude)data/raw' blog *.html css js)" ]; then
  git add -A
  git -c user.name="SROTrac bot" -c user.email="cashlessconsumerin@gmail.com" \
    commit -q -m "Daily refresh $(date -u +%F-%H%M) UTC — source re-fetch + rebuild"
  git pull --rebase -q origin main && git push -q origin main && echo "PUSHED: changes found and deployed"
else
  echo "NO-CHANGE: rosters and content unchanged"
fi
# Local run marker (gitignored) — the freshness watchdog reads this instead of
# the Last-Modified header, which only reflects the last deploy.
date -u +%Y-%m-%dT%H:%M:%SZ > .last_refresh
[ "$FAILED" = "0" ] && echo "REFRESH OK" || echo "REFRESH DONE (with fetch failures)"
