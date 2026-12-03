"""Builds the example documents for the Northwind demo brand. Run from the docs folder: python examples/build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from brandos_docs import BrandDocument, load_brand  # noqa: E402

brand = load_brand(HERE.parent.parent / "apps/brand/examples/northwind.brand.json")
out = HERE / "northwind"

report = BrandDocument(brand, "Q3 revenue by region", "Finance reporting agent", meta="Northwind · Data as of Sep 30, 2026")
report.stats([("$11.6M", "Q3 revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
report.facts([("Report", "Regional revenue"), ("Data date", "Sep 30, 2026"), ("Source", "Dynamics 365 Finance")])
report.markdown((HERE / "report.md").read_text(encoding="utf-8"))
report.callout("Data is final", "All four regions have closed their books.", "success")
report.save(out / "report.docx")

memo = BrandDocument(brand, "Brand cards for every agent", "Memo to agent owners", meta="Northwind · Platform team", cover="blend")
memo.lead("Every agent will look and sound the same, starting January 12.")
memo.markdown((HERE / "memo.md").read_text(encoding="utf-8"))
memo.save(out / "memo.docx")
print("Built", out)
