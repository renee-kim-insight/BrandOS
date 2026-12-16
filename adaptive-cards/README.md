# BrandOS Adaptive Cards
Brand-themed cards for agents that reply in Microsoft Teams and Microsoft 365 Copilot. Pick a ready-made card, fill in your agent's data, and every reply looks like the client's brand in light and dark.

![Version 2.2.0](https://img.shields.io/badge/version-2.2.0-ddf4ff?style=flat&labelColor=555) ![Needs Node 18+](https://img.shields.io/badge/needs-Node%2018%2B-ddf4ff?style=flat&labelColor=555) ![Microsoft Teams](https://img.shields.io/badge/shows%20in-Microsoft%20Teams-e6e0ff?style=flat&labelColor=555) ![Microsoft 365 Copilot](https://img.shields.io/badge/shows%20in-Microsoft%20365%20Copilot-e6e0ff?style=flat&labelColor=555)

> [!NOTE]
> **Audience:** anyone building agents in Azure AI Foundry or Copilot Studio whose replies should look like the client's brand.
>
> **Works on its own.** Download just this folder. It comes with two example brands in `examples/`: `insight.brand.json` (Insight) and `plain.brand.json` (no brand).

**Jump to:** [How it works](#how-it-works) · [Step 1: Build the cards](#step-1) · [Step 2: Pick a card](#step-2) · [Step 3: Host the images](#step-3) · [Step 4: Send it from your agent](#step-4) · [What Teams lets you brand](#what-teams-allows) · [Rules](#rules)

![A report card in Teams light and dark](readme/card-report.png)

<a id="how-it-works"></a>

## 🗺 How it works

```mermaid
flowchart LR
  A["brand.json"] --> B["node build.mjs"]
  B --> C["Gallery<br/>every card in<br/>Teams light and dark"]
  B --> D["Card JSON<br/>plus a text version"]
  D --> E["Your agent<br/>fills in the data"]
  E --> F["Reply in Teams<br/>or Copilot"]
```

<a id="step-1"></a>

## 1️⃣ Step 1: Build the cards in your brand

Open a terminal in this `adaptive-cards` folder:

```bash
npm install
node build.mjs --brand path/to/brand.json
```

Then open `examples/<your-brand>/index.html` in your browser. It's a gallery of every card and component in your brand, shown in Teams light and dark.

> [!TIP]
> **No brand file yet?** Run `node build.mjs` on its own to build the two example brands, or make a brand file with the brand studio in [`../apps`](../apps/#step-1). If the brand has a signature gradient, add `--gradient "#hex,#hex,#hex,#hex"`.

<a id="step-2"></a>

## 2️⃣ Step 2: Pick a card

In the gallery, find the card that fits what your agent is saying. Each one has a **Card JSON** button and a **Text fallback** button you can copy.

| Your agent is... | Use |
|---|---|
| Saying hello the first time | Welcome |
| Sending a report or a number | Report delivery |
| Asking someone to approve something | Approval request |
| Answering a question with sources | Answer with sources |
| Giving an update on something running | Status update |
| Saying something went wrong | Error |
| Asking for missing details | Missing details |
| Handing over to a person | Handoff to a person |

The built files are in `examples/<your-brand>/`:

```
index.html     the gallery
components/    one JSON snippet per component (header, table, stat tiles, buttons...)
examples/      full cards (*.card.json) and their text versions (*.fallback.md)
backgrounds/   the welcome card in each background style
palette.json   the brand colours used
```

<a id="step-3"></a>

## 3️⃣ Step 3: Host the images

Teams ignores a card's fonts and colours, so the brand colour comes from **images**: the gradient bar, the logo (light and dark), colour bands and progress bars.

1. Save the images from the gallery as PNG.
2. Put them somewhere on HTTPS that Teams can reach.
3. In the card JSON, replace `https://YOUR-CDN/brandos/` with that address.

> [!IMPORTANT]
> **Copilot plugins:** also add that domain to `validDomains` in the plugin manifest, or the images won't load.

<a id="step-4"></a>

## 4️⃣ Step 4: Send it from your agent

| Agent | How it sends the card | What it can use |
|---|---|---|
| Foundry agent | As an attachment of type `application/vnd.microsoft.card.adaptive`, with the full text as a fallback | Everything |
| Copilot Studio agent | A Message, Question or Ask with Adaptive Card node | Everything. Topics read `actionId` from what's submitted |
| Declarative agent with an API plugin | `response_semantics.static_template`, filled with `${}` expressions | One column and Open URL buttons only |

> [!TIP]
> **Always send the text too.** The card is the nice version; the text is the answer. If the card can't show, people still get the full reply.

<a id="what-teams-allows"></a>

## 🎨 What Teams lets you brand

| | Can you brand it? | How |
|---|---|---|
| Fonts and exact colours | ❌ No | Teams uses its own font and theme. Cards pick colour names (Accent, Good, Warning, Attention) and Teams picks the shade |
| Images | ✅ Yes, exactly | Gradient bar, logo, banners, colour bands and progress bars are images in the brand colours |
| The agent's icon | ✅ Yes | Set in the app manifest: a 192px colour icon, a 32px outline icon and `accentColor` |
| Layout and words | ✅ Yes | The same frame, five text levels, status words and plain copy on every agent |

Letter spacing can't be set in a card, so a brand's `letterSpacing` doesn't apply here.

<a id="rules"></a>

## ✅ Rules

- **Every card:** schema 1.5, full width, a gradient bar or banner, a header, a footer, and the full text in `fallbackText` and `speak`.
- **Keep it under about 26 KB.** If it's too big, drop the logo first, then send text only.
- **Every button does something real** and carries an `actionId`. In Teams, menu buttons also use `messageBack`.
- **Links, numbers and sources come from your code, never from the model.** No secrets in card JSON.
- **One thing stands out per card:** a lead line, a colour band or a callout, not all three.
- **Make it look less AI:** see [`LESS-AI.md`](LESS-AI.md) for the giveaways and three fixes for each.

<details>
<summary>For maintainers</summary>

- `src/cards.mjs` defines every component, example and background. Brand values are filled in by `build.mjs`.
- `src/gallery.html` is the gallery template. It includes the Adaptive Cards renderer (MIT) so previews work offline. Previews are close to Teams, not exact, so test in Teams and Copilot before rollout.
- `examples/insight/` and `examples/plain/` are committed and listed in `examples/brands.json`. The Check workflow fails if they're out of date, so run `node build.mjs` after changing `src/`.

</details>
