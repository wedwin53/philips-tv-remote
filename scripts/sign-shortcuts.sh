#!/bin/sh
# Sign the generated shortcuts so iPhone/iPad can import them (iOS 15+ refuses
# unsigned files). Run on a Mac (macOS 12+) signed in to iCloud:
#
#   sh scripts/sign-shortcuts.sh
#
# Reads shortcuts/unsigned/*.shortcut, writes signed copies to shortcuts/,
# which is what the web page links to. Then commit and push shortcuts/.
set -eu
cd "$(dirname "$0")/.."
command -v shortcuts >/dev/null || { echo "Necesitas macOS 12+ (comando 'shortcuts')." >&2; exit 1; }
for f in shortcuts/unsigned/*.shortcut; do
  out="shortcuts/$(basename "$f")"
  shortcuts sign --mode anyone --input "$f" --output "$out"
  echo "firmado: $out"
done
