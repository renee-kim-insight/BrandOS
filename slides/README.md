# BrandOS for slides

Brand-themed PowerPoint decks for agents. An agent writes a short outline (JSON or Markdown); `brandos_slides` turns it into a 16:9 `.pptx` in the brand, from the same `brand.json` that `apps/`, `adaptive-cards/` and `docs/` use.

**Works on its own.** Download just this folder: it has everything it needs (Python 3.10+). Two example brands come with it in `examples/`: `insight.brand.json` (Insight) and `plain.brand.json` (unbranded). To make a `brand.json` for another brand, copy one of them, or use the BrandOS app tools in `apps/`.

![Insight example deck](examples/insight/preview.png)


**Look less AI.** When someone asks to make output look less AI, less generic or less templated, read [`LESS-AI.md`](LESS-AI.md). It lists the tells to look for and three fixes for each, for the person to choose from.


**Letter spacing.** If the brand sets `fonts.sans.letterSpacing` in `brand.json` (Insight: `"-4%"`), it is applied to every run in the brand font when the file is saved. Code keeps normal spacing.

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
deck.title("Q3 revenue review", "Finance reporting agent", meta="Insight · October 2026")
deck.stats("Q3 at a glance", [("$11.6M", "Revenue"), ("+3.8%", "vs Q2"), ("4", "Regions")])
deck.bullets("What changed", ["Ontario renewals closed early", "Pricing held"], lead="Ontario carried the quarter.")
deck.notes("Mention the Alberta renewal.")
deck.save("q3.pptx")
```

## Slide types

| Type | Method | Use for |
|---|---|---|
| Title | `title(title, subtitle, meta, background, image)` | The first slide; with a photo, it fills the right side |
| Agenda | `agenda(title, items, background)` | Numbered rows; strings or (label, detail) pairs, up to eight |
| Section | `section(title, subtitle, background, image)` | Numbered section openers, on the dark glow by default |
| Split | `split(title, body, points, image, side)` | Words on one side, a photo bleeding off the other |
| Bullets | `bullets(title, points, lead, image, numbered)` | Up to six points between hairline rules, optionally beside a photo |
| Cards | `cards(title, [(head, body)], labels, icons, background)` | Two to four options or pillars; four go two by two |
| Statement | `statement(text, background)` | One sentence, very large; `**phrase**` is set in Bold in the brand colour |
| Icon grid | `icon_grid(title, [(icon, head, body)])` | Three to six features, each with a bundled Lucide icon (`icon_names()`) |
| Numbered columns | `numbered(title, [(head, body)])` | Three or four reasons or findings under large Bold numbers |
| Process | `process(title, [(head, body)], icons)` | Three to five steps, light to dark, joined by arrows |
| Number and chart | `kpi(title, value, label, categories, series)` | A headline number beside the chart behind it |
| Team | `team(title, [(name, role, photo)])` | Three to six people with round photos |
| Two columns | `two_column(title, (head, points), (head, points))` | Comparisons, risks and next steps |
| Stats | `stats(title, [(value, label)], caption)` | Two to four headline numbers, each in its own box |
| Big number | `big_number(value, label, detail, background)` | The one figure to remember, on the dark glow |
| Rings | `rings(title, [(0 to 1, label, detail)])` | Shares of a whole, as native doughnut charts |
| Timeline | `timeline(title, [(when, what, detail)], current)` | A plan or history, up to five steps; `current` marks the step in progress |
| Table | `table(title, headers, rows, numeric, caption)` | Up to seven rows |
| Chart | `chart(title, categories, {series: values}, kind, number_format, lead, points)` | Native, editable column, bar or line charts, optionally with words on the left |
| Gallery | `gallery(title, images, alts, caption)` | Three to six photos |
| Photo | `photo(title, image, alt, caption)` | A full-bleed photo with the title over a dark fade |
| Image | `image(title, path, alt, caption)` | A chart image, screenshot or diagram with its whole frame showing |
| Quote | `quote(text, attribution, title, image)` | One pull quote, optionally beside a photo |
| Closing | `closing(title, subtitle, background, contact, image)` | The last slide |

Slides have no small all-caps labels above titles: the title carries the slide.

`outline([...])` takes the same types as a list of dicts with a `type` key and an optional `notes` key; see `examples/deck.json`.

Markdown outline (`examples/deck.md`): the first `#` is the title slide and the line after it the subtitle; later `#` lines are sections; each `##` is a content slide. A list becomes a bullets slide (a plain sentence above it becomes the lead), a pipe table a table slide, a `> quote - who` line a quote slide, an image line `![alt](photo.jpg)` on its own a photo slide (with a list, the photo sits beside it), and `Notes:` lines speaker notes.

Backgrounds: three light auras and three dark glows, each moving the light and changing its size and strength. `aura` and `glow` rotate through them so neighbouring slides never match; `aura-1` to `aura-3` and `glow-1` to `glow-3` pick one. `light` and `dark` are plain fills, plus `paper`, `primary`, `secondary`, `accent` and `gradient`. Flat fills are real PowerPoint backgrounds. Pass `fonts_dir=` to `load_brand` (or `--fonts`) to use the brand font's real weights.

## Photos

Every photo layout takes a JPG or PNG path and alt text, or `image=True` for a placeholder (a blank frame with a picture icon) to fill in later. Photos are cropped to fill (never stretched) and get the app's card corners, or bleed off the slide edge. Use licence-free photography (Pixabay, Pexels or the client's own library) and keep photos out of this repository. 

## Motion

- **Between slides:** PowerPoint's Morph, so the logo, header and titles glide from slide to slide like an app changing pages. PowerPoint versions without Morph fall back to a fade. `transition="fade"`, `"push"` or `None` to change it.
- **On each slide:** content builds by itself (no clicks), in reading order, a beat apart, with motion that fits it:

| What | Motion |
|---|---|
| Panels, cards, text | Float in (fade and a short rise) |
| Rules in agendas, points and numbered columns; timelines | Draw left to right, then their text floats in |
| Rings | The panel floats in, the arc sweeps clockwise, the number fades in |
| Process | Each step wipes in from the left, in order |
| Charts | The panel floats in; columns rise from the bottom, lines draw left to right |
| Big numbers and the number beside a chart | Scale up gently |
| Photos, galleries and statements | Fade |

Titles on content slides don't animate, so Morph can carry them. All effects are PowerPoint's own, so people can change them in the Animation pane. `BrandDeck(brand, animate=False)` gives a static deck.

## How the brand shows up

- The same signatures as BrandOS apps, documents and Adaptive Cards: the gradient hairline along the top of every slide, the aura and its dark glow, a strong Bold title with clear steps down through the brand font's weights, white panels with soft shadows, hairline rules, and boxes for numbers.
- The logo top left (the on-dark version on dark slides), the deck name top right and the slide number bottom right.
- Content slides on the aura; sections, big numbers and the close on the glow, so a deck alternates light and dark. Each dark slide moves the light.
- Chart series and timeline dots in the deep brand colours, always in the same order.
- The theme itself is rewritten with the brand colours and fonts, so slides people add by hand are on brand too.

## Rules

- Every slide has a real title, so the outline and screen readers work. Decorative images are marked decorative; pictures need alt text.
- One idea per slide. Five bullets at most, seven table rows at most, four stats at most.
- Numbers come from the agent's data, never invented for a chart.
- The brand font has to be installed where the deck is opened; PowerPoint substitutes otherwise. Licensed font files are never committed.
- Logos: PowerPoint needs PNG or JPG, ideally `logo.primary` for light slides and `logo.onDark` for dark ones. If `brand.json` points to an SVG logo, the brand name is set as a wordmark instead.

## Examples

`python examples/build.py` (from this folder) rebuilds three decks for each brand in `examples/brands.json`, into `examples/insight/` and `examples/plain/`: `showcase.pptx` (every layout and background, from `examples/showcase.py`), `q3-review.pptx` (from `deck.json`) and `rollout-update.pptx` (from `deck.md`).

`brandos_slides/brand.py` is shared with `docs/` and must stay identical; the Check workflow compares them.
