#!/bin/bash
# render deck -> PDF -> PNGs
set -e
cd "$(dirname "$0")"
D=${1:-Plastic-Free-21.pptx}
rm -rf render && mkdir render
python3 $SKILL_DIR/scripts/office/soffice.py --headless --convert-to pdf --outdir render "$D" >/dev/null 2>&1
pdftoppm -jpeg -r 80 render/${D%.pptx}.pdf render/s
ls render | head -30
