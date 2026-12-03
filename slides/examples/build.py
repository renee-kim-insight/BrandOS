"""Builds the example decks for every brand in examples/brands.json (Insight and a plain, unbranded one).
Run from the slides folder: python examples/build.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from brandos_slides import BrandDeck, load_brand  # noqa: E402
from showcase import showcase  # noqa: E402

for entry in json.loads((HERE / "brands.json").read_text(encoding="utf-8"))["brands"]:
    brand = load_brand(HERE / entry["file"], entry.get("gradient"))
    out = HERE / brand.slug
    outline = json.loads((HERE / "deck.json").read_text(encoding="utf-8").replace("{brand}", brand.name))
    BrandDeck(brand).outline(outline).save(out / "q3-review.pptx")
    BrandDeck(brand).markdown((HERE / "deck.md").read_text(encoding="utf-8")).save(out / "rollout-update.pptx")
    showcase(BrandDeck(brand, footer="Agent experience platform · Q4 2026"), brand.name).save(out / "showcase.pptx")
    print("Built", out)
