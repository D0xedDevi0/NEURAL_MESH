#!/bin/bash
# Nightly canonical backup. The mesh is the only copy of shared memory now, so this
# uses the SQLite backup API (safe against a live writer) instead of cp.
# Hardened: a corrupt or undersized snapshot exits non-zero so the timer/alerting
# actually sees it instead of a green unit over a bad file.
set -eu
SRC=/opt/data/NEURAL_MESH/mesh.db
DEST=/opt/data/mesh-backups
KEEP=7
ts=$(date -u +%Y%m%dT%H%M%S)
tmp="$DEST/.mesh-$ts.db.part"
out="$DEST/mesh-$ts.db"

if ! python3 - "$SRC" "$tmp" <<'PY'
import sqlite3, sys
src, dst = sys.argv[1], sys.argv[2]
src_uri = f"file:{src}?mode=ro"
with sqlite3.connect(src_uri, uri=True) as s, sqlite3.connect(dst) as d:
    s.backup(d)
    d.execute("PRAGMA journal_mode=DELETE")
    ok = d.execute("PRAGMA integrity_check").fetchone()[0]
    n = d.execute("SELECT count(*) FROM nodes").fetchone()[0]
if ok != "ok":
    raise SystemExit(f"integrity check failed: {ok}")
if n < 1:
    raise SystemExit("snapshot has zero rows")
print(f"snapshot ok: {n} nodes, integrity={ok}")
PY
then
  rm -f "$tmp"
  echo "backup failed; live db untouched" >&2
  exit 1
fi

mv "$tmp" "$out"
chmod 600 "$out"

# keep the newest KEEP snapshots
ls -1t "$DEST"/mesh-*.db 2>/dev/null | tail -n +$((KEEP + 1)) | xargs -r rm -f
echo "wrote $out"
