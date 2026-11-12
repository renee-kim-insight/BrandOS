# BrandOS audit

Audited: BrandOS 1.5.1 at commit `e871e89`, 11 Nov 2026. Nothing in the repo was changed. This file is not committed.

## How to read this

- Severity: **critical** (ships broken or fails WCAG AA on a core control), **high** (visible to most users, or an accessibility failure on a common path), **medium**, **low**, **polish**.
- Effort: S (under an hour), M (half a day), L (a day or more).
- Evidence paths starting `shots/` and `tools/` are in the scratch folder, not the repo:
  `/tmp/claude-0/-home-claude/6754c551-9591-5cd5-b6f6-0c0fb37c0d11/scratchpad/audit/`
- "Q" findings look wrong against the reference but match a recorded decision. They are questions, not bugs, and are collected in section 10.

## Limits of this audit

1. **heydamir.design could not be opened in a browser.** The sandbox proxy returned 403 for the site (Playwright and curl both). No screenshots at 1440/768/390 exist. The comparison uses the site's text (a sparse portfolio page: one headline, two actions, no product UI) and Damir's published "unslop" rules. If you want a true side by side, send screenshots and I will redo Step 4's comparison.
2. **Greycliff CF was not available** (licensed, not in the session). Figtree 400/500/600/700 stood in. Weight loading, faux bold and layout shift for Greycliff itself are unverified (T-10).
3. Test pages were built from the plain CSS kit (`kits/css/markup` plus `bos-*` classes). React-only behaviour (open dialogs, menus, toasts, keyboard handling inside Base UI) was reviewed in source, not exercised page by page.
4. Some axe hits came from my own test markup (unlabelled selects, a duplicated primary action). They are excluded below.

---

## Step 0: Repo facts

| Item | Value |
|---|---|
| Version | 1.5.1 (`package.json`, `CHANGELOG.md`) |
| CLI | `node cli/brandos.mjs <extract, validate, theme, contrast, pack, studio, detect, install, scan, audit, verify, preview>` |
| Build | `scripts/build-kits.sh` (preview build, markup render, CSS kit compile); `node scripts/build-guide.mjs`; `preview/app`: `npm run build` (`tsc -b && vite build`) |
| Lint | none (no ESLint config, no script) |
| Tests | none |
| Typecheck | only as part of `preview/app` build |
| Releases | GitHub releases created by hand from a tag. No zips, except v1.0.0 (1 asset). |
| Convention | patch = fixes and rule changes, minor = features |
| Primitives | Base UI (`@base-ui/react`), not Radix. Composition uses `render`, not `asChild`. |

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| R-01 | medium | Releases | Tags `v.1.0.2`, `v.1.0.7`, `v.1.5.0` carry a stray dot | `release-from-tag.yml` matches `v*` but notes lookup and sorting break on `v.` | Standardise on `vX.Y.Z`; re-tag 1.5.0 | S |
| R-02 | medium | Releases | No tag or release for 1.4.1, 1.4.2, 1.4.3, 1.5.1; CHANGELOG has entries for all | Consumers cannot pin those versions | Tag 1.5.1 at least; note the others as folded in | S |
| R-03 | medium | Hygiene | `.brandos/verify.json` (708 KB) committed | Generated run output in history | Remove, add `.brandos/` to `.gitignore` | S |
| R-04 | medium | Hygiene | `preview/app/scripts/.ssr/` and `preview/dist/` committed; dist last built at 1.0 | Stale build output misleads anyone who opens it | Remove and ignore, or rebuild in CI | S |
| R-05 | high | Build drift | `kits/css/markup/*` last generated at 1.0; `kits/css/glass-ui.css` last compiled at 1.2.3; components changed through 1.4.0 | The plain CSS kit can be missing classes the React kit uses (for example `line-clamp-2` in `trace.tsx`) | Run `scripts/build-kits.sh` on every release; add a CI check that fails when output is stale | M |
| R-06 | low | Build drift | `kits/primevue` last touched at 1.2.0 | Third kit silently falls behind | Either rebuild with the others or mark it as frozen in README | S |
| R-07 | low | Hygiene | `preview/app/tsconfig.tsbuildinfo` not ignored | `tsc -b` dirties the tree | Add to `.gitignore` | S |
| R-08 | low | Docs | The brief calls the library "shadcn/Radix style"; `skills/ui-migrate/SKILL.md:301` mentions Radix and `asChild` | The kit is Base UI; `asChild` does not exist here | Say "shadcn style on Base UI" everywhere; document `render` | S |

---

## Step 3: Spacing

### 3.1 Scale in use

Tokens: `--space-1..9` = 4, 8, 12, 16, 24, 32, 48, 64, 96. Layout: `--page-max 1680`, `--page-gutter clamp(12px, 1.6vw, 24px)`, `--page-top 48`, `--section-gap 64`, `--block-gap 24`, `--pad-card 28`, `--pad-tile 24`, `--pad-row 16px 20px`, `--bento-gap 20`, `--pad-panel 24`.

`brandos-ui.css`: 196 token uses, 82 raw values. Usage: space-3 ×50, space-2 ×47, space-4 ×35, space-5 ×23, space-1 ×10, space-6/7/8 ×4 each, space-9 ×0.

`style-glass.css` (Tailwind steps): 0.5, 0.75, 1, 1.5 (×40), 2 (×102), 2.5 (×38), 3 (×79), 3.5 (×15), 4, 4.5, 5, 6, 7, 8, 9.5 (×17), 12, 18, plus `p-[3px]`, `ml-[-0.15rem]`, `mr-[-0.15rem]`, `ml-[calc(--spacing(2)-1px)]`.

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| S-01 | medium | Scale | `brandos-ui.css` raw off-grid values: 2px ×13, 6px ×16, 10px ×7, 14px ×5, 3px ×2, plus 18, 22, 26, 30, -6px (lines 222, 271, 319, 366, 367, 542, 557, 951, 996, 1015, 1082, 1089, 1090, 1170, 1200, 1207, 1280, 1393, 1568, 1829, 1883, 1943, 2036, 2112, 2266, 2494) | A 4px grid only reads as a system if exceptions are rare and named | Add `--space-0-5: 2px` and `--space-1-5: 6px` as named optical steps; move 10 to 8 or 12, 14 to 12 or 16, 18/22/26/30 to 16/20/24/32 | M |
| S-02 | medium | Scale | `style-glass.css` half steps 1.5, 2.5, 3.5, 9.5 used 110 times (6, 10, 14, 38px) | Same as S-01, inherited from the upstream shadcn style | Normalise 2.5 to 2 or 3 and 3.5 to 3 or 4; keep 1.5 as the optical step | M |
| S-03 | low | Tokens | `--space-9` (96px) never used | Dead token | Use it for marketing section spacing (see S-08) or remove | S |
| S-04 | low | Tokens | `--pad-card 28` vs `--pad-tile 24` vs `--pad-panel 24`; `--bento-gap 20` vs `--block-gap 24` | 28 is off the scale; 20 vs 24 are too close to tell apart | Card 24 or 32; one gap token (24) for block and bento | S |
| S-05 | medium | Tokens | 82 raw values where tokens exist (for example `brandos-ui.css` padding in px next to `var(--space-*)` in the same rule block) | A second brand or density setting cannot adjust what is not a token | Replace on-grid raw values with tokens | M |

### 3.2 Internal vs external

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| S-06 | high | Page header | Title block to first content = 64 (`--section-gap`) on table, form, detail, states; toolbar to table = 24. `shots/table-1440-light.png` | Proximity: the toolbar belongs to the table, and the title belongs to the page. Title sits as far from its content as two unrelated sections do | Header to first block: `--space-6` (32). Keep 64 between sections | S |
| S-07 | medium | Dashboard | Bento to stats strip = 128 at 1440 (two stacked 64s), 72 at 390. `shots/dashboard-1440-light.png` | Stats read as a different page | Collapse adjacent section margins; one 64 | S |
| S-08 | low | Landing | Section gaps 64, 128, 128 at 1440; 40, 72, 104 at 390 | Three different section gaps on one page with no rule behind them | Marketing sections: one value (96, `--space-9`); app sections: 64 | S |
| S-09 | medium | Forms | Label to control = 12 on all five fields; control to help text and field to field are not clearly larger. `shots/form-1440-light.png` | Label must sit closer to its own control than to the previous field | Label to control 8, control to help 6 to 8, field to field 24 | S |
| S-10 | low | Panels | h3 to supporting line = 2px in three panels; h1 to lead = 12 or 16; h2 to lead = 10 | 2 is a collision, 10 is off grid, and the same relationship has four values | h1 12, h2 8, h3 4 | S |

### 3.3 Consistency table (rendered)

| Relationship | Values found | Proposed |
|---|---|---|
| Label to control | 12 | 8 |
| h1 to lead | 12 (app), 16 (landing) | 12 |
| h2 to lead | 10 | 8 |
| h3 to supporting line | 2 | 4 |
| Section to section | 0, 40, 64, 72, 104, 128 | 64 app, 96 marketing, 40 phone |
| Card to card (bento) | 20 desktop, 12 phone | 24 desktop, 12 phone |
| Card padding | 28 (`bos-surface`), 24 (`bos-panel`, `bos-tile`), 24 0 (`cn-card`), 8 (table surface), 0 (`bos-stat`), 18 and 20 on phone | 24 desktop, 16 phone |
| Table cell | th `1px 12px` h48; td 12 h44 | keep; th padding to `0 12px` |
| Page side padding | 23, 12.3, 12 px at 1440, 768, 390 | see S-12 |

### 3.4 Component padding and same-row heights

| Control | Height | Text | Pad X |
|---|---|---|---|
| `cn-button` default / sm | 40 / 32 | 14/500 | 16 |
| `cn-input`, `cn-native-select` | 40 | 14/400 | 12 |
| `bos-btn-primary`, `bos-btn-glass` (sm / default / lg) | 36 / 44 / 52 | 15/600 | 22 |
| `bos-link-pill` | 40 | 15/400 | |
| `bos-segmented` | 50 | | |
| Glass tabs list / trigger | 40 / 29 | | |
| Line tabs list | 36 | | |
| Metric tab | 38 | | |
| Menu item | 37.2 (radius 10) | | |
| `bos-chip-meta` / `bos-timer` / `bos-chip` / `bos-pill` / `bos-status` / `cn-badge` | 34 / 30 / 25.5 / 23.5 / 22 / 20 | | |

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| S-11 | high | Buttons | Two button systems: `cn-button` (40h, 14/500, 16 pad, 3px ring) and `bos-btn-*` (44h, 15/600, 22 pad, 2px outline). Both appear in one toolbar on table and detail pages | Similarity: two primaries that differ in every dimension look like two products | One height ramp (32, 40, 48) and one text style for both; make `bos-btn-*` an alias of the `cn-button` tokens | M |
| S-12 | medium | Page | `--page-gutter` resolves to 12px at 768 and 390; `--page-max` 1680 gives 1726px content at wide screens | 12px side padding is tight for a glass UI with 24px radii (corners nearly touch the screen edge); see Q-10 for max width | Gutter `clamp(16px, 3vw, 32px)` | S |
| S-13 | medium | Tags | Six small pill heights between 20 and 34 (20, 22, 23.5, 25.5, 30, 34) | Near duplicates; fractional heights mean padding plus line height, not a set size | Two sizes: 24 and 32 | M |
| S-14 | medium | Tabs | Glass tab triggers 29h inside a 40h list; segmented 50h; line tabs 36h; metric tabs 38h | Four tab-like controls, four heights | Lists 40, triggers 32, segmented 40 or 48 | S |
| S-15 | low | Menu | Menu item 37.2h with 10px radius inside a 24px container with 8px padding | Nested radius should be outer minus padding (16) | Item height 36 or 40, radius `calc(var(--radius-card) - 8px)` | S |
| S-16 | low | Table | `th` padding `1px 12px` | Stray 1px | `0 12px` | S |
| S-17 | medium | Dashboard | `bos-tall` leaves dead space under shorter neighbours; `bos-panel-scroll` cuts the third event mid card. `shots/dashboard-1440-light.png` | Empty area reads as missing content; a hard mid-card cut reads as a bug | Let the row size to content, or fade the scroll edge and snap to whole items | M |

### 3.5 Rhythm, optical alignment, density

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| S-18 | medium | Rhythm | Section gaps and heading gaps (3.3) do not follow one step | Predictable rhythm is most of what "intentional" means | Adopt the proposed column of 3.3 | M |
| S-19 | high | Alert | Alert action overlaps the description ("Pin version" covers text). `shots/states-1440-light.png`, `shots/detail-1440-light.png` | Text is unreadable | Reserve the action column (grid `1fr auto`) or stack below 480px | S |
| S-20 | medium | Bars | Value label overlaps category label at 390 ("$102K" over "Workplace"). `shots/dashboard-390-light.png` | Overlap | Put the value outside the bar when the bar is narrower than the label | S |
| S-21 | low | Radius | `999px` raw ×16 next to `var(--radius-control)` ×15 in `brandos-ui.css`; `rounded-4xl` in the kit computes to 41.6px, not the pill token; raw 10, 12, 24, 8, 2, `rounded-[6px]`, `rounded-[2px]` | A brand that sets `--radius-control: 10px` gets half pill, half square | Route every control radius through `--radius-control` | M |
| S-22 | polish | Density | One density for everything | Tables want 36 to 40px rows; marketing wants more air | `data-density="compact, default, roomy"` on a container, scaling row height and paddings. Recommend: tables compact (40 row, 32 controls), dashboards default (40 controls, 24 padding), marketing roomy (48 controls, 96 sections) | L |

---

## Step 4: Visual hierarchy

| Page | Blur test reads | Verdict |
|---|---|---|
| Dashboard | 1 active nav pill, 2 "$1.24M", 3 pink "Needs you" card, 4 title | Active nav outranks everything on the page. Title is fourth. |
| Table | 1 nav action, 2 title, 3 toolbar | Table itself is flat; fine for data, but the primary action is in the nav, not near the table. |
| Form | 1 title, 2 form card, 3 Save | Good order. Checked state invisible (C-14). |
| Detail | 1 breadcrumb pill (full-width glass), 2 title, 3 tabs | Breadcrumb outranks the record title. |
| Landing | 1 headline, 2 primary action, 3 hero card | Correct. Works in grayscale (`shots/x-landing-gray.png`). |
| States | Even | Fine. Error and success notices look identical without colour (C-13). |

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| H-01 | medium | Dashboard | `shots/x-dashboard-blur.png`: saturated full-width nav pill is the strongest element | Von Restorff: the thing that stands out should be the thing to act on | Active nav item: tinted background with primary text, not a solid primary fill. Keep solid primary for the one primary action | S |
| H-02 | medium | Dashboard | Emphasis count at 1440: solid nav pill, big number, pink glow card, aura, pink bars, pink ring, avatars: 7 accents above the fold | Emphasis budget: more than 3 and nothing leads | One accent per panel; bars and ring in neutral with a single highlighted series | M |
| H-03 | medium | Detail | Breadcrumb sits in a full-width glass pill above the title | A wayfinding aid should be the quietest thing on the page | Plain inline breadcrumb, muted, no surface | S |
| H-04 | medium | Detail | Glass tabs: active tab barely differs from inactive; dark inactive trigger text 2.21:1 | Selection must be visible (also WCAG 1.4.11) | Active: solid card surface plus 500 weight; inactive text at muted-foreground | S |
| H-05 | low | Table | Mobile top bar rule keeps only `.bos-btn-primary`; a `cn-button` Create action is hidden at 390 | Primary action disappears on phones | Match on a data attribute, not a class | S |
| H-06 | low | All | App pages put the primary action in the nav and again in the page | Two primaries per view | Document: primary action lives in the page header; nav holds navigation only | S |
| H-07 | medium | Landing | Three identical charm shapes used as feature icons | Decoration standing in for meaning; the clearest "generated" tell on the page | Real icons for features, or no icon. See Q-06 | S |
| H-08 | polish | Compared with the reference | The reference page is one headline, one supporting line, two actions and whitespace. Ours stacks aura, glass, glow, gradient band and charms | Each device is a recorded decision, but stacked they compete | Cap decorative devices per view at two (see Q-01 to Q-07) | M |

Scan patterns: dashboard supports F scanning (title, then panels left to right). Table is a clean F. Landing is a Z (headline, action, hero card, stats). Form is single column, correct. Grouping uses containers well; the table page is the exception (S-06).

---

## Step 5: Type

About 50 distinct rendered text styles at 1440 light.

Sizes (px): 68, 60.2, 45.4, 43, 32, 27.7, 25.3, 23, 20, 19, 18, 17, 16, 15, 14, 13.4, 13, 12, 11. At 390 also 46.8, 40, 24, 21, 19.7.
Weights: 400, 500, 600, 700. Line heights: 1, 1.04, 1.05, 1.1, 1.15, 1.2, 1.3, 1.35, 1.5, 1.55, 1.6.

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| T-01 | critical | Controls | See X-01: buttons, inputs, selects, tabs render 16/400 instead of 14/500 | | | |
| T-02 | high | Scale | 19 sizes; neighbours 19/18/17, 16/15/14/13.4/13, 45.4/43 cannot be told apart | Adjacent steps must be clearly different (ratio 1.125 or more) | Nine tokens: 12, 13, 14, 16, 18, 22, 28, 36, 48, plus one fluid display. Map every rule to one | L |
| T-03 | medium | Scale | No type tokens: `brandos-ui.css` uses raw 0.875rem ×16, 0.8125 ×11, 0.9375 ×11, 0.75 ×7, 1.0625 ×4, 0.6875, 12px | A brand cannot retune type from the theme | `--text-xs..3xl` with paired `--leading-*` | M |
| T-04 | medium | Weights | 700 on `b`, avatar initials, option keys, brand `strong`; 600 on `bos-btn-*` vs 500 on `cn-button`. Decision on record: headings 500 | Four weights in play where the decision implies two or three; 700 needs a font file many brands do not ship (faux bold risk) | 400 body, 500 emphasis and headings, 600 only for buttons if at all. Drop 700. See Q-08 | S |
| T-05 | medium | Line height | 11 line heights | Same as T-02 | Four: 1.05 display, 1.2 headings, 1.4 UI, 1.55 body | S |
| T-06 | medium | Tracking | Body inherits letter-spacing -0.176px from the kit base, so 12 to 14px text is tracked tight | Negative tracking hurts small text legibility | 0 at 16px and below; negative only from 24px up | S |
| T-07 | low | Small text | 11px text (`bos-avatars-more`, 0.6875rem) | Below a 12px floor | 12px minimum | S |
| T-08 | low | Caps | Uppercase tracked labels at `brandos-ui.css:594`, `:1399`, `:1710` (12/600/0.48px) | Three places, consistent with each other; the reference rules avoid them | Keep or change to sentence case. See Q-07 | S |
| T-09 | low | Numbers | No `tabular-nums` on `bos-avatars-more`, pagination links, table numeric cells by default | Digits jitter and columns do not align | `font-variant-numeric: tabular-nums` on `td`, stats, pagination, timers | S |
| T-10 | medium | Greycliff CF | Not testable here. Theme writes `--font-sans: "<brand>", ui-sans-serif, system-ui, sans-serif` with no metric-adjusted fallback | Fallback swap shifts layout | Have `brandos theme` emit `font-display: swap` plus a `size-adjust` fallback face; have `verify` assert each used weight has a real face (no synthesis). Add `font-synthesis: none` | M |
| T-11 | low | Mono | `bos-bars` labels use Geist Mono, which the theme does not load | Silent fallback to the system mono; a second family against the one-family decision | Use the sans with tabular figures | S |
| T-12 | medium | Line length | Detail page body at about 85 characters per line at 1440 and 768 | Target is 45 to 75 | `max-width: 65ch` on prose inside cards | S |
| T-13 | medium | Levels | Dashboard shows 8 sizes above the fold (43, 45, 20, 17, 16, 15, 14, 13, 12) | More than 5 levels reads as noise | Falls out of T-02 | |
| T-14 | low | Truncation | Bars overlap (S-20); alert overlap (S-19); table at 390 clips to first column (N-07). No `text-wrap: balance` on headings, no `overflow-wrap` on badges | Long strings break layouts | Add `text-wrap: balance` to h1 to h3, `min-width: 0` plus ellipsis on row titles | S |
| T-15 | polish | Links | Plain links inside kit markup render browser blue and underlined in the CSS kit (no preflight) | Looks unstyled | Base rule for `a` in the bos layer (see N-01) | S |

---

## Step 6: Colour

### 6.1 Computed contrast (Insight theme; `tools/tokens.mjs`, `measure.json`)

Passing: foreground on background 17.0 light / 17.6 dark; muted text on every frost and glass tier 5.2 to 6.0 light, 6.1 to 8.1 dark; band text on all four band stops 4.74 to 10.66; primary-foreground on primary 4.94 / 4.67; primary as text 4.59 / 4.92; input border 3.15 / 3.52; solid focus ring 4.59 / 4.92.

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| X-01 | **critical** | Reset | `kits/react/src/styles/brandos-ui.css` (1.5.0 reset): `:where(input, button, textarea, select) { font: inherit; color: inherit; }` is unlayered. `brandos.css` imports `style-glass.css` in `layer(components)`. Unlayered beats layered regardless of specificity. Result in both kits and in the published guide: default button text is the page foreground on primary, **3.70:1 light, 3.58:1 dark**, and controls render 16/400. `measure.json` vs `measure-fixed.json`; `shots/form-1440-light.png` | WCAG 1.4.3 fails on the primary button of every app using 1.5.0 or 1.5.1 | Wrap the reset in `@layer base { }`. Verified on a patched copy: button text white, 14/500, 4.94:1 | S |
| X-02 | high | `verify` | `verify` did not catch X-01 | The release gate checks brand colours, not rendered contrast | Add a rendered-contrast pass to `brandos verify` (axe `color-contrast` on the guide in both modes) | M |
| C-01 | high | Dark | Destructive badge 3.66 (12/500); invalid input text 3.81; destructive alert description 3.92; `bos-option-key` 4.01 | 1.4.3 | Lighten dark `--destructive` text role, or add `--destructive-foreground-on-surface` checked at 4.5 | S |
| C-02 | high | Dark | Inactive glass tab trigger 2.21 | 1.4.3 | Use `--muted-foreground` (7.5) | S |
| C-03 | high | Focus | Elements with no custom focus style fall back to the UA ring in `--ring` at 50% alpha: 2.33 / 2.40 light, 2.01 / 2.00 dark | 2.4.7 and 1.4.11 need 3:1 | One global `:focus-visible` rule, solid `--ring`, 2px, offset 2px (see A-01) | S |
| C-04 | high | Learning | White on `--correct` 4.36 light, 2.17 dark; white on `--caution` 2.99 light, 1.90 dark; white on destructive 4.03 dark; `--caution` icon on card 2.99 light | 1.4.3 on quiz option keys | Derive a foreground per state with the same picker `brandos contrast` uses for primary (dark text on the light dark-mode fills) | S |
| C-05 | medium | Aura | Muted text over `backdrop-1` 4.40 light | 1.4.3 on lead paragraphs under the aura (page headers) | Cap aura alpha so muted text holds 4.5, or use foreground for leads in the aura zone | S |
| C-06 | medium | Boundaries | `--border` 1.21 / 1.26; `--edge` 1.28 / 1.32; `--edge-strong` 1.53 / 1.72; progress track 1.16 / 1.43 | 1.4.11 applies where the border is the only thing identifying a control: outline and glass buttons, checkbox, radio, switch track, progress track. Cards are exempt | Controls take `--input` (3.15 / 3.52) for their boundary; cards keep hairlines | S |
| C-07 | medium | Charts | `chart-4` on card 1.97 light | 1.4.11 | Run chart tokens through the contrast check at 3:1 in `brandos theme` | S |
| C-08 | low | Disabled | Disabled primary button 2.06 / 2.33; disabled input 3.42 | Exempt, but under 2.5 the label is hard to read at all | Disabled = 50% of foreground on muted surface, not 50% of primary | S |
| C-09 | medium | Scope of `contrast` | `brandos contrast` reports 150 checks pass while C-01 to C-07 fail | The checker covers base pairs only | Add the pairs in this table to the check list | M |

### 6.2 Structure, distribution, signals

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| C-10 | medium | Raw colour | `brandos-ui.css`: `#fff` ×6, `#000` ×4, 19 raw `oklch()`/`rgb()`; `style-glass.css`: 8 raw `oklch()`; tsx: `#ccc`, `#fff` (chart). `--correct` and `--caution` are hard-coded oklch pairs, not theme output | Components should use semantic tokens only; a second brand cannot move these | Tokens: `--on-solid`, `--scrim`, `--shadow-color`, `--success`, `--warning`, `--info` with foregrounds, emitted by `brandos theme` | M |
| C-11 | medium | State set | No `--success`, `--warning`, `--info` in the theme; alerts have default and destructive only | State colours cannot be consistent if three of the five do not exist | Add the roles (C-10) and alert, badge, toast variants | M |
| C-12 | medium | Distribution | Dashboard accent share is well above 10% (H-02) | Accent stops meaning "act here" | See H-01, H-02 | |
| C-13 | medium | Colour only | Success and error notices share one icon and differ only by tint (`shots/x-states-deuteranopia.png`); quiz progress segments (done, current, to do) differ by colour only; bars and donut have no text alternative | 1.4.1 | Distinct default icon per notice tone; current step gets a thicker or outlined segment; charts get a visually hidden data table | S |
| C-14 | high | Checked state | In the CSS kit, a checked checkbox and radio show a pink ring with no tick or dot. `shots/form-1440-light.png` | 1.4.1, and it looks broken. The indicator is a child Base UI renders only in React | CSS kit: draw the indicator with `:checked` / `[data-checked]` and a mask | S |
| C-15 | pass | Colour blind | Protanopia, deuteranopia, tritanopia on dashboard, table, states: correct vs incorrect options stay distinct by icon; status pills keep text. Failures are those in C-13 | | | |
| C-16 | medium | Glass tokens | Raw blur 12, 16, 20px beside `--glass-blur`; 36 `backdrop-filter` uses, no `@supports` fallback, no `prefers-reduced-transparency` | Untokenised glass cannot be tuned per brand; without blur support, 60 to 70% alpha panels sit on the aura unblurred | `--glass-blur-sm, md, lg`; `@supports not (backdrop-filter: blur(1px))` raises alpha to 0.92; honour `prefers-reduced-transparency` | M |
| C-17 | low | Glass stacking | Glass card inside glass panel inside aura (dashboard "Needs you", form switch group) | Each layer adds a border and a shadow; three deep reads muddy | Rule already on record (one solid surface per section): enforce in `audit` as "no glass inside glass" | M |
| C-18 | pass | Theme layer | No Insight strings or colours in `kits/`; only two code comments in `cli/lib` name Greycliff and Klinic as examples. Nordvane and Northwind examples validate | A second brand applies by theme alone, apart from C-10, S-21, T-03 | Reword the two comments | S |
| C-19 | low | High contrast | 3 `forced-colors` rules in `brandos-ui.css`, none in `style-glass.css` | Windows high contrast users lose borders on glass controls | `@media (forced-colors: active)` border fallback for kit controls | S |

---

## Step 7: UX laws

| ID | Sev | Law | Evidence | Proposed fix | Effort |
|---|---|---|---|---|---|
| U-01 | high | Fitts (2.5.8, 24×24) | Breadcrumb links 20h; table cell links 17h; checkbox and radio 16×16 (the kit adds an `after:` hit area in React; the CSS kit markup has none); switch 32×18 | Min 24px block size on inline links in nav and tables; hit-area pseudo element in the CSS kit | S |
| U-02 | medium | Fitts (touch, 44) | At 390 nearly every control is 29 to 40h; brand link 32×32; menu items 37h | Under `@media (pointer: coarse)`: min-height 44 on buttons, inputs, menu items, tabs | S |
| U-03 | pass | Fitts | Destructive actions are separated from common ones in dialogs and menus (separator plus end position) | | |
| U-04 | pass | Hick | Nav holds 4 items plus one action; toolbars 3 to 4; metric tabs 3 | | |
| U-05 | low | Hick | Guide lists 71 entries in one flat list | Group by purpose (inputs, overlays, navigation, data, feedback, learning) | S |
| U-06 | high | Jakob | CSS kit: breadcrumb `<ol>` shows "1. 2. 3.", pagination shows bullets, links are browser blue. `shots/detail-1440-light.png`, `shots/table-1440-light.png` | See N-01 | S |
| U-07 | medium | Jakob | Table at 390 shows only the first column, with no scroll inside the surface | See N-07 | S |
| U-08 | pass | Miller | Form is chunked into fieldsets; menus use groups and labels | | |
| U-09 | medium | Gestalt | S-06 (title detached from its content), H-03 (breadcrumb as a card), form switch group in a card of a different width from the form card | Align card widths within a column | S |
| U-10 | medium | Von Restorff | H-01, H-02 | | |
| U-11 | high | Aesthetic-usability | S-19 overlap, C-14 missing ticks, U-06 list markers, S-17 cut card: each one reads as "unfinished" and costs trust | Fix those four first | S |
| U-12 | medium | Doherty | Button has no `loading` prop (spinner is composed by hand); skeletons use `animate-pulse` with no reduced-motion rule | `loading` prop that sets `aria-busy`, disables, and keeps width | M |
| U-13 | medium | Tesler | No Form wrapper (shadcn has one): every consumer wires ids, `aria-describedby`, `aria-invalid` by hand, which is exactly where the kit's own markup goes wrong (A-04) | `Field` should generate and connect ids itself | M |
| U-14 | low | Postel | Inputs are unopinionated: no guidance for `inputmode`, `autocomplete`, paste trimming, flexible dates | Add a short "forgiving inputs" section to the guide and to `ui-migrate` | S |
| U-15 | pass | Peak-end | Empty state has a title, one line, one primary and one secondary action. Error notice says what happened, that data is safe, and what to do | | |
| U-16 | low | Goal-gradient | Quiz shows "Question 2 of 4" with segments (good); no generic Stepper for multi-step forms | Add a `Steps` component | M |
| U-17 | medium | Recorded copy rule vs reference | Greeting titles ("Welcome back") in examples | See Q-09 | |

---

## Step 8: Components

### 8.1 Coverage against shadcn

64 components. Present beyond shadcn: attachment, bubble, code-block, marker, message, message-scroller, questionnaire, trace, toast (Base UI) alongside sonner.

Missing as components: **Form** (react-hook-form wrapper), **Data Table** (markup pattern only), **Date Picker** (markup pattern only), **Typography** (markup only). Everything else on shadcn's list is present.

### 8.2 Cross-cutting findings (apply to many components)

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| A-01 | high | Focus | Three treatments: kit 3px ring shadow; `bos-btn-*`, `bos-segmented`, `bos-row`, menu `summary` 2px outline (`brandos-ui.css:342, 565, 800, 1851, 2018`); UA default at 50% alpha for `bos-sidebar-item`, `bos-sidebar-toggle`, `bos-sidebar-brand`, `bos-brand`, `bos-link-pill`, `bos-metric-tabs button`, `a.bos-person`, `bos-panel-scroll`, breadcrumb and plain links (`tools/focus3.mjs`) | 2.4.7, 1.4.11; consistency | One token set (`--focus-width`, `--focus-offset`, `--focus-color`) and one global `:focus-visible` rule used by both layers | M |
| A-02 | high | Focus | No visible focus on `cn-button-variant-glass`, `cn-tabs-content`, `cn-item`; invalid input focus looks identical to its error state | 2.4.7 | Covered by A-01; invalid plus focus shows ring and error border | S |
| A-03 | high | Motion | `style-glass.css`: 64 animation uses, 0 `prefers-reduced-motion` rules. `brandos-ui.css` has 5 blocks (lines 425, 755, 1255, 2022) | 2.3.3; users who ask for less motion still get zoom and slide on every overlay | One global block: animations and transitions to 0.01ms, keep opacity fades | S |
| A-04 | high | CSS kit a11y | axe: `aria-toggle-field-name` ×27 (checkbox, switch, radio: `label for` does not match generated `base-ui-_R_x_` ids); `aria-progressbar-name`; `aria-required-children` (`.cn-item-group`); `aria-prohibited-attr` (skeleton `aria-label` on a div) | People copy this markup as shipped | Render markup with stable ids; `role="status"` on skeleton; label on progress; `role="list"` children fixed | M |
| A-05 | medium | bos a11y | `scrollable-region-focusable` on `.bos-panel-scroll`; `link-name` on `.bos-brand` at 390 when the name is hidden | 2.1.1, 2.4.4 | `tabindex="0"` plus label on scroll regions; keep the brand name visually hidden instead of `display: none` | S |
| A-06 | medium | Motion | `transition-all` ×5 in `style-glass.css`, ×6 in tsx (accordion, badge, button, input, input-otp, navigation-menu, progress, sidebar, switch, tabs). Durations in `brandos-ui.css`: 150ms ×44 plus 40, 80, 120, 160, 200, 220, 240, 280, 320, 400, 600ms, 0.9s, 1.6s. `--motion-fast` and `--motion-base` exist and are mostly bypassed | Animating everything causes layout jank; 13 durations is no system | Named properties only; three durations (120, 200, 320) and one easing, all tokens | M |
| A-07 | low | Hover | No `@media (hover: hover)` guards | Hover styles stick after tap on touch | Wrap hover rules | S |
| A-08 | low | Layers | z-index 20, 30, 40, 50, 60, 70 (bos) and 10, 20, 50 (kit), raw | Overlay order between the two layers is accidental | `--z-sticky, dropdown, overlay, modal, toast` | S |
| A-09 | medium | Magic numbers | tsx arbitrary values: `border-[1.5px]`, `bottom-[-5px]`, `ring-[3px]`, `rounded-[2px]`, `text-[0.8rem]`, `w-[2px]` | Tokens only | Map to tokens | S |
| A-10 | low | API | `collapsible` and `direction` accept no `className`; composition is `render` (Base UI), undocumented | Consistency; people will try `asChild` | Pass `className` through; one guide page on `render` | S |
| A-11 | medium | API | No `loading` on Button; no `size` on Input, Select or Textarea to match Button sizes | Same-row alignment needs matching sizes | Add `size` (sm, default, lg) to field controls | M |
| A-12 | pass | Types | No `any`; `tsc -b` clean | | | |
| A-13 | medium | Docs | Registry has 71 slugs for 64 components, last regenerated at 1.0; states (disabled, invalid, loading, read-only) are not shown for most | Docs should show every variant and state | A states row per component | L |

### 8.3 Per component

States verified in source and rendered markup. "Std" = default, hover, focus-visible, disabled present and correct apart from the cross-cutting findings above (X-01, A-01, A-03, A-06 apply to all).

| Component | Finding | Sev | Fix | Effort |
|---|---|---|---|---|
| accordion | Std. `transition-all` on panel | low | Height only | S |
| alert | N-02: action overlaps text (S-19). Only default and destructive tones | high | Grid; add tones (C-11) | S |
| alert-dialog | Std. Focus trapped by Base UI; destructive action is not first in tab order (good) | pass | | |
| aspect-ratio | No issues | pass | | |
| attachment | Remove button under 24px | medium | 24 min | S |
| avatar | Initials 700 weight; `bos-avatars-more` 11px, not tabular | low | 500, 12px | S |
| badge | 20h, 12px; dark destructive 3.66; `transition-all` | high | C-01 | S |
| breadcrumb | N-01 list markers in CSS kit; links 20h; UA focus ring | high | Reset, 24 min | S |
| bubble / message / message-scroller | Std. Scroller region needs `tabindex` and a label | medium | A-05 | S |
| button | X-01. Glass variant has no focus ring. No `loading`. Second system `bos-btn-*` | critical | X-01, A-01, S-11 | M |
| button-group | Std | pass | | |
| calendar | Day cells 32px (under 44 touch); today vs selected differ mainly by colour | medium | 40 cells on coarse pointers; ring on today | S |
| card | `cn-card` padding `24px 0` with inner X padding vs `bos-panel` 24 all round | low | One model | S |
| carousel | Prev and next 32px; no visible pause or position text | medium | 40px; "2 of 5" live text | S |
| chart | `#ccc`, `#fff` literals; `chart-4` 1.97; colour-only series | medium | C-07, C-10, C-13 | M |
| checkbox | 16px; no indicator in CSS kit; unnamed in markup | high | C-14, U-01, A-04 | S |
| code-block | Copy button under 24px; long lines scroll (good) | low | 24 min | S |
| collapsible | No `className` | low | A-10 | S |
| combobox / command | Std. Empty state present. Items 32h | low | 36 to 40 | S |
| context-menu / dropdown-menu / menubar | Items 37.2h, 10px radius; uppercase label | low | S-15 | S |
| dialog / sheet / drawer | Std. Zoom and slide ignore reduced motion; close button 28px | medium | A-03; 32px | S |
| direction | No issues | pass | | |
| empty | Good anatomy | pass | | |
| field | Label to control 12; ids not wired in markup | medium | S-09, U-13 | M |
| hover-card / popover / tooltip | Std. Tooltip 12px text on solid: passes | pass | | |
| input | X-01 (16/400); `transition-all`; invalid plus focus indistinct; dark invalid text 3.81 | high | X-01, A-02, C-01 | S |
| input-group | Addon padding uses 2.5 and 3.5 steps | low | S-02 | S |
| input-otp | `transition-all`; slots 36w on phone | low | 40 | S |
| item | No focus ring; group ARIA wrong | high | A-02, A-04 | S |
| kbd | 11 to 12px; fine | pass | | |
| label | Disabled label 3.44 | low | C-08 | S |
| marker | Colour-only by default | low | Add shape or text | S |
| native-select | X-01; 40h matches input | critical | X-01 | S |
| navigation-menu | `transition-all`; trigger chevron rotates without reduced-motion guard | low | A-03, A-06 | S |
| pagination | N-01 bullets; numbers not tabular; links 36 | high | Reset | S |
| progress | Unnamed in markup; two visual styles (`bos-progress` neutral vs `cn-progress` primary); track 1.16 | medium | One style; C-06; A-04 | S |
| questionnaire | Option keys fail contrast (C-04); 700 weight | high | C-04 | S |
| radio-group | 16px; no dot in CSS kit; unnamed | high | C-14, A-04 | S |
| resizable | Handle 1px wide with a small hit area | medium | 12px hit area, visible on focus | S |
| scroll-area | Thumb contrast under 3:1 at rest | low | Use `--input` | S |
| select | X-01 on trigger; items 32h | critical | X-01 | S |
| separator | Decorative by default (good) | pass | | |
| sidebar | `transition-all`; items use UA focus ring; toggle 36 | medium | A-01, A-06 | S |
| skeleton | `animate-pulse` ignores reduced motion; `aria-label` on a div | medium | A-03, A-04 | S |
| slider | Thumb 16 to 20px (under 24) | medium | 24 thumb or 44 hit area | S |
| sonner / toast | Two toast systems shipped | medium | Pick one, document the other as legacy | S |
| spinner | Has `role="status"` (good); spins under reduced motion | low | Slow to 2s | S |
| switch | 32×18; `transition-all`; unnamed in markup | high | U-01, A-04 | S |
| table | N-07: clipped at 390; cell links 17h and browser blue; no tabular figures; no sort or selected styles in CSS kit | high | Scroll wrapper, T-09 | S |
| tabs | X-01; active glass tab unclear; panel has no focus ring; dark inactive 2.21 | high | H-04, C-02, A-02 | S |
| textarea | X-01 | critical | X-01 | S |
| toggle / toggle-group | Pressed state is a tint only (under 3:1 against unpressed) | medium | Add weight or inset border | S |
| trace | `line-clamp-2` may be missing from the compiled CSS kit (R-05) | medium | Rebuild | S |

### 8.4 Plain CSS kit

| ID | Sev | Area | Evidence | Why it matters | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| N-01 | high | Reset | `kits/css/src/glass-ui.src.css` imports Tailwind theme and utilities but no preflight; the 1.5.0 reset does not cover lists or links. Breadcrumb shows "1. 2. 3.", pagination shows bullets, links are blue | Looks unstyled | In `@layer base`: `:where(ol, ul)[class] { list-style: none; margin: 0; padding: 0 }`, `:where(a) { color: inherit; text-decoration: inherit }` | S |
| N-02 | medium | Row | Row chevron renders nothing in static markup | Affordance missing | Inline SVG or mask | S |
| N-07 | high | Table | At 390 only the first column is visible | Data is unreachable on phones | `overflow-x: auto` wrapper with `tabindex="0"` and a label | S |

---

## Step 9: Tooling

| ID | Sev | Check | Result | Proposed fix | Effort |
|---|---|---|---|---|---|
| Q9-01 | medium | Lint | No linter in the repo | ESLint (typescript, react-hooks, jsx-a11y) plus Stylelint with a rule banning raw colours and off-scale spacing | M |
| Q9-02 | medium | Tests | None | Start with three: theme snapshot for the two example brands, `contrast` pair list, and an axe run over the guide | M |
| Q9-03 | pass | Typecheck | `tsc -b` clean | | |
| Q9-04 | low | Build | Vite build passes with one warning: JS chunk 1,849 kB (520 kB gzip) | Lazy load recharts, calendar and carousel docs pages | S |
| Q9-05 | medium | Script | `preview/app` `npm run contrast` fails with `MODULE_NOT_FOUND` (`scripts/contrast.mjs` does not exist) | Point it at `node ../../cli/brandos.mjs contrast` or delete it | S |
| Q9-06 | pass | Validate | Both example brands valid; Insight theme 150 base checks pass | | |
| Q9-07 | medium | Dependencies | `npm audit`: root 0; `preview/app` 10 (1 low, 4 moderate, 5 high: body-parser, deepmerge, fast-uri, minimatch, systeminformation and others, all dev tooling) | `npm audit fix`; the rest via a `shadcn` CLI bump | S |
| Q9-08 | high | axe | As shipped: `color-contrast` ×42 nodes (most from X-01), `aria-toggle-field-name` ×27, `aria-progressbar-name`, `aria-required-children`, `aria-prohibited-attr`, `scrollable-region-focusable`, `link-name` | See X-01, A-04, A-05 | |
| Q9-09 | pass | Overflow | No horizontal overflow on any test page at any width | | |
| Q9-10 | medium | Packaging | Root `package.json` has no `exports`, `files`, `bin` or `peerDependencies`; `kits/react` has no `package.json` (components are copied in by `brandos install`, shadcn style) | Fine for copy-in distribution, but nothing states which versions of React, Tailwind and Base UI the kit needs | Add `bin`, `files`, `engines`; write a `kits/react/requirements.json` that `install` checks against the target app | S |
| Q9-11 | pass | Tree-shaking | Components are source files imported one by one; nothing is bundled | | |
| Q9-12 | not run | Fresh consumer | I did not run `brandos install` into a new scratch app in this pass. Kit and preview copies are in sync (`diff -rq` clean) | Add to the release checklist and CI | M |
| Q9-13 | medium | CI | Workflows cover mirroring and releases only | Add a `check` workflow: build kits, fail on diff, typecheck, contrast, axe | M |

---

## 10. Questions (finding conflicts with a recorded decision)

| ID | Recorded decision | What the reference rules say | Question |
|---|---|---|---|
| Q-01 | Liquid glass is the design language | "Do not replace removed decoration with another trend, such as glass" | Keep glass as the identity (my recommendation), and limit it to chrome (nav, overlays, toolbars) with solid cards for content? |
| Q-02 | Bento panels for homes and dashboards | Avoid bento grids; vary card sizes for a reason | Keep bento, but drop `bos-tall` filler so panels size to content (S-17)? |
| Q-03 | Pill controls (`--radius-control: 999px`) | "Avoid pills everywhere"; controls 8 to 10 | Keep pills for buttons and tags, but move inputs, selects and menu items to 12px? Text inputs as pills clip long values and look unlike fields |
| Q-04 | One gradient band per page | No hue gradients | Keep as is? It passes contrast on all stops |
| Q-05 | At most one `data-glow` panel | No coloured glows | Keep, or replace with a 1px primary border? |
| Q-06 | Charms as decorative shapes | No decorative blobs or icons | Keep for marketing heroes only, and bar them from standing in for feature icons (H-07)? |
| Q-07 | Uppercase tracked menu and rail labels | Sentence case, no tracked caps | Switch to sentence case 12/500 muted? |
| Q-08 | Headings at 500 | 400 and 500; 600 rare; never 700 | Drop 700 entirely and move `bos-btn-*` from 600 to 500 (T-04)? |
| Q-09 | Greeting titles in examples ("Welcome back") | No greeting headlines | Replace with a title that states the page's content ("Delivery this week")? |
| Q-10 | `--page-max: 1680px` | Readable widths; page edges 24 to 32 | Keep 1680 for dashboards and tables, add `--page-max-prose: 720px` and `--page-max-form: 640px`? |
| Q-11 | Card 24, row 18, inner 14 radii | Inner radius = outer minus padding | Compute inner radii from `calc()` instead of fixed 18 and 14? |
| Q-12 | Library described as "shadcn/Radix style" | The code is Base UI | Is Base UI the intended primitive layer? If yes I will fix the docs (R-08), not the code |
| Q-13 | Two toast systems (sonner and Base UI toast) | | Which one is the default? |
| Q-14 | Insight primary on dark is 4.67:1 with white text | | Comfortable with under 0.2 of headroom, or should `theme` target 5:1? |

---

## Summary counts

Critical 1 (X-01). High 21. Medium about 45. Low and polish about 35. Questions 14.

---

## 11. What 1.6.0 did (added after approval, 12 Nov 2026)

### Fixed and verified

Checked by re-running the measurements, axe and `brandos verify` on the same six test pages, light and dark, at 1440, 768 and 390.

| Finding | Result |
|---|---|
| X-01, T-01 | Reset moved to the base layer. Default button text 4.94:1 light, 4.67:1 dark, 14px medium |
| X-02 | `verify` reports "Text too faint to read". It lists the 1.5.1 buttons at 3.70:1 and reports none on 1.6.0 |
| A-01, A-02, C-03 | One solid focus outline from three variables, on every focusable element |
| A-03, A-07, C-16, C-19 | Reduced motion and reduced transparency honoured kit-wide; solid fallback without backdrop blur; forced-colours borders |
| C-01, C-04, C-05, C-07, C-09 | Dark red-on-tint text, quiz option keys, the light wash and chart colours pass; `contrast` runs 172 checks (was 150) |
| C-14 | Checked boxes and radios keep their fill |
| S-04, S-06, S-07, S-09, S-10, S-12 | Card padding and bento gap 24; title to content 32; no doubled stat margin; label to field 8; gutter 16 to 32 |
| S-11, U-02 | `bos-btn` matches `cn-button` (32, 40, 48; 14px medium); 44px on touch |
| S-19 | Alert action has its own column |
| S-21 | Pill radius always from `--radius-control` |
| T-02 (partly), T-03, T-07, T-09, T-11, T-12 | Small-text tokens, 55 raw sizes mapped, 12px floor, tabular figures, no stray mono, measure on prose |
| H-04, H-05 | Selected glass tab is a solid chip; a `cn-button` primary survives in the phone top bar |
| A-04, A-05 (partly), A-06 | Toggles named in markup; item group role fixed; skeleton and progress demos named; `transition-all` replaced (two left where size animates: progress, sidebar) |
| N-01, T-15, U-06 | No list markers; links take their text colour; buttons start transparent |
| R-03, R-05, R-07, Q9-05, Q9-13 | Run output ignored; CSS kit, markup, preview and guide rebuilt; contrast script works; `Check` workflow added (not yet run on GitHub) |

axe totals across 24 page and theme combinations: before 95 nodes (42 contrast, 27 unnamed toggles, 3 progress, 3 list children, 3 prohibited attribute, 5 link name, 3 scroll region, 9 from my own test markup). After: 3 scroll region (needs `tabindex` in the page's markup, now documented) and the same 9 of mine.

### Corrections to the audit above

- **C-14** blamed missing markup. The tick was there; a later rule in `style-glass.css` painted the unchecked background over the checked fill. This affected the React kit too.
- **N-07** said the table was clipped on phones. It scrolls sideways inside its container; what is missing is a visual cue and keyboard access to the scroll area.
- **R-04** `preview/dist` is used by `brandos preview`, so it stays committed (now rebuilt). Only the markup build cache was removed.
- **R-08** the skill docs already describe Base UI and `render` correctly. Nothing to change.
- **H-01** conflicts with a recorded rule (brand colour for the active nav item), so it should have been a question. It was not changed.

### Not done in 1.6.0

Held because they change a recorded decision (need an answer first): Q-01 to Q-14, H-01, H-02, H-07, H-08, T-04, T-08.

Not started (larger pieces, proposed for 1.7.0): S-22 density setting; C-10, C-11 success, warning and info roles from the theme; U-12, A-11 `loading` on Button and `size` on fields; U-13 Form wrapper; U-16 Steps; A-13 state rows in the docs; Q9-01, Q9-02 lint and tests; T-10 Greycliff CF loading checks (needs the font files); S-01, S-02, S-05, S-13, S-14, S-15, A-08, A-09 remaining off-grid values, tag and tab heights, z-index and motion tokens; T-05, T-06 line-height mapping and small-text tracking; S-17, S-20 bento filler and bar labels; C-06, C-08 control boundaries and disabled contrast; Q9-07 dev dependency advisories in `preview/app`; Q9-12 fresh consumer install test; R-01, R-02 tag clean-up.

New finding while verifying: `brandos verify` reports the quiz outcome colours (`--correct`, `--caution`) as off-brand on pages that use them. This predates 1.6.0. They should either come from the theme or be allow-listed.

Also note: `preview/app/src/styles/theme.css` (the 1.0 preview theme) fails two of the new contrast checks in dark mode. Regenerate it with `brandos theme`.
