# BrandOS for docs
Branded Word documents for agents. Your agent writes Markdown like it always does, and BrandOS turns it into a `.docx` in the client's brand that people can keep editing in Word.

![Version 2.2.1](https://img.shields.io/badge/version-2.2.1-ddf4ff?style=flat&labelColor=555) ![Needs Python 3.10+](https://img.shields.io/badge/needs-Python%203.10%2B-ddf4ff?style=flat&labelColor=555) ![Makes Word files](https://img.shields.io/badge/makes-Word%20.docx-e6e0ff?style=flat&labelColor=555)

> [!NOTE]
> **Audience:** anyone whose agent produces reports, memos, proposals or briefs that should look like the client's brand.
>
> **Works on its own.** Download just this folder. It comes with two example brands in `examples/`: `insight.brand.json` (Insight) and `plain.brand.json` (no brand).

**Jump to:** [How it works](#how-it-works) · [Step 1: Install](#step-1) · [Step 2: Make a document](#step-2) · [Step 3: Use it from your agent](#step-3) · [What you can put in](#blocks) · [How the brand shows up](#brand) · [Rules](#rules)

![An Insight report, proposal and memo made with BrandOS](examples/insight/preview.png)

<a id="how-it-works"></a>

## 🗺 How it works

```mermaid
flowchart LR
  A["Your agent<br/>writes Markdown"] --> C["brandos_docs"]
  B["brand.json"] --> C
  C --> D["Branded .docx<br/>real Word styles"]
```

Your agent decides the words. BrandOS decides the look.

<a id="step-1"></a>

## 1️⃣ Step 1: Install

From the BrandOS folder:

```bash
pip install ./docs
```

<a id="step-2"></a>

## 2️⃣ Step 2: Make a document

```bash
python -m brandos_docs --brand path/to/brand.json --title "Q3 revenue by region" --markdown report.md --out report.docx
```

Open `report.docx` in Word. That's it.

> [!TIP]
> **Try it with the examples first:** `python examples/build.py` (from this folder) builds a report, a memo and a proposal for both example brands into `examples/insight/` and `examples/plain/`.

<details>
<summary>All the options</summary>

| Option | What it does |
|---|---|
| `--subtitle "..."` | A line under the title |
| `--meta "..."` | The small line under that. Defaults to the brand name and today's date |
| `--page letter` or `a4` | Page size. Letter by default |
| `--cover aura` | The first page's background: `aura` (default), `glow`, `bar`, `gradient`, `primary`, `secondary`, `accent`, `blend` or `night` |
| `--gradient "#hex,#hex,#hex,#hex"` | When the brand has a signature gradient |
| `--fonts path/to/fonts` | Folder with the brand's licensed font files, for their real weights. Fonts whose licence allows it are embedded in the file |

</details>

<a id="step-3"></a>

## 3️⃣ Step 3: Use it from your agent

```python
from brandos_docs import BrandDocument, load_brand

brand = load_brand("brand.json")
doc = BrandDocument(brand, title="Q3 revenue by region")
doc.stats([("$11.6M", "Q3 revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
doc.summary("Key takeaways", ["Revenue up 3.8% on Q2", "Ontario grew fastest"])
doc.markdown(agent_markdown)
doc.save("q3-revenue.docx")
```

<a id="blocks"></a>

## 🧱 What you can put in

Most things come straight from Markdown. The rest are one line of Python.

| Block | From Markdown | From Python |
|---|---|---|
| Headings | `#`, `##`, `###` | `heading(text, level)` |
| Paragraphs, bold, italic, code, links | plain text, `**bold**`, `*italic*`, `` `code` ``, `[link](https://…)` | `paragraph(text)` |
| Lists | `-` and `1.` | `bullets(items, numbered=False)` |
| Tables | pipe tables; `---:` columns are right aligned | `table(headers, rows)` |
| Callout | `> **Title.** text` | `callout(title, body, kind)` |
| Lead line | | `lead(text)` |
| Key facts | | `facts(pairs)` |
| Numbers, each in its own box | | `stats(items)` |
| Key takeaways | | `summary(title, points)` |
| Options side by side | | `cards([(title, body)])` |
| Steps or a timeline | | `steps([(title, body)], dates=[…])` |
| Checklist | | `checklist([(text, done)])` |
| Progress bars | | `progress([(label, 0 to 1, figure)])` |
| Pull quote | | `quote(text, who)` |
| Sign-off | | `signoff([(name, role)])` |
| Image | | `image(path, alt, caption)` |
| Divider or page break | | `divider()`, `page_break()` |

<details>
<summary>More table options</summary>

- Totals row and status pills: `table(…, widths=[2, 1, 1], total=True)`, with a cell like `("On track", "success")`
- Highlight one column to compare: `table(…, highlight=column)`
- Right-align number columns: `table(…, numeric=[1, 2])`

</details>

<a id="brand"></a>

## 🎨 How the brand shows up

- **Page one** has the brand's soft glow behind the top, the logo, a large title and a short line under it.
- **Every other page** has a thin gradient bar and the logo in the header, and the title and page number in the footer.
- **The brand font for everything**, with real weights when you pass `--fonts`, and the brand's letter spacing if it sets one (Insight: -4%).
- **Clean tables:** a quiet header over a firm line, thin lines between rows, numbers right aligned, and the header repeating on every page.
- **Boxes** (numbers, options, callouts) on a faint brand tint. Numbers always sit in their own boxes.
- **Real Word styles** (Title, Heading 1 to 3, Lead, Caption and so on), so people can keep editing in the brand.

<a id="rules"></a>

## ✅ Rules

- **Write Markdown, not layout.** The library decides the look; your agent decides the words.
- **One lead line near the top, and one callout per section at most.**
- **Every image needs alt text.** Colour is never the only signal; callouts always have a title.
- **Licensed fonts are never committed.** Without `--fonts`, the brand font has to be installed where the file is opened.
- **Logos must be PNG or JPG.** If the brand file points to an SVG, a letter mark is used instead.
- **Make it look less AI:** see [`LESS-AI.md`](LESS-AI.md) for the giveaways and three fixes for each.

<details>
<summary>For maintainers</summary>

`brandos_docs/brand.py` is shared with `slides/` and must stay identical; the Check workflow compares them. After changing the library, run `python examples/build.py` to rebuild the examples.

</details>
