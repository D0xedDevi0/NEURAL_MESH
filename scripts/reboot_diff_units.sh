#!/usr/bin/env bash
# Units that were running before the reboot and are NOT running after it.
BASE=/opt/data/NEURAL_MESH/scripts/reboot_baseline_units.txt
[ -f "$BASE" ] || { echo "NO_BASELINE"; exit 0; }
NOW=$(mktemp)
systemctl list-units --type=service --state=running --no-legend --no-pager | awk '{print $1}' | sed 's/\.service$//' | sort > "$NOW"
comm -23 "$BASE" "$NOW" | grep -vE '^(user@0|getty@tty1|unattended-upgrades|ModemManager|fwupd|udisks2|snapd|qemu-guest-agent|systemd-timesyncd)$' || true
rm -f "$NOW"
