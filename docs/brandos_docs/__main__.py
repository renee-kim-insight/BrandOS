"""python -m brandos_docs --brand brand.json --title "Title" --markdown report.md --out report.docx"""
import argparse
from pathlib import Path

from . import BrandDocument, load_brand


def main() -> None:
    ap = argparse.ArgumentParser(prog="brandos_docs", description="Render Markdown as a brand-themed Word document.")
    ap.add_argument("--brand", required=True, help="brand.json")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--meta", default=None, help='Line under the title. Defaults to "<brand> · <today>".')
    ap.add_argument("--markdown", required=True, help="Markdown file with the body")
    ap.add_argument("--out", required=True)
    ap.add_argument("--page", choices=["letter", "a4"], default="letter")
    ap.add_argument("--cover", choices=["aura", "bar", "glow", "gradient", "primary", "secondary", "accent", "blend", "night"], default="aura")
    ap.add_argument("--gradient", help="Four comma-separated hex stops, when the brand has a signature gradient")
    ap.add_argument("--fonts", help="Folder with the brand's licensed font files: real weights, embedded when the licence allows")
    a = ap.parse_args()
    brand = load_brand(a.brand, a.gradient.split(",") if a.gradient else None, a.fonts)
    doc = BrandDocument(brand, a.title, a.subtitle, a.meta, a.page, a.cover)
    doc.markdown(Path(a.markdown).read_text(encoding="utf-8"))
    print(doc.save(a.out))


if __name__ == "__main__":
    main()
