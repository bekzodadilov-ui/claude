#!/usr/bin/env bash
# Build the deck and render preview PNGs (LibreOffice) into previews/.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build_deck.py . Cuban_Missile_Crisis_Research_Proposal.pptx
mkdir -p build && QA_FLATTEN=1 python3 scripts/build_deck.py . build/qa.pptx >/dev/null
soffice --headless --convert-to pdf --outdir build build/qa.pptx >/dev/null 2>&1
rm -f previews/*.png && pdftoppm -r 72 -png build/qa.pdf previews/slide
