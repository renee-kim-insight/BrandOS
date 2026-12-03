"""python -m brandos_slides --brand brand.json (--outline deck.json | --markdown deck.md) --out deck.pptx"""
import argparse
import json
from pathlib import Path

from . import BrandDeck, load_brand


def main() -> None:
    ap = argparse.ArgumentParser(prog="brandos_slides", description="Build a brand-themed PowerPoint deck.")
    ap.add_argument("--brand", required=True, help="brand.json")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--outline", help="JSON list of slides, see README")
    src.add_argument("--markdown", help="Markdown outline, see README")
    ap.add_argument("--out", required=True)
    ap.add_argument("--footer", default=None, help="Footer text. Defaults to the brand name.")
    ap.add_argument("--gradient", help="Four comma-separated hex stops, when the brand has a signature gradient")
    ap.add_argument("--fonts", help="Folder with the brand's licensed font files, for their real weights")
    a = ap.parse_args()
    brand = load_brand(a.brand, a.gradient.split(",") if a.gradient else None, a.fonts)
    deck = BrandDeck(brand, a.footer)
    if a.outline:
        deck.outline(json.loads(Path(a.outline).read_text(encoding="utf-8")))
    else:
        deck.markdown(Path(a.markdown).read_text(encoding="utf-8"))
    print(deck.save(a.out))


if __name__ == "__main__":
    main()
