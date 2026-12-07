"""Builds the example documents for every brand in examples/brands.json (Insight and a plain, unbranded one).
Run from the docs folder: python examples/build.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from brandos_docs import BrandDocument, load_brand  # noqa: E402



def build(brand, out: Path) -> None:

    report = BrandDocument(brand, "Q3 revenue by region", "Finance reporting agent", meta=f"{brand.name} · Data as of Sep 30, 2026")
    report.stats([("$11.6M", "Q3 revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
    report.facts([("Report", "Regional revenue"), ("Data date", "Sep 30, 2026"), ("Source", "Dynamics 365 Finance")])
    report.markdown((HERE / "report.md").read_text(encoding="utf-8"))
    report.callout("Data is final", "All four regions have closed their books.", "success")
    report.save(out / "report.docx")

    memo = BrandDocument(brand, "Brand cards for every agent", "Memo to agent owners", meta=f"{brand.name} · Platform team", cover="primary")
    memo.lead("Every agent will look and sound the same, starting January 12.")
    memo.markdown((HERE / "memo.md").read_text(encoding="utf-8").replace("{brand}", brand.name))
    memo.save(out / "memo.docx")

    proposal = BrandDocument(brand, "Agent experience platform", "Proposal", meta=f"{brand.name} · Platform team · December 2026")
    proposal.lead("We recommend partnering on the agent experience platform: live in three months, fully on brand, with a shared roadmap.")
    proposal.summary("Key takeaways", ["Partnering is **$320K** in year one, $320K less than building",
                                       "Launch in three months, six months sooner than building",
                                       "We keep full control of the brand and the agent cards"])
    proposal.heading("Options")
    proposal.cards([("Build", "Own the roadmap and the data. Nine months to launch."),
                    ("Buy", "Live in six weeks. Less control over the look."),
                    ("Partner", "Shared roadmap and brand. Three months to launch.")],
                   eyebrows=["Option A", "Option B", "Option C"])
    proposal.table(["", "Build", "Buy", "Partner"],
                   [["Time to launch", "9 months", "6 weeks", "3 months"], ["First-year cost", "$640K", "$210K", "$320K"],
                    ["Fits our brand", "Fully", "Partly", "Fully"], ["Who maintains it", "Us", "Vendor", "Shared"]],
                   highlight=3, caption="Partner is recommended.")
    proposal.quote("The new cards cut our support tickets in half. People finally know what the agent is asking.",
                   "Dana Ruiz, Service Desk lead")
    proposal.heading("Plan")
    proposal.steps([("Pilot with two agents", "Platform team tests the cards in Teams."),
                    ("All new agents", "Agent owners use the shared components."),
                    ("Existing agents moved", "Every agent on the brand card set.")], dates=["Jan 12", "Feb 2", "Mar 31"])
    proposal.heading("Budget")
    proposal.table(["Workstream", "Owner", "Status", "Budget"],
                   [["Agent cards", "Platform team", ("On track", "success"), "$120K"],
                    ["Word and PowerPoint", "Brand team", ("At risk", "warning"), "$80K"],
                    ["Teams rollout", "IT", ("Blocked", "error"), "$45K"],
                    ["Training", "Enablement", ("Planned", "note"), "$75K"],
                    ["Total", "", "", "$320K"]], [3], widths=[2.2, 1.4, 1.2, 1], total=True)
    proposal.heading("Readiness")
    proposal.progress([("Brand components", 0.92, "92%"), ("Agent templates", 0.71, "71%"), ("Teams approval", 0.48, "48%")])
    proposal.heading("Before launch", 2)
    proposal.checklist([("Brand file approved by Marketing", True), ("Fonts licensed for embedding", True),
                        ("Pilot agents chosen", False), ("Teams admin approval", False)])
    proposal.heading("Approval")
    proposal.signoff([("Dana Ruiz", "Service Desk lead"), ("Sam Lee", "Finance"), ("Priya Shah", "Marketing")])
    proposal.save(out / "proposal.docx")


for entry in json.loads((HERE / "brands.json").read_text(encoding="utf-8"))["brands"]:
    brand = load_brand(HERE / entry["file"], entry.get("gradient"))
    out = HERE / brand.slug
    build(brand, out)
    print("Built", out)
