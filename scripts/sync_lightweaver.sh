#!/usr/bin/env bash
# Copies the Lightweaver files the site needs from the master in kufuwari/cryptic.
# Never edit static/lightweaver/ by hand: change Lightweaver in cryptic, then run this.
#
# Usage: scripts/sync_lightweaver.sh [path-to-cryptic-checkout]   (default: ../cryptic)
set -euo pipefail

SRC="${1:-../cryptic}/lightweaver"
DEST="$(dirname "$0")/../static/lightweaver"

if [ ! -f "$SRC/tokens.css" ]; then
  echo "Lightweaver not found at $SRC" >&2
  exit 1
fi

mkdir -p "$DEST"
cp "$SRC/tokens.css" "$DEST/tokens.css"
cp "$SRC/components/bundle.js" "$DEST/bundle.js"
# bundle.css loads Google Fonts via @import. The site self-hosts its fonts
# (GDPR), so that line is dropped here.
grep -v "^@import url('https://fonts.googleapis.com" "$SRC/components/bundle.css" > "$DEST/bundle.css"

COMMIT="$(git -C "$SRC/.." rev-parse --short HEAD 2>/dev/null || echo unknown)"
echo "Synced from kufuwari/cryptic@$COMMIT on $(date +%F)" > "$DEST/SOURCE.txt"
echo "Lightweaver synced from cryptic@$COMMIT"
