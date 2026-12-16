# BrandOS
Put a client's brand on everything their apps and agents make: web apps, Teams replies, Word documents and PowerPoint decks, all from one brand file.

![Version 2.2.0](https://img.shields.io/badge/version-2.2.0-ddf4ff?style=flat&labelColor=555) ![Works with Claude Code](https://img.shields.io/badge/works%20with-Claude%20Code-e6e0ff?style=flat&labelColor=555) ![Works with GitHub Copilot](https://img.shields.io/badge/works%20with-GitHub%20Copilot%20agent%20mode-e6e0ff?style=flat&labelColor=555) ![Works with Cursor](https://img.shields.io/badge/works%20with-Cursor-e6e0ff?style=flat&labelColor=555)

> [!NOTE]
> **Audience:** anyone building apps or agents for a client who wants them to look like the client's brand, not like a template.
>
> **You only need the folder for what you're making.** Each folder works on its own, so you can download just that one.

**Jump to:** [What you can make](#what-you-can-make) · [How it works](#how-it-works) · [Pick your folder](#pick-your-folder) · [The brand file](#the-brand-file) · [Rules every folder follows](#rules) · [Versions](#versions)

<a id="what-you-can-make"></a>

## 🎨 What you can make

| Web apps | Teams and Copilot replies |
|---|---|
| [![A web app built with BrandOS](readme/app.png)](apps/) | [![An Adaptive Card reply in Teams](readme/card.png)](adaptive-cards/) |
| **[`apps/`](apps/)** Rebuild any app with brand-themed components, one page at a time | **[`adaptive-cards/`](adaptive-cards/)** Cards for agents built in Foundry or Copilot Studio |

| Word documents | PowerPoint decks |
|---|---|
| [![Branded Word documents](readme/docs.png)](docs/) | [![A branded slide deck](readme/slides.png)](slides/) |
| **[`docs/`](docs/)** An agent writes Markdown, BrandOS makes a branded `.docx` | **[`slides/`](slides/)** An agent writes an outline, BrandOS makes a branded `.pptx` |

<a id="how-it-works"></a>

## 🗺 How it works

```mermaid
flowchart LR
  A["Brand guide<br/>PDF, PowerPoint, website<br/>or just colours and a font"] --> B["brand.json<br/>one brand file"]
  B --> C["Web apps"]
  B --> D["Teams and<br/>Copilot replies"]
  B --> E["Word documents"]
  B --> F["PowerPoint decks"]
```

1. **Turn the brand guide into a brand file** (`brand.json`). The [`apps/`](apps/) folder has a dashboard that does this for you, with no AI and nothing uploaded.
2. **Point any folder at that brand file.** Every folder reads the same file, so the app, the agent replies, the documents and the decks all match.
3. **Check it.** Every folder checks colour contrast in light and dark, so the brand never makes things hard to read.

<a id="pick-your-folder"></a>

## 📁 Pick your folder

| I want to... | Use | You need |
|---|---|---|
| Make an existing web app look like the brand | [`apps/`](apps/) | Node.js 18+ and a coding agent |
| Make a Teams or Copilot agent reply in the brand | [`adaptive-cards/`](adaptive-cards/) | Node.js 18+ |
| Have an agent produce branded Word files | [`docs/`](docs/) | Python 3.10+ |
| Have an agent produce branded PowerPoint decks | [`slides/`](slides/) | Python 3.10+ |
| Make a brand file from a client's brand guide | [`apps/`](apps/) (the brand studio) | Node.js 18+ |

> [!TIP]
> **Not sure where to start?** Make the brand file first with the brand studio in [`apps/`](apps/#step-1). Every other folder can use it straight away.

<a id="the-brand-file"></a>

## 🧾 The brand file

`brand.json` holds only what the brand itself decides. BrandOS works out everything else, such as greys, dark mode, borders and chart colours, and fixes any colour that would be hard to read.

This is the Insight brand file:

```json
{
  "name": "Insight",
  "colors": {
    "primary": "#5F2376",
    "secondary": "#D40784",
    "accents": ["#347AB6", "#BE0072"]
  },
  "fonts": {
    "sans": { "family": "Greycliff CF", "source": "self-hosted", "fallback": "Figtree", "letterSpacing": "-4%" }
  },
  "logo": { "primary": "insight-logo/logo-light.png", "onDark": "insight-logo/logo-dark.png" },
  "radius": "rounded"
}
```

Brands can also set status colours (success, warning, danger) and a display font. The full list is in [`apps/brand/brand.schema.json`](apps/brand/brand.schema.json). Every folder comes with the Insight brand file as its example, plus an unbranded one to compare against.

> [!IMPORTANT]
> **Licensed fonts never go in this repository.** Keep font files (for example Greycliff CF) in a private place and point BrandOS at them when you build.

<a id="rules"></a>

## ✅ Rules every folder follows

- **Only the brand's colours and fonts.** Plus black, white and greys.
- **Readable in light and dark.** Text meets WCAG AA contrast (4.5:1, or 3:1 for large text) in both modes.
- **One font family, sans serif.** Hierarchy comes from size and weight, not extra fonts.
- **Text is 14px or larger.** 12px is only for captions, badges and other very small things.
- **Every card has the same corners** (16px), and every title sits 12px above what it introduces.
- **Nothing that looks AI-made.** No small capital labels above titles, no 01/02/03 numbering, no strips of numbers divided by lines. Each folder has a `LESS-AI` guide for when someone asks to make something look less generic.

<a id="versions"></a>

## 🏷 Versions

All four folders share one version number. What changed in each release is in [CHANGELOG.md](CHANGELOG.md): patch versions for fixes, minor versions for new features.
