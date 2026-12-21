#!/usr/bin/env bash
# Post-reboot / post-restart verification for the production VPS. Prints PASS/FAIL per check.
set -uo pipefail
BASE=http://127.0.0.1:4021
ENVF=/opt/data/NEURAL_MESH/.env
TOKEN=$(awk -F= '/^NEURAL_MESH_API_TOKEN=/{sub(/^[^=]*=/,""); gsub(/^["'\'']+|["'\'']+$/,""); print; exit}' "$ENVF" 2>/dev/null)
FAILS=0
ok(){ printf 'PASS  %s\n' "$*"; }
no(){ printf 'FAIL  %s\n' "$*"; FAILS=$((FAILS+1)); }

# 1 services
for u in neural-mesh nginx; do
  systemctl is-active --quiet "$u" && ok "unit $u active" || no "unit $u NOT active"
done
n=$(systemctl --failed --no-legend --no-pager | wc -l); [ "$n" = "0" ] && ok "0 failed units" || no "$n failed units"

# 2 health + version
H=$(curl -s -m 15 "$BASE/health"); case "$H" in *'"status":"ok"'*) ok "health ok";; *) no "health: ${H:0:160}";; esac
V=$(curl -s -m 15 "$BASE/mesh/stats" | sed -n 's/.*"version":"\([^"]*\)".*/\1/p'); [ -n "$V" ] && ok "mesh version $V" || no "mesh/stats unreadable"

# 3 signer
S=$(curl -s -m 15 "$BASE/helixa/signer-status"); case "$S" in *'"degraded":false'*) ok "signer live";; *) no "signer: ${S:0:140}";; esac

# 4 auth boundary: anonymous recall must be 401
code=$(curl -s -o /dev/null -w '%{http_code}' -m 15 -X POST "$BASE/mesh/recall" -H 'Content-Type: application/json' -d '{"query":"x","limit":1}')
[ "$code" = "401" ] && ok "anonymous /mesh/recall -> 401" || no "anonymous /mesh/recall -> $code (expected 401)"

# 5 deep ledger verify (authenticated, O(ledger))
VR=$(curl -s -m 300 -X POST "$BASE/mesh/ledger/verify" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{}')
case "$VR" in *'"ok":true'*|*'"ok": true'*) ok "ledger verify ok: $(echo "$VR" | head -c 160)";; *) no "ledger verify: $(echo "$VR" | head -c 200)";; esac

# 6 anchor sink on disk matches anchored seq
a=$(echo "$VR" | sed -n 's/.*"anchor_seq":[ ]*\([0-9]*\).*/\1/p')
last=$(tail -1 /var/lib/neural-mesh/anchors.jsonl 2>/dev/null | sed -n 's/.*"seq":[ ]*\([0-9]*\).*/\1/p')
n=$(wc -l < /var/lib/neural-mesh/anchors.jsonl 2>/dev/null || echo 0)
[ -n "$a" ] && [ "$a" = "$last" ] && ok "anchor sink head seq $last == anchor_seq ($n anchors on disk)" || no "anchor sink head seq ${last:-none} vs anchor_seq ${a:-?} ($n lines)"

# 7 docker apps
if command -v docker >/dev/null; then
  bad=$(docker ps --filter health=unhealthy --format '{{.Names}}' | tr '\n' ' ')
  [ -z "$bad" ] && ok "no unhealthy containers ($(docker ps -q | wc -l) running)" || no "unhealthy containers: $bad"
fi

# 8 nginx config
nginx -t >/dev/null 2>&1 && ok "nginx config test" || no "nginx -t failed"

echo "----"
[ "$FAILS" = "0" ] && echo "RESULT PASS (0 failures)" || echo "RESULT FAIL ($FAILS failures)"
exit "$([ "$FAILS" = "0" ] && echo 0 || echo 1)"
