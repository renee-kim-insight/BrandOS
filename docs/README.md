# BrandOS for docs

Brand-themed Word documents for agents. An agent writes Markdown as usual; `brandos_docs` turns it into a `.docx` in the brand, from the same `brand.json` that `apps/` and `adaptive-cards/` use.

![Northwind example report and memo](examples/northwind/preview.png)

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

doc = BrandDocument(load_brand("brand.json"), title="Q3 revenue by region", subtitle="Finance reporting agent")
doc.stats([("$11.6M", "Q3 revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
doc.facts([("Report", "Regional revenue"), ("Data date", "Sep 30, 2026")])
doc.markdown(agent_markdown)
doc.save("q3-revenue.docx")
```

Options: `page="letter"` or `"a4"`, `cover=` one of `gradient`, `primary`, `secondary`, `accent`, `blend`, `night`, and `meta=` for the line under the title. Pass `gradient=[...]` to `load_brand` (or `--gradient` on the command line) when the brand has a signature gradient.

## What it renders

| Block | Method | Markdown |
|---|---|---|
| Headings | `heading(text, level)` | `#`, `##`, `###` |
| Lead line | `lead(text)` | |
| Paragraph | `paragraph(text)` | plain text, `**bold**`, `*italic*`, `` `code` ``, `[links](https://…)` |
| Lists | `bullets(items, numbered=False)` | `-` and `1.` |
| Table | `table(headers, rows, numeric=[…])` | pipe tables; `---:` columns are right aligned |
| Callout | `callout(title, body, kind)` | `> **Title.** body` |
| Key facts | `facts(pairs)` | |
| Stat tiles | `stats(items)` | |
| Image | `image(path, alt, caption)` | |
| Page break | `page_break()` | |

## How the brand shows up

- A full-bleed brand band at the top of page one, the brand mark, then the title, subtitle and a meta line.
- From page two, a thin gradient bar and the brand name in the header. Title and page numbers in every footer.
- The brand font for everything. Heading 1 in a deep primary, other headings in the ink colour.
- Tables with a deep primary header row and white text, quiet zebra rows, numbers right aligned, and the header row repeating on every page.
- Stat tiles in the deep primary, secondary and accent, always in that order.
- Real Word styles (Title, Subtitle, Heading 1 to 3, Lead, Meta, Caption Text, Table Text), so people can keep editing in the brand.

## Rules

- Write Markdown, not layout. The library decides the look; agents decide the words.
- One lead line, near the top. One callout per section at most.
- Every image gets alt text. Colour is never the only signal: callouts always have a title.
- Brand colours are darkened only as far as needed for white text to reach 4.7:1.
- The brand font has to be installed where the file is opened. If it isn't, Word substitutes a similar font. Licensed fonts are never embedded or committed.
- Logos: Word needs PNG or JPG. If `brand.json` points to an SVG logo, a letter mark is used instead.

## Examples

`python examples/build.py` (from this folder) rebuilds `examples/northwind/report.docx` and `memo.docx` from `examples/*.md`.

`brandos_docs/brand.py` is shared with `slides/` and must stay identical; the Check workflow compares them.
