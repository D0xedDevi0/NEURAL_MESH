#!/usr/bin/env bash
# DREAM consolidation: one deterministic trigger + stats. Never retries, never puts the token on a command line.
# Usage: dream_once.sh [--check]   (--check = token + stats only, no cycle)
set -uo pipefail
ENVF=/opt/data/NEURAL_MESH/.env
BASE=http://127.0.0.1:4021
MUSE="${DREAM_MUSE:-template}"
MODE="${1:-run}"

TOKEN=$(awk -F= '/^NEURAL_MESH_API_TOKEN=/{sub(/^[^=]*=/,""); gsub(/^["'\'']+|["'\'']+$/,""); print; exit}' "$ENVF")
if [ -z "${TOKEN:-}" ]; then echo "RESULT TOKEN_MISSING ($ENVF)"; exit 2; fi

stats() { curl -s -m 30 "$BASE/mesh/stats" 2>/dev/null; }

if [ "$MODE" = "--check" ]; then
  echo "TOKEN_OK len=${#TOKEN}"
  echo "STATS $(stats)"
  exit 0
fi

START=$(date -u +%s)
BODY=$(mktemp)
CODE=$(curl -sS -m 540 -o "$BODY" -w '%{http_code}' -X POST "$BASE/mesh/dream" \
  -H 'Content-Type: application/json' -H "Authorization: Bearer $TOKEN" \
  -d "{\"muse\":\"$MUSE\"}" 2>/dev/null) || CODE=000
ELAPSED=$(( $(date -u +%s) - START ))
echo "RESULT http=$CODE elapsed=${ELAPSED}s muse=$MUSE"
case "$CODE" in
  200) echo "BODY $(head -c 1400 "$BODY")" ;;
  409) echo "BODY cycle already running server-side - no retry needed" ;;
  401|403) echo "BODY auth rejected - token in $ENVF does not match the running server" ;;
  000) echo "BODY no response within 540s - cycle may still be running server-side; do not retry" ;;
  *) echo "BODY http $CODE $(head -c 400 "$BODY")" ;;
esac
echo "STATS $(stats)"
rm -f "$BODY"
case "$CODE" in 200|409) exit 0 ;; *) exit 1 ;; esac
