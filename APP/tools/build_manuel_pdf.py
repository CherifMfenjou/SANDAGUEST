#!/usr/bin/env python3
"""Produit le PDF promoteur à partir du HTML institutionnel (LibreOffice)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
HTML = RACINE / "livrables" / "Manuel-NSANDA-GEST-Promoteur.html"
PDF = RACINE / "livrables" / "Manuel-NSANDA-GEST-Promoteur.pdf"


def main() -> None:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        sys.exit("LibreOffice (soffice) est requis pour produire le manuel PDF.")
    if not HTML.exists():
        sys.exit(f"HTML introuvable : {HTML}")
    subprocess.run(
        [
            soffice,
            "--headless",
            "--norestore",
            "--convert-to",
            "pdf:writer_pdf_Export",
            "--outdir",
            str(PDF.parent),
            str(HTML),
        ],
        check=True,
    )
    print(f"Écrit : {PDF}")


if __name__ == "__main__":
    main()
