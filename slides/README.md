# BrandOS for slides

Brand-themed PowerPoint decks for agents. An agent writes a short outline (JSON or Markdown); `brandos_slides` turns it into a 16:9 `.pptx` in the brand, from the same `brand.json` that `apps/`, `adaptive-cards/` and `docs/` use.

![Northwind example deck](examples/northwind/preview.png)

## Install

```
pip install ./slides      # from the BrandOS folder; needs Python 3.10+
```

## Use it

```
python -m brandos_slides --brand path/to/brand.json --outline deck.json --out deck.pptx
python -m brandos_slides --brand path/to/brand.json --markdown deck.md --out deck.pptx
```

From an agent's code:

```python
from brandos_slides import BrandDeck, load_brand

deck = BrandDeck(load_brand("brand.json"))
deck.title("Q3 revenue review", "Finance reporting agent", meta="Northwind · October 2026")
deck.stats("Q3 at a glance", [("$11.6M", "Revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
deck.bullets("What changed", ["Ontario renewals closed early", "Pricing held"], lead="Ontario carried the quarter.")
deck.notes("Mention the Alberta renewal.")
deck.save("q3.pptx")
```

## Slide types

| Type | Method | Use for |
|---|---|---|
| Title | `title(title, subtitle, meta, background)` | The first slide, on a brand surface |
| Section | `section(title, subtitle, background)` | Numbered section openers |
| Bullets | `bullets(title, points, lead)` | Up to five points, with an optional lead line |
| Two columns | `two_column(title, (head, points), (head, points))` | Comparisons, risks and next steps |
| Stats | `stats(title, [(value, label)], caption)` | Two to four headline numbers |
| Table | `table(title, headers, rows, numeric, caption)` | Up to seven rows |
| Chart | `chart(title, categories, {series: values}, kind, number_format)` | Native, editable column, bar or line charts |
| Quote | `quote(text, attribution, title)` | One pull quote |
| Image | `image(title, path, alt, caption)` | A picture with alt text |
| Closing | `closing(title, subtitle, background)` | The last slide |

`outline([...])` takes the same types as a list of dicts with a `type` key and an optional `notes` key; see `examples/deck.json`.

Markdown outline (`examples/deck.md`): the first `#` is the title slide and the line after it the subtitle; later `#` lines are sections; each `##` is a content slide. A list becomes a bullets slide (a plain sentence above it becomes the lead), a pipe table becomes a table slide, a `> quote - who` line a quote slide, and `Notes:` lines speaker notes.

Backgrounds: `aura` (default, like the BrandOS app), `gradient`, `primary`, `secondary`, `accent`, `blend`, `night`. Pass `fonts_dir=` to `load_brand` (or `--fonts`) to use the brand font's real weights.

## How the brand shows up

- Like the BrandOS app: every slide on a soft brand aura, with an eyebrow in the brand colour and large Medium titles. Darker surfaces (gradient, primary, night and so on) are there for bolder openers.
- Content on white featured cards with a soft shadow (stats, tables, charts, two columns) or glass rows (bullets). Stats are separate boxes, never a strip divided by lines.
- The logo or brand name and the slide number at the bottom. Chart series in the deep primary, secondary and accent, always in that order.
- The theme itself is rewritten with the brand colours and fonts, so slides people add by hand are on brand too.

## Rules

- Every slide has a real title, so the outline and screen readers work. Decorative images are marked decorative; pictures need alt text.
- One idea per slide. Five bullets at most, seven table rows at most, four stats at most.
- Numbers come from the agent's data, never invented for a chart.
- The brand font has to be installed where the deck is opened; PowerPoint substitutes otherwise. Licensed font files are never committed.
- Logos: PowerPoint needs PNG or JPG. If `brand.json` points to an SVG logo, a letter mark is used instead.

## Examples

`python examples/build.py` (from this folder) rebuilds `examples/northwind/q3-review.pptx` (from `deck.json`) and `rollout-update.pptx` (from `deck.md`).

`brandos_slides/brand.py` is shared with `docs/` and must stay identical; the Check workflow compares them.
