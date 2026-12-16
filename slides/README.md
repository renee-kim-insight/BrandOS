# BrandOS for slides
Branded PowerPoint decks for agents. Your agent writes a short outline, and BrandOS turns it into a 16:9 `.pptx` in the client's brand, with smooth transitions and charts people can still edit.

![Version 2.2.0](https://img.shields.io/badge/version-2.2.0-ddf4ff?style=flat&labelColor=555) ![Needs Python 3.10+](https://img.shields.io/badge/needs-Python%203.10%2B-ddf4ff?style=flat&labelColor=555) ![Makes PowerPoint files](https://img.shields.io/badge/makes-PowerPoint%20.pptx-e6e0ff?style=flat&labelColor=555)

> [!NOTE]
> **Audience:** anyone whose agent produces updates, reviews or pitches as slides that should look like the client's brand.
>
> **Works on its own.** Download just this folder. It comes with two example brands in `examples/`: `insight.brand.json` (Insight) and `plain.brand.json` (no brand).

**Jump to:** [How it works](#how-it-works) · [Step 1: Install](#step-1) · [Step 2: Write an outline](#step-2) · [Step 3: Make the deck](#step-3) · [Step 4: Use it from your agent](#step-4) · [Slide types](#slide-types) · [Photos and motion](#photos-motion) · [Rules](#rules)

![An Insight deck made with BrandOS](examples/insight/preview.png)

<a id="how-it-works"></a>

## 🗺 How it works

```mermaid
flowchart LR
  A["Your agent<br/>writes an outline<br/>Markdown or JSON"] --> C["brandos_slides"]
  B["brand.json"] --> C
  C --> D["Branded .pptx<br/>editable charts,<br/>Morph transitions"]
```

<a id="step-1"></a>

## 1️⃣ Step 1: Install

From the BrandOS folder:

```bash
pip install ./slides
```

<a id="step-2"></a>

## 2️⃣ Step 2: Write an outline

The easiest way is Markdown. Each `##` is one slide.

```markdown
# Q3 revenue review
Finance reporting agent

## What changed
Ontario carried the quarter.
- Ontario renewals closed early
- Pricing held in every region

## By region
| Region | Revenue |
|---|---:|
| Ontario | $4.2M |
| Quebec | $2.9M |

> Best quarter for renewals since 2024 - Maya Chen

Notes: Mention the Alberta renewal.
```

| You write | You get |
|---|---|
| The first `#` and the line under it | The title slide |
| Any later `#` | A section slide |
| `##` with a list | A bullets slide (a sentence above the list becomes the lead) |
| `##` with a pipe table | A table slide |
| `> quote - who` | A quote slide |
| `![alt](photo.jpg)` on its own line | A photo slide (beside a list, the photo sits next to it) |
| `Notes:` | Speaker notes |

> [!TIP]
> **Want more slide types?** Use a JSON outline instead. It can use every type in [Slide types](#slide-types). See [`examples/deck.json`](examples/deck.json).

<a id="step-3"></a>

## 3️⃣ Step 3: Make the deck

```bash
python -m brandos_slides --brand path/to/brand.json --markdown deck.md --out deck.pptx
python -m brandos_slides --brand path/to/brand.json --outline deck.json --out deck.pptx
```

Open the `.pptx` in PowerPoint and present.

> [!TIP]
> **Try it with the examples first:** `python examples/build.py` (from this folder) builds three decks for both example brands into `examples/insight/` and `examples/plain/`, including `showcase.pptx`, which uses every layout.

<a id="step-4"></a>

## 4️⃣ Step 4: Use it from your agent

```python
from brandos_slides import BrandDeck, load_brand

deck = BrandDeck(load_brand("brand.json"))
deck.title("Q3 revenue review", "Finance reporting agent")
deck.stats("Q3 at a glance", [("$11.6M", "Revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
deck.bullets("What changed", ["Ontario renewals closed early", "Pricing held"], lead="Ontario carried the quarter.")
deck.notes("Mention the Alberta renewal.")
deck.save("q3.pptx")
```

<a id="slide-types"></a>

## 🧱 Slide types

| Type | Use it for |
|---|---|
| `title` | The first slide; with a photo it fills the right side |
| `agenda` | Up to eight rows |
| `section` | Opening a new part of the deck |
| `bullets` | Up to six points, optionally beside a photo |
| `split` | Words on one side, a photo on the other |
| `cards` | Two to four options or pillars |
| `statement` | One sentence, very large |
| `icon_grid` | Three to six features, each with an icon |
| `numbered` | Three or four reasons or findings |
| `process` | Three to five steps joined by arrows |
| `two_column` | Comparisons, risks and next steps |
| `stats` | Two to four numbers, each in its own box |
| `big_number` | The one figure to remember |
| `kpi` | A headline number beside its chart |
| `chart` | Column, bar or line charts people can edit |
| `rings` | Shares of a whole |
| `timeline` | A plan or history, up to five steps |
| `table` | Up to seven rows |
| `team` | Three to six people with photos |
| `quote` | One pull quote, optionally beside a photo |
| `photo`, `gallery`, `image` | A full photo, three to six photos, or a screenshot or diagram |
| `closing` | The last slide |

<details>
<summary>Backgrounds</summary>

Content slides sit on a light brand glow (`aura`); sections, big numbers and the closing slide sit on a dark one (`glow`), so a deck alternates light and dark. Each comes in three versions that rotate so neighbouring slides never match (`aura-1` to `aura-3`, `glow-1` to `glow-3` to pick one). Flat options: `light`, `dark`, `paper`, `primary`, `secondary`, `accent` and `gradient`.

</details>

<a id="photos-motion"></a>

## 📸 Photos and motion

**Photos.** Every photo layout takes a JPG or PNG and alt text. Photos are cropped to fill, never stretched. Use licence-free photos (Pixabay, Pexels or the client's own library) and keep them out of this repository. Pass `image=True` for an empty frame to fill in later.

**Between slides:** PowerPoint's Morph, so the logo and titles glide from slide to slide. Older PowerPoint falls back to a fade.

**On each slide:** content builds in by itself, in reading order. Cards float in, charts grow, rings sweep, timelines draw left to right. Everything uses PowerPoint's own effects, so people can change them in the Animation pane. `BrandDeck(brand, animate=False)` makes a still deck.

<a id="rules"></a>

## ✅ Rules

- **Every slide has a real title**, so the outline and screen readers work.
- **One idea per slide.** At most six bullets, seven table rows and four stats.
- **Numbers come from your agent's data**, never made up for a chart.
- **Photos need alt text**; decorative images are marked decorative.
- **No small capital labels above titles.** The title carries the slide.
- **Licensed fonts are never committed.** The brand font has to be installed where the deck is opened, or PowerPoint swaps it. Pass `--fonts` for the font's real weights.
- **Logos must be PNG or JPG**, ideally one for light slides and one for dark. With an SVG, the brand name is used as a wordmark.
- **Make it look less AI:** see [`LESS-AI.md`](LESS-AI.md) for the giveaways and three fixes for each.

<details>
<summary>For maintainers</summary>

`brandos_slides/brand.py` is shared with `docs/` and must stay identical; the Check workflow compares them. After changing the library, run `python examples/build.py` to rebuild the examples.

</details>
