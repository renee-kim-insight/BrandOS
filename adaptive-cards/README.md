# BrandOS Adaptive Cards

Brand-themed Adaptive Card components and complete reply examples for agents that answer in Microsoft Teams and Microsoft 365 Copilot. One card system for three kinds of agent:

| Agent | How it sends a card | What it can use |
|---|---|---|
| Foundry agent | Activity host, as an `application/vnd.microsoft.card.adaptive` attachment with a full text fallback | Everything |
| Copilot Studio agent | Message, Question or Ask with Adaptive Card node | Everything. Topics read `actionId` from submit data |
| Declarative agent with an API plugin | `response_semantics.static_template`, filled with `${}` expressions | One column, `Action.OpenUrl` only, image and link domains in `validDomains` |

**Works on its own.** Download just this folder: it has everything it needs (Node 18+). Two example brands come with it in `examples/`: `insight.brand.json` (Insight) and `plain.brand.json` (unbranded). To make a `brand.json` for another brand, copy one of them, or use the BrandOS app tools in `apps/`.


**Look less AI.** When someone asks to make output look less AI, less generic or less templated, read [`LESS-AI.md`](LESS-AI.md). It lists the tells to look for and three fixes for each, for the person to choose from.


**Letter spacing.** Adaptive Cards have no letter spacing setting, so a brand's `fonts.sans.letterSpacing` does not apply to cards.

## Build a brand

```
cd adaptive-cards
npm install
node build.mjs                                   # both example brands
node build.mjs --brand path/to/brand.json        # your brand
```

Options:

- `--brand` any `brand.json` (the same format as `apps/`). Colours and the font come from it.
- `--gradient "#hex,#hex,#hex,#hex"` sets the four gradient stops when the brand has a signature gradient. Otherwise they come from the primary, accent and secondary colours.
- `--out` where to write. Defaults to `examples/<slug>/`.

Every gradient stop is darkened just enough to carry white text at 4.7:1, because text on bands is always white.

The output folder holds:

```
index.html        Gallery: every component and example, previewed in Teams light and dark
components/       One JSON snippet per component
examples/         Full cards (*.card.json) with their text fallbacks (*.fallback.md),
                  and the Copilot plugin template (*.template.json, *.sample.json)
backgrounds/      The welcome card in each background treatment
palette.json      The gradient stops used
```

`examples/insight/` and `examples/plain/` are the committed demos, listed in `examples/brands.json`. The Check workflow fails if they are out of date with the source.

## What Teams lets a card brand

- **Fonts and hex colours: no.** Teams and Copilot use their own font and theme, and ignore a card's host config. Cards pick colour names (Accent, Good, Warning, Attention) and the host decides the shade.
- **Images: yes, exactly.** The gradient bar, the logo (with `themedUrls` for dark mode), banners, colour bands and the progress bar are all images, so they carry exact brand colours. Text on a band uses `color: "Light"`.
- **The agent icon: yes.** The avatar beside every reply comes from the app manifest: a 192px colour icon, a 32px outline icon and `accentColor`.
- **Structure: yes.** The same frame, a five-level text hierarchy, status words and plain copy on every agent.

## Hosting the images

Card JSON points at `https://YOUR-CDN/brandos/…`: `gradient-bar.png`, `progress-track.png`, the light and dark logos, and `bg-<name>.png` for each background. Export them as PNG in the brand colours (the gallery draws the same images), host them on HTTPS, and replace `YOUR-CDN`. For plugins, add the domain to `validDomains`.

## Rules

- Every card: schema 1.5, `msteams.width: "Full"`, gradient bar or banner, header, footer, and `fallbackText` and `speak` with the full text. About 26 KB at most; drop the logo first, then send text.
- Text is the answer and the card is optional. Send the full text when an attachment fails.
- Every button is a real capability and carries an `actionId`. In Teams, menu buttons also use `messageBack`.
- Links, figures and source URLs come from code, never from the model. No secrets in card JSON.
- One emphasis per card: a lead line, a colour band, or a callout.

## Source

- `src/cards.mjs` defines every component, example and background. Brand values are placeholders filled by `build.mjs`.
- `src/gallery.html` is the gallery template.
- The gallery inlines the Adaptive Cards renderer (MIT) so previews work offline. Previews are close to Teams, not exact; test in Teams and Copilot before rollout.
