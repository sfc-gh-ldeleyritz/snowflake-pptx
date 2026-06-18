#!/usr/bin/env bash
# qa-export.sh -- Export PPTX slides to JPEG images for visual QA
# Usage: qa-export.sh <output.pptx> [out-dir]
#   out-dir defaults to temp/qa if not specified
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "Usage: qa-export.sh <output.pptx> [out-dir]"
    exit 1
fi

PPTX_PATH="$1"
OUTDIR="${2:-temp/qa}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

mkdir -p "$OUTDIR"

# Check for PowerShell (available on macOS via pwsh)
if command -v pwsh &>/dev/null; then
    echo "Exporting slides from $PPTX_PATH to $OUTDIR (via pwsh)..."
    pwsh -ExecutionPolicy Bypass -File "$SCRIPT_DIR/export-slides.ps1" -PptxPath "$PPTX_PATH" -OutDir "$OUTDIR"
elif command -v libreoffice &>/dev/null && python3 -c "import fitz" 2>/dev/null; then
    echo "Exporting slides from $PPTX_PATH to $OUTDIR (via LibreOffice + PyMuPDF)..."
    # Convert PPTX -> PDF via LibreOffice
    libreoffice --headless --convert-to pdf --outdir "$OUTDIR" "$PPTX_PATH"
    PDF_FILE="$OUTDIR/$(basename "${PPTX_PATH%.*}").pdf"
    # Render PDF pages to JPEG via PyMuPDF
    python3 - "$PDF_FILE" "$OUTDIR" <<'PYEOF'
import sys, fitz
from pathlib import Path
pdf_path, out_dir = sys.argv[1], Path(sys.argv[2])
doc = fitz.open(pdf_path)
for i, page in enumerate(doc):
    mat = fitz.Matrix(1280 / page.rect.width, 720 / page.rect.height)
    page.get_pixmap(matrix=mat).save(str(out_dir / f"slide-{i+1:02d}.jpg"))
    print(f"  slide-{i+1:02d}.jpg")
page_count = len(doc)
doc.close()
print(f"Done — {page_count} slides written to {out_dir}/")
PYEOF
else
    echo "[FAIL] No supported export method found."
    echo "  Install either: pwsh (PowerShell Core) or libreoffice + pymupdf"
    exit 1
fi

echo "[OK] Slides exported to $OUTDIR/"
