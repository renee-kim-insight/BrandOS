# BrandOS for docs

Brand-themed Word documents for agents. An agent writes Markdown as usual; `brandos_docs` turns it into a `.docx` in the brand, from the same `brand.json` that `apps/` and `adaptive-cards/` use.

**Works on its own.** Download just this folder: it has everything it needs (Python 3.10+). Two example brands come with it in `examples/`: `insight.brand.json` (Insight) and `plain.brand.json` (unbranded). To make a `brand.json` for another brand, copy one of them, or use the BrandOS app tools in `apps/`.

![Insight example report, proposal and memo](examples/insight/preview.png)


**Look less AI.** When someone asks to make output look less AI, less generic or less templated, read [`LESS-AI.md`](LESS-AI.md). It lists the tells to look for and three fixes for each, for the person to choose from.


**Letter spacing.** If the brand sets `fonts.sans.letterSpacing` in `brand.json` (Insight: `"-4%"`), it is applied to every run in the brand font when the file is saved. Code keeps normal spacing.

## Install

```
pip install ./docs        # from the BrandOS folder; needs Python 3.10+
```

## Use it

From the command line:

```
python -m brandos_docs --brand path/to/brand.json --title "Q3 revenue by region" \
  --subtitle "Finance reporting agent" --markdown report.md --out report.docx
```

From an agent's code:

```python
from brandos_docs import BrandDocument, load_brand

brand = load_brand("brand.json", fonts_dir="path/to/licensed/fonts")   # fonts_dir is optional
doc = BrandDocument(brand, title="Q3 revenue by region", subtitle="Finance reporting agent")
doc.stats([("$11.6M", "Q3 revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
doc.facts([("Report", "Regional revenue"), ("Data date", "Sep 30, 2026")])
doc.summary("Key takeaways", ["Revenue up 3.8% on Q2", "Ontario grew fastest"])
doc.markdown(agent_markdown)
doc.save("q3-revenue.docx")
```

Options: `page="letter"` or `"a4"`, `cover=` one of `aura` (default), `glow`, `bar`, flat `primary`, `secondary`, `accent`, `ink`, `paper`, `gradient`, or `blend`, `night`, and `meta=` for the line under the title. Pass `gradient=[...]` to `load_brand` (or `--gradient`) when the brand has a signature gradient, and `fonts_dir=` (or `--fonts`) to use the brand font's real weights.

## What it renders

| Block | Method | Markdown |
|---|---|---|
| Headings | `heading(text, level)` | `#`, `##`, `###` |
| Lead line | `lead(text)` | |
| Paragraph | `paragraph(text)` | plain text, `**bold**`, `*italic*`, `` `code` ``, `[links](https://…)` |
| Lists | `bullets(items, numbered=False)` | `-` and `1.` |
| Table | `table(headers, rows, numeric=[…], caption=…)` | pipe tables; `---:` columns are right aligned |
| Table with totals and status | `table(…, widths=[2, 1, 1], total=True)`, a cell as `("On track", "success")` | |
| Comparison table | `table(…, highlight=column)` | |
| Callout | `callout(title, body, kind)`: note, success, warning, error | `> **Title.** body` |
| Key facts | `facts(pairs)` | |
| Stat boxes | `stats(items)` | |
| Key takeaways | `summary(title, points)` | |
| Cards | `cards([(title, body)], eyebrows=[…])` | |
| Steps and timeline | `steps([(title, body)], dates=[…])` | |
| Checklist | `checklist([(text, done)])` | |
| Progress bars | `progress([(label, 0.0 to 1.0, figure)])` | |
| Pull quote | `quote(text, who)` | |
| Sign-off | `signoff([(name, role)])` | |
| Divider | `divider()` | |
| Image | `image(path, alt, caption)` | |
| Page break | `page_break()` | |

## How the brand shows up

- Like the BrandOS app: a soft brand aura behind the top of page one, the logo (or the brand name), an eyebrow in the brand colour, a large Medium title and a muted meta line.
- From page two, a thin gradient bar and the logo in the header. Title and Page X of Y in every footer.
- The brand font for everything, with its real Medium and Demi Bold weights when `fonts_dir` is given. Headings get their size from scale, not heavy weight.
- Open tables: a muted header over a firm rule, hairlines between rows, no fills, numbers right aligned, the header repeating on every page.
- Boxes (stat boxes, cards, callouts, sign-off) on a faint brand tint with a hairline edge. Numbers are never a strip divided by lines.
- Callouts and status pills in brand colours only: `success`, `warning` and `danger` from `brand.json` when set, otherwise the primary, accent and secondary.
- Business spacing: Word's Moderate margins (0.75in sides), 1.15 line spacing, 8pt after paragraphs, more space above headings than below, and the same 12pt around every boxed block. Short blocks never split across pages.
- Real Word styles (Title, Eyebrow, Heading 1 to 3, Lead, Meta, Caption Text, Table Text), so people can keep editing in the brand.

## Rules

- Write Markdown, not layout. The library decides the look; agents decide the words.
- One lead line, near the top. One callout per section at most.
- Every image gets alt text. Colour is never the only signal: callouts always have a title.
- Brand colours are darkened only as far as needed for white text to reach 4.7:1.
- Fonts: with `fonts_dir`, fonts whose licence allows embedding are embedded in the file, so it looks right on computers without them. Otherwise the brand font has to be installed where the file is opened. Licensed font files are never committed.
- Logos: Word needs PNG or JPG. If `brand.json` points to an SVG logo, a letter mark is used instead.

## Examples

`python examples/build.py` (from this folder) rebuilds the report, memo and proposal for each brand in `examples/brands.json`, into `examples/insight/` and `examples/plain/`. The proposal uses most of the components.

`brandos_docs/brand.py` is shared with `slides/` and must stay identical; the Check workflow compares them.
