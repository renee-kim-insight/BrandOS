# BrandOS for apps
Put any client's brand on an existing web app. BrandOS makes a contrast-checked theme from the brand guide, installs 64 ready-made components in that brand, then your coding agent rebuilds the app one page at a time, with you approving each page.

![Version 2.2.0](https://img.shields.io/badge/version-2.2.0-ddf4ff?style=flat&labelColor=555) ![Needs Node 18+](https://img.shields.io/badge/needs-Node%2018%2B-ddf4ff?style=flat&labelColor=555) ![Works with Claude Code](https://img.shields.io/badge/works%20with-Claude%20Code-e6e0ff?style=flat&labelColor=555) ![Works with GitHub Copilot](https://img.shields.io/badge/works%20with-GitHub%20Copilot%20agent%20mode-e6e0ff?style=flat&labelColor=555) ![Works with Cursor](https://img.shields.io/badge/works%20with-Cursor-e6e0ff?style=flat&labelColor=555)

> [!NOTE]
> **Audience:** anyone with a web app (React, Vue, Angular, plain HTML, .NET and more) that needs to look like a client's brand.
>
> **What you need:** Node.js 18 or later, Git, and a coding agent (Claude Code, GitHub Copilot in agent mode, Cursor, Codex or similar) open on your app's repository.
>
> **Try it with Insight first.** The Insight brand file is in [`brand/examples/insight.brand.json`](brand/examples/insight.brand.json), with its logos. Greycliff CF is licensed, so add the font files yourself; until you do, Figtree stands in.

**Jump to:** [How it works](#how-it-works) · [Step 1: Make the brand pack](#step-1) · [Step 2: Add BrandOS to your app](#step-2) · [Step 3: Ask your agent](#step-3) · [Step 4: Approve each page](#step-4) · [Step 5: Check it](#step-5) · [Which kit you get](#which-kit) · [Commands](#commands)

![An app built with BrandOS in the Insight brand](readme/app-light.png)

<details>
<summary>See it in dark mode</summary>

![The same app in dark mode](readme/app-dark.png)

</details>

<a id="how-it-works"></a>

## 🗺 How it works

```mermaid
flowchart LR
  A["1. Brand pack<br/>made once, no AI"] --> B["2. Install<br/>theme and components"]
  B --> C["3. Your agent<br/>rebuilds a page"]
  C --> D{"4. You approve?"}
  D -- "Changes" --> C
  D -- "Yes, next page" --> C
  D -- "All pages done" --> E["5. Check<br/>audit and verify"]
```

The brand is read **once**, into a brand pack. After that your agent only reads a short rules file, so it uses very little AI.

<a id="step-1"></a>

## 1️⃣ Step 1: Make the brand pack

1. Open a terminal in this `apps` folder and install it once:

```bash
npm install
```

2. Start the brand studio:

```bash
node cli/brandos.mjs studio
```

3. Open **http://localhost:4400** in your browser.

![The BrandOS brand studio](readme/studio.png)

4. **Add the brand.** Drop in whatever you have: a PDF or PowerPoint brand guide, a website link, a Figma or design-token file, CSS variables, a Tailwind config or an existing `brand.json`. Add licensed font files too if you have them. Click **Read the brand**.
5. **Check and adjust.** Fix any colour or font it got wrong. The preview and the contrast checks update as you go, in light and dark.
6. **Export.** Click **Build brand pack**. You get one zip, such as `insight-brand-1.0.0.zip`.

> [!TIP]
> **Nothing leaves your computer.** The studio runs locally, uploads nothing and uses no AI.

> [!IMPORTANT]
> **Packs with licensed fonts are private.** Keep them out of public repositories.

<details>
<summary>No browser? Do it from the terminal instead</summary>

```bash
node cli/brandos.mjs extract path/to/brand-guide.pdf     # writes draft.brand.json
node cli/brandos.mjs pack draft.brand.json               # builds the brand pack zip
```

</details>

<a id="step-2"></a>

## 2️⃣ Step 2: Add BrandOS to your app

1. Copy this `apps` folder into the root of your app's repository and rename it `brandos`.
2. Install the theme and components with your brand pack:

```bash
cd brandos
npm install
node cli/brandos.mjs install .. --pack path/to/insight-brand-1.0.0.zip
```

BrandOS works out your framework and installs the right kit (see [Which kit you get](#which-kit)). It never overwrites your own files. When it finishes, it lists what it added.

> [!TIP]
> **Using Claude Code?** Copy the folders in `brandos/skills/` into `.claude/skills/` in your project so they load by themselves. Other agents read `brandos/AGENTS.md` automatically.

<a id="step-3"></a>

## 3️⃣ Step 3: Ask your agent

Open your app's repository in your coding agent and say:

> Use BrandOS to apply this brand to the app.

Your agent reads `brandos/AGENTS.md`, writes down what it thinks the app is for, asks you to confirm, then writes `MIGRATION.md`: the list of pages it will rebuild, in order.

> [!TIP]
> **GitHub Copilot:** use the Chat view in **Agent** mode, not Ask mode. **Lovable or agents without a terminal:** do steps 1 and 2 on any computer with Node, then sync the files to the project.

<a id="step-4"></a>

## 4️⃣ Step 4: Approve each page

Your agent rebuilds **one page at a time** with the BrandOS components, then stops and shows you. You say **"approve"** or what to change. It never starts the next page until you approve.

What it changes and what it doesn't:

| Changes | Never changes |
|---|---|
| Layout, colours, fonts, spacing, components | Data, routes, API calls, validation, tests |

If you want a page to look less generic, say **"make it look less AI"**. Your agent finds the giveaways (glows, small capital labels, identical card grids and so on) and offers three ways to fix each one. You pick.

<a id="step-5"></a>

## 5️⃣ Step 5: Check it

```bash
node cli/brandos.mjs audit ..                                   # leftover hand-built UI, off-brand colours or fonts in the code
node cli/brandos.mjs verify http://localhost:3000 --app ..      # opens the running app and checks what's on screen
```

`verify` checks every colour and font on screen, plus broken requests, hover on everything clickable, content that gets cut off and sideways scrolling. Both must come back clean before a page counts as done.

<a id="which-kit"></a>

## 🧩 Which kit you get

| Your app | Kit | What happens |
|---|---|---|
| React, Next.js, React Router, Astro with React | `kits/react` | Glass UI React components (shadcn/ui on Base UI). Needs Tailwind CSS v4; your agent offers to add or upgrade it. |
| Vue with PrimeVue 4 | `kits/primevue` | Every PrimeVue component takes the brand at once. Your agent then tidies layouts. |
| Angular, Vue, Svelte, plain HTML, .NET, anything else | `kits/css` | Plain CSS plus exact HTML for every component in `markup/`. |

Every kit loads the same shared layer, `brandos-ui.css`, which holds the spacing, corners, type sizes, motion and page patterns.

<details>
<summary>What BrandOS works out from the brand file</summary>

`brand.json` only holds what the brand decides: a few colours, fonts, corner style, logos and voice. `brandos theme` works out the rest:

- greys tinted with the brand, text colours for every surface, borders, the focus ring, chart colours, the background glow and a full dark mode
- glass surfaces, a six-step scale of the brand colour for levels and stages, and a brand gradient (every stop checked for white text)
- automatic contrast fixes, so every theme meets WCAG 2.2 AA in light and dark, including text on glass
- if a brand colour is too light for a button (bright yellow, pale blue), it uses the brand's darker colour for buttons and flags this for you to confirm

Token names match shadcn/ui, and `tokens.json` exports the same values for Figma and Style Dictionary.

</details>

<details>
<summary>The design rules every page follows</summary>

The full list is in [`AGENTS.md`](AGENTS.md) and [`skills/ui-migrate/SKILL.md`](skills/ui-migrate/SKILL.md). The main ones:

- About 90% neutrals. Brand colour only for the main action, the active page, focus and the user's own status.
- One font family. Text is 14px or larger; 12px only for captions and badges.
- A title sits 12px above what it introduces. Divider lines have 40px on both sides.
- Every card has 16px corners. Buttons and inputs are fully rounded.
- Each section gets the layout its content needs, never the same layout twice in a row.
- A top bar for apps people explore, a collapsible sidebar for apps with one main job, never both.
- Things that open (menus, dropdowns, accordions) animate briefly, and not at all for people who turn motion off.
- Text is checked for contrast in light and in dark before a page is shown.

</details>

<a id="commands"></a>

## ⌨️ Commands

Run these from the `brandos` (or `apps`) folder as `node cli/brandos.mjs <command>`.

| Command | What it does |
|---|---|
| `studio` | Opens the brand studio at http://localhost:4400 |
| `extract <file or link>` | Reads a brand guide, website or design-token file into `brand.json` |
| `validate brand.json` | Checks a brand file |
| `theme brand.json` | Makes `theme.css`, fonts, tokens and a contrast report |
| `pack brand.json` | Builds a brand pack zip |
| `preview --brand brand-out` | Local site showing every component in the brand |
| `detect <app>` | Reports the framework, styling and package manager |
| `install <app> --pack <zip>` | Installs the kit and theme into the app |
| `scan <app>` | Writes `MIGRATION.md`, the page-by-page plan |
| `audit <app>` | Final check of the code |
| `verify <url> --app <app>` | Final check of the running app |

## 🛠 Maintaining BrandOS

The React components and the Glass style in `kits/react` are the source. After changing them, rebuild the CSS kit, the markup and the preview:

```bash
./scripts/build-kits.sh
```

To see every component and pattern in your brands: `node scripts/build-guide.mjs --out docs/guide path/to/brand.json`.

What changed in each version is in [CHANGELOG.md](../CHANGELOG.md).

Credits: components from shadcn/ui (MIT) on Base UI (MIT). The Glass style, theme generator and workflow are part of BrandOS.
