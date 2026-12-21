#!/usr/bin/env bash
# Worker-side identity-registry pin-drift watchdog (invoked by Hermes cron
# 86f5e7829bf1, daily 0 9 * * *). Independently re-checks the VPS production
# agent-identity registry against a PREFIX head pinned in git, from a DIFFERENT
# host than the registry. This is a WATCHDOG: silent when healthy, ONE alert
# block when something is wrong, and it NEVER auto-repairs or re-pins.
#
# This file is the CANONICAL, git-backed source. The cron invokes it in place at
# /opt/data/NEURAL_MESH/scripts/pin-drift-check.sh (the repo checkout is
# persistent on the worker), so the watchdog is regenerable from git if the host
# is ever rebuilt — the original defect was a loose worker file that vanished
# with no source of truth.
#
# Contract (matches the cron prompt exactly):
#   · healthy        -> no output, exit 0                (cron replies [SILENT])
#   · drift / pin /  -> print ONE alert block, exit 0    (cron replies the alert
#     unreachable       verbatim; detection surfaces WITHOUT the cron erroring)
#
# Logic + tests:  scripts/pin_drift_check.py · tests/test_pin_drift_check.py
# Pin (independent):  /opt/data/ops/neural-mesh/identity-pin.json — its
#     authoritative value is the git-committed v0.48.0 record, so the pin is
#     recoverable even if the worker file is lost. Never re-derive it from the
#     registry under test (docs/identity-registry.md).
# Contract docs:  docs/identity-registry.md · docs/v048-release-verification.md
#
# Testing hook: set PIN_DRIFT_REGISTRY to a local identities.jsonl copy to skip
# the ssh pull (proves the drift branch offline). Unset -> pull the live registry.
set -uo pipefail

REPO="/opt/data/NEURAL_MESH"
VENV_PY="/opt/data/ops/neural-mesh/venv/bin/python"
PIN="/opt/data/ops/neural-mesh/identity-pin.json"
SSH_CONFIG="/opt/data/.ssh/config"
SSH_HOST="dev-vps"
REMOTE_REGISTRY="/var/lib/neural-mesh/identities.jsonl"
CHECKER="$REPO/scripts/pin_drift_check.py"

alert() {  # $1 = kind, $2 = detail/verdict-json  -> ONE block on stdout, exit 0
  printf '%s\n' \
"🟦 NEURAL_MESH identity-registry PIN-DRIFT ALERT
   kind:    $1
   detail:  $2
   registry: $REMOTE_REGISTRY @ $SSH_HOST
   pin:      $PIN  (authority: git docs/v048-release-verification.md, prefix head)
   The daily independent re-check found the identity registry changed outside the
   reviewed path, was truncated/rewritten, or its inputs are unusable. Check the
   pinned labels (d0xeddev, self) FIRST. Do NOT auto-repair and do NOT re-pin from
   the suspect registry (docs/identity-registry.md) — that is circular."
  exit 0
}

# env / pin prerequisites (fail-closed -> alert, never error-loop)
[ -x "$VENV_PY" ] || alert "env-error" "durable verifier venv missing at $VENV_PY"
[ -r "$PIN" ]     || alert "pin-error" "pin file unreadable at $PIN"

TMP=""
if [ -n "${PIN_DRIFT_REGISTRY:-}" ]; then
  SRC="$PIN_DRIFT_REGISTRY"                      # offline/testing override
else
  TMP="$(mktemp -t identities-pull.XXXXXX.jsonl)"
  trap '[ -n "$TMP" ] && rm -f "$TMP"' EXIT
  if ! ssh -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=15 "$SSH_HOST" \
        "cat '$REMOTE_REGISTRY'" > "$TMP" || [ ! -s "$TMP" ]; then
    alert "pull-failed" "could not read remote identity registry from $SSH_HOST"
  fi
  SRC="$TMP"
fi

rc=0
verdict="$("$VENV_PY" "$CHECKER" --registry "$SRC" --pin "$PIN" 2>&1)" || rc=$?

if [ "$rc" -eq 0 ]; then
  exit 0                                          # authentic -> silent
fi
# any non-zero (drift 1 / pin-error 2 / other) -> ONE alert block, exit 0
kind="$(printf '%s' "$verdict" | sed -n 's/.*"kind": *"\([^"]*\)".*/\1/p' | head -1)"
alert "${kind:-check-failed}" "$verdict"
