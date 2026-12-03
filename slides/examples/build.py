"""Builds the example decks for the Northwind demo brand. Run from the slides folder: python examples/build.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from brandos_slides import BrandDeck, load_brand  # noqa: E402

brand = load_brand(HERE.parent.parent / "apps/brand/examples/northwind.brand.json")
out = HERE / "northwind"
BrandDeck(brand).outline(json.loads((HERE / "deck.json").read_text(encoding="utf-8"))).save(out / "q3-review.pptx")
BrandDeck(brand).markdown((HERE / "deck.md").read_text(encoding="utf-8")).save(out / "rollout-update.pptx")
print("Built", out)
