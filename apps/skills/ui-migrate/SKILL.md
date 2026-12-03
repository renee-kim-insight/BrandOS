---
name: ui-migrate
description: Rebuild an existing app's UI with the BrandOS component kit, one page at a time, with the person approving each page before moving on. Swaps hand-built elements for kit components and restructures parts of pages into better components. Use after brand-apply has installed the kit, or when someone asks to make their app use the components.
---

# UI migration, page by page

Goal: every page uses the kit components and theme tokens, behaves exactly as before, and has been approved by the person.

## 0. Understand the app first

Before touching code, read the main routes and components and tell the person in two or three sentences what you think the app is for and who uses it. Ask them to confirm or correct. Restructuring decisions depend on this.

## 0b. Record the baseline

Before changing anything, run the app's own checks and note the results: type-check, lint and tests (for example `npm run typecheck`, `npm run lint`, `npm test`). After each item, run them again. Anything that newly fails is caused by the migration and must be fixed before the item is shown; anything that already failed is reported, not hidden.

## 1. Make the plan

```
brandos scan <app>
```

This writes `MIGRATION.md`: shared layout first, then every page, each with the hand-built elements found and the component that replaces them, plus hard-coded colours to remove. Read it, fix anything it got wrong (missed pages, wrong order), and show the person the list of pages in order.

`MIGRATION.md` is the source of truth for progress. If it already has `[x]` or `[~]` items, you are resuming: continue from the first item that is not `[x]`.

## 1b. Make it systemic first

Before any single page, find the app's shared building blocks (card, panel, stat card, page header, section header, badge, pill, avatar, progress bar, button, chip, table, empty state) and list which pages use each. Restyle those once, with the shared layer, so every page inherits the change. Styling one page's own elements leaves every other page behind.

Also point the app's own design tokens (its CSS variables for primary, text, borders, surfaces, radius, font) at the BrandOS theme variables in one file, imported after the app's CSS. That moves the whole app onto the brand in one step.

### The shared layer (brandos-ui.css)

Every kit installs `brandos-ui.css`. Use its classes and the theme variables instead of writing new styles:

| Need | Use |
|---|---|
| Background behind the app | `bos-backdrop` on the root element: one glow of brand colour fixed at the top edge, so glass always has colour to frost (`data-aura="soft"` for pools in three corners; `bos-aura` adds a second glow lower down on long pages) |
| The one featured thing in a section (the next step, the user's level, a key form) | `bos-surface` (solid, soft shadow; `bos-surface-lg` for the hero card) |
| Secondary items, the app bar, floating controls | glass: `bos-glass`, rows in `bos-rows` > `bos-row` (solid on hover when clickable) |
| Repeating cards in a grid | `bos-tile` in `bos-grid-3` or `bos-grid-2` (solid on hover when it is a link) |
| Panels and ordinary cards in dense app screens | `bos-frost` (`bos-frost-strong`, `bos-frost-light` for the other tiers) |
| Menus, dropdowns, popovers, dialogs | `bos-overlay` |
| Card padding and radius | `bos-card`, `bos-card-compact` |
| App bar (brand, nav, actions) | `bos-shell` with `bos-brand`, `bos-nav` > `bos-nav-list`, `bos-actions`; `data-priority="low"` on items that may move into `bos-nav-more`; `bos-nav-toggle` for small screens |
| Page title block (app screens) | `bos-page-header` with `bos-title` and `bos-subtitle` |
| App shell (chosen by purpose, see "Choosing the navigation") | Top bar for apps people explore: `bos-shell-wrap` > `bos-container` > `bos-shell bos-glass` with `bos-brand` (logo, name, optional `<small>` subtitle), `bos-nav` > `bos-nav-list` (up to 6 main pages, `aria-current="page"` on the active one), a `<details class="bos-menu-wrap bos-nav-more">` More menu only when there are more than six, then `bos-actions`: search, the one Create action (`bos-btn-primary`), and the user menu (`<details class="bos-menu-wrap bos-menu-end">`: settings, admin, theme, sign out). Sidebar for apps with one main job: `bos-app` > `bos-sidebar` (`bos-sidebar-head` with brand and `bos-sidebar-toggle`, `bos-sidebar-section` of `bos-sidebar-item`s, `bos-sidebar-footer` with settings and the user) + `bos-main`; collapsible with `data-collapsed` |
| Page layout | `bos-container` (or `bos-content`) for width and margins, `bos-page` for the stack of title block and sections, `bos-stack` inside a section. Never set page width, margins or section spacing by hand |
| The top of a page | One of the heroes in "Choosing the top of a page" below: `bos-hero-compact`, `bos-hero-overview`, `bos-hero-search`, `bos-hero-chat`, `bos-hero-split`, or `bos-record-header` |
| Type sizes | `bos-display` (landing and welcome only), `bos-h1` (every page title, home included), `bos-h2`, `bos-h3`, `bos-lead`, `bos-stat`. Sizes come from `--text-*`; never set a heading size by hand |
| Work queues, big search, chat | `bos-queue` (numbered next actions, the first is solid), `bos-search-xl`, `bos-composer`, `bos-suggestions` |
| Type scale | `bos-display`, `bos-h1`, `bos-h2`, `bos-stat` use `--font-heading` (the body font at a heavier weight, unless the brand opts in to its display font); `bos-h3`, `bos-lead`, `bos-label`, `bos-caption`, `bos-kicker` use the body font |
| Section with a featured item and a list | `bos-block` > `bos-sec-head` (title plus `bos-text-link`), then `bos-feature-grid` with a `bos-surface bos-feature` and a `bos-rows` list |
| The closing call to action | `bos-band` (the brand gradient, once per page) with a `bos-btn-glass` on it |
| Badges, avatars, icon frames | charms: `bos-charm` plus a shape (`bos-charm-petal`, `-leaf`, `-arch`, `-bloom`, `-pebble`, `-tab`), a fill (gradient by default, `-primary`, `-soft`, `-secondary`) and a size (`-sm`, `-md`, `-lg`); `bos-avatar` for initials |
| The user's own status | `bos-pill` |
| Ranked lists, leaderboards | `bos-table-wrap` > `bos-table`, `bos-rank` (`bos-rank-top` for first), `bos-row-self` on the user's row |
| Sections | `bos-section`, `bos-section-title` |
| Tabs, filters, view switches | `bos-segmented` (selected item: `aria-selected="true"`, `aria-pressed="true"` or `data-active`), counts in `bos-count` |
| Buttons | `bos-btn-primary` (one per view), `bos-btn-glass` for every secondary action (glass at rest, solid on hover); sizes `bos-btn-sm`, `bos-btn-lg`. Component-library secondary and glass buttons follow the same rule automatically |
| A whole card that is a link | `bos-card-link` on a real `<a>` or `<button>` |
| Tags and status | `bos-chip`, `bos-status-done` |
| Ordered steps (levels, tiers, stages) | `--ramp-0` to `--ramp-5` with `--ramp-N-foreground`, classes `bos-ramp-N`, `bos-dot-N`, `bos-ramp-gradient` |
| Progress | `bos-progress` (muted), `bos-progress-primary` for the user's one main bar |
| Motion | `bos-enter` (one block appearing), `bos-stagger` (list or grid, children arrive in turn), `bos-page-*` (route changes), `bos-skeleton` (loading); overlays and progress animate automatically |
| Search and filter rows | `bos-filters` (one height, aligned); native selects get an inset chevron and right padding automatically, or add `bos-select` |
| Sticky app bar | `bos-shell bos-glass` inside `bos-shell-wrap`; content scrolls under the bar and blurs through it (`data-fade` on the wrap hides content in the gap above instead) |
| Spacing | `--space-1` to `--space-9` (4, 8, 12, 16, 24, 32, 48, 64, 96 px) |

### Colour sweep beyond CSS

Off-brand colours usually survive in places a stylesheet search misses. Check all of these, and `brandos scan` flags most of them:

- `<style>` blocks, inline `style` and `:style` bindings
- colour maps and helpers in code (`levelColors`, `getStatusColor()`)
- status props such as PrimeVue `severity="success"` or `"info"`
- colours sent by the API or seed data (the frontend decides colour by meaning, for example by level number, whatever the data says; do not change backend data without asking)
- SVGs and images with colours baked in (report these and propose a fix before changing them)
- chart settings (use `--chart-1` to `--chart-5`)

### Palette lock

Every coloured value must come from the brand. Blacks, whites and greys are free; anything with colour must share a hue with one of the brand colours in `palette.json` (tints, shades and glass over brand colours are fine). Fonts must be the brand's fonts or generic fallbacks. Two checks enforce it, and a page is not done until both pass:

- `brandos audit <app>`: scans the app's code (CSS, templates, scripts) and lists every off-brand colour and font with file and line.
- `brandos verify <url> --app <app>`: opens the running app in a real browser, in light and dark, and lists every off-brand colour and font actually on screen, including ones that come from data, runtime styles, third-party components and icons. Needs Playwright (`npm install playwright && npx playwright install chromium` in the brandos folder).

When either finds something, fix the source: map it to a theme token (`--primary`, `--ramp-N`, `--chart-N`, `--destructive`, a neutral), never just change the hex to a brand hex in place. The only colour allowed outside the brand is the standard error red, and only when the brand defines no error colour.

## 2. For each item, in order

### a. Propose

Fill in _Restructure ideas_ for this item in `MIGRATION.md`, then tell the person in plain words what you plan, for example:

> Header: the four links become a navigation bar with the current page highlighted, "New order" becomes the primary button, and the user menu becomes an avatar with a dropdown.

For small swaps, proceed. For restructures that change layout or how something is used, wait for a yes.

### b. Rebuild

- Replace hand-built elements with kit components. Use the variants and props that exist; do not restyle components with extra classes beyond layout (spacing, width, grid placement).
- Replace hard-coded colours and fonts with theme tokens.
- Keep every handler, data binding, route, form field name, test id and accessibility attribute. If a test breaks, the migration is wrong.
- New browser APIs must not break tests or server rendering. Guard `localStorage`, `sessionStorage`, `matchMedia`, `ResizeObserver` and similar: check they exist and wrap storage in try/catch, falling back to a default. Test environments (jsdom, SSR) often lack them.
- Delete CSS that only styled the old elements, once nothing else uses it.
- Apply the design rules below.

### c. Show

Run `brandos audit` and `brandos verify` for the page. Verify must report nothing off-brand, no failed requests or script errors, no clickable thing without a hover change, no broken corners, no content cut off by its container, no sideways scrolling and no broken images. Also look at the page yourself at 1440 and 390px wide, in light and dark: everything visible, nothing overlapping, every menu and dialog opening in full. Mark the item `[~]` in `MIGRATION.md`. Run the app (or reload it) and give the person the URL of the page, plus a short summary: what changed, and anything you chose not to change and why. A before-and-after screenshot helps when you can take one.

### d. Wait

Do not start the next item. The person either:

- **approves**: mark it `[x]` and write "Approved" with the date under _Review_; or
- **asks for tweaks**: make them, note them under _Review_, show again, and wait again.

Then go to the next item.

## The layout system

Every app uses the same measurements, set once in `brandos-ui.css`. Pages change what's inside them, never these.

| Token | Value | Used for |
|---|---|---|
| `--page-max` | 1680px | The width of every page and of the nav bar, so their edges line up. Pages use the window; running text is held to `--measure` |
| `--page-gutter` | 16 to 32px | Left and right page margin: slim, but never tighter than the card corners |
| `--measure` | 72ch | Longest line of running text (leads, descriptions, prose) |
| `--page-top` | 48px | Nav bar to page title |
| `--section-gap` | 64px, or 48px with `data-density="content"` | Between sections, and the only space between them (`bos-page` sets it). 64px for landing and welcome pages; 48px for dashboards, lists and resource pages |
| `--block-gap` | 24px | Section title to its content, and between cards |
| `--pad-card` / `--pad-tile` / `--pad-row` | 24px / 24px / 16px 20px | Inside surfaces, tiles and glass panels, rows and queue items |
| `--radius-control` / `--radius-card` / `--radius-row` / `--radius-inner` | pill / 24px / 18px / 14px | Buttons and inputs, cards and tables, rows, anything inside a card |
| `--control-h-sm` / `--control-h` / `--control-h-lg` | 32px / 40px / 48px | Height of buttons, inputs and selects. Controls in one row share one height. On touch screens the default becomes 44px |
| `--text-xs` / `--text-sm` / `--text-md` / `--text-base` / `--text-lg` / `--text-xl` | 12 / 13 / 14 / 16 / 18 / 20px | Small text. Headings use `--text-h1` to `--text-h3`. Never set a font size that isn't one of these; nothing is smaller than 12px |
| `--focus-width` / `--focus-offset` / `--focus-color` | 2px / 2px / the ring colour | The one focus ring, drawn for every focusable element. Never remove it and never restyle it per component |

Rules:
- Every block on a page spans the same width: the page container. Heroes, queues, lists, grids and tables all line up with the page title on the left and the nav bar on the right. Only text gets a narrower measure (`bos-lead` stops at 60ch), and it stays aligned to the same left edge, or centred in a centred hero.
- No hand-set widths, margins, paddings, gaps or radii on page-level blocks. If something needs a size that isn't a token, ask the person.
- Corners: anything inside a rounded container uses `--radius-inner`. Don't put `overflow: hidden` on a rounded container that holds menus, popovers, focus rings or tooltips; round the container and let its children sit inside the padding, or use `bos-clip`, which keeps room for focus rings. Tables go inside `bos-table-wrap`, which rounds the frame, never the cells.
- Glass needs a visible edge everywhere, on white as much as on colour: use the BrandOS classes, which draw it with `--edge`.
- Every clickable thing has a hover state, and nothing else does: links, buttons, menu items, chips that act, rows and cards that are links. `brandos verify` hovers every clickable thing and lists the ones that don't change. Mark a deliberately static demo or preview with `data-bos-static`.

## Choosing the top of a page

Ask: what is the first thing a person does on this page? Then pick the pattern that serves that. These are starting points, not the only options: if a page needs something else, compose it from the same parts, keep the shared type sizes and shell, and say why in `MIGRATION.md`.

| The page is for | Pattern | Looks like | Avoid |
|---|---|---|---|
| Acting on what needs attention (a work queue, "up next", approvals) | `bos-hero-compact` then `bos-queue` | Greeting or title in `bos-h1`, one line saying how many things need them, then the queue full width with the first item solid | A giant greeting beside the queue with empty space; a row of stat boxes |
| Seeing how things stand (metrics, an estate, a portfolio) | `bos-hero-overview` then `bos-stats` | Title and one-sentence summary left, the page's actions right, then 3 to 5 numbers that change what someone does | Numbers that are just counts of static things |
| Finding something (a library, a knowledge base, a directory) | `bos-hero-search` | Centred title and lead, a wide `bos-search-xl`, ways in as `bos-suggestions` (stages, categories, recent searches) | Putting the search in a side card; stats about how much content exists |
| Asking an assistant | `bos-hero-chat` | Centred greeting, a full-width `bos-composer`, suggested prompts as `bos-suggestions` that wrap to show the whole question | Side-by-side greeting and composer; truncated suggestions; counts of assistants or prompts |
| Explaining the product (landing, welcome, first run) | `bos-hero-split` | `bos-display` title and story left, one featured `bos-surface` or visual right, optional `bos-stats` that support the story | Using this on everyday app pages |
| One record (a project, customer, agent, document) | `bos-record-header` | Title in `bos-h1`, key facts as chips, actions right; content starts straight after | A hero of any kind |

Stats belong only where the numbers are the point and someone would act on them. Never show counts of things that rarely change (number of assistants, prompts, published entries, stages).

## Choosing the navigation

Ask why people open the app.

| People come to | Use | Examples |
|---|---|---|
| Look around and find things: browse, search, explore, try things | Top bar (`bos-shell`) | A knowledge base, a library of standards, a catalogue of assistants, a marketplace |
| Get one main job done, with the rest there when needed | Sidebar (`bos-app`, collapsible) | Training and courses, a delivery tracker, a build pipeline, a queue of work |

- The top bar floats and draws the eye, which suits exploring. The sidebar is quiet so the work on the page draws the eye. If the most important thing on the page is a button or a task, lean to the sidebar.
- The sidebar collapses to icons (`data-collapsed` on `bos-app`, toggled by `bos-sidebar-toggle`, remembered per person). Every item has an icon, a plain `<span>` label and a `title`. On phones it opens as a sheet from a menu button in `bos-topbar`.
- One shell per app, never both. A sidebar app has no top bar: the brand block goes at the top of the sidebar (`bos-sidebar-head`) and the user menu, settings and admin at the bottom (`bos-sidebar-footer`). Anything that was in a top bar (brand, demo or role switcher, user, search, Create) moves into the sidebar or into the page's own title block. The only bar above the page is `bos-topbar`, and it shows on phones only, to open the sidebar. A top-bar app has no sidebar.
- Logos: put the logo `<img>` in the brand block as it is; it keeps its shape at 32px tall and up to 180px wide. For a collapsible sidebar, add a square mark too: `img.bos-logo-wide` and `img.bos-logo-mark`, and the mark shows when collapsed.
- Dark mode follows the computer's setting: use the app's theme provider if it has one that does, otherwise load `brandos-theme.js` in `<head>`. A theme switch offers Light, Dark and System.
- Phones get the same design, not a squeezed one: BrandOS tightens spacing below 560px, puts stats two to a row and makes card actions full width. Check every page at 390px wide and fix anything that looks unfinished.
- Both shells share the brand block, the active style, the user menu, page width and spacing. Say in your summary which shell you chose and why, in one sentence.

## Bento pages

Home pages, overviews and dashboards are bento: panels of set sizes in one grid, each answering one question.

| Need | Use |
|---|---|
| The grid | `bos-bento` (12 columns, `--bento-gap`). Panels span `bos-span-3`, `-4`, `-6`, `-8` or `-12`; `bos-tall` for two rows. Spans in each row add up to 12. Tablets show two per row and a lone panel fills its row; phones stack |
| A panel | `section.bos-panel` > `header.bos-panel-head` (`h2.bos-panel-title` + a `bos-link-pill` "View all" with an arrow icon, or a date chip) + content. Long lists go in `bos-panel-scroll`, which scrolls and fades at the bottom; give it `tabindex="0"` and an `aria-label` so it can be scrolled from the keyboard |
| Items inside a panel | `bos-inner` tiles (`--radius-inner`): `bos-event` for things at a time (title, one line, `bos-meta-chips` of `bos-chip-meta` with clock and date icons, `bos-avatars`), `bos-person` in a `bos-people` grid (`bos-person-photo`, name, role, one `bos-chip-meta` such as "5/10 tasks done") |
| Status | `bos-status` with `data-tone` positive, waiting or negative ("In 15 min", "Approved", "Pending") |
| A feature or capability, explained | `bos-feature`: a `bos-feature-stage` preview on top (a small live example, never a stock picture), then `bos-panel-title` and one or two lines |
| One big number | `bos-figure` with `bos-figure-value` (the number, its unit in `<small>`) and a line of context. Optional `bos-icon-badge` in the panel head |
| A chart with several measures | `bos-metric-tabs` (`role="tablist"`, each pill the number and its name) above `bos-figure` and a `bos-chart` |
| Several things running side by side | `bos-bars`: label, then `bos-bar` with the value inside |
| A workflow | `bos-flow` of `bos-flow-node` (`data-state` done or running) joined by `bos-flow-link`; it runs top to bottom on phones |
| News, lessons or anything with a picture | `bos-media`: image, `bos-media-title`, one line |
| A panel that should stand out | `data-glow` on the panel: one soft brand light, at most one per page |
| Ask an assistant on a bento page | A `bos-panel bos-tall` with the greeting, `bos-suggestions` and a `bos-composer` at the bottom |

Rules:
- Type does the hierarchy, not boldness: panel titles big and medium weight (`bos-panel-title`), item names medium (`bos-event-title`, `bos-person-name`, `bos-h3`), detail regular and muted. One family.
- Same padding (`--pad-panel`) and gap in every panel. Inner tiles never have their own shadows heavier than `--shadow-sm` at rest.
- At most one highlighted item per panel (`data-tone="now"` on `bos-event`).
- Facts like times, dates and counts go in `bos-chip-meta` with an icon, not in sentences.
- Every panel has a title. "View all" goes to the full page for that panel.

## Interactive and learning patterns

For apps where people learn, practise, take exams or get graded. The app owns the logic; these classes own the states.

| Need | Use |
|---|---|
| A question with choices (quiz, exam, challenge) | `bos-quiz` with `bos-quiz-head` (question n of total, `bos-timer`), `bos-track` (one segment per question: `data-state` current, correct, incorrect, skipped), `bos-quiz-prompt`, `bos-options` of `label.bos-option` (radio + `bos-option-key`), `bos-feedback`, `bos-quiz-foot` |
| After "Check answer" | `data-locked` on `bos-options`; `data-state` on options: correct (picked and right), incorrect (picked and wrong), missed (right but not picked). `bos-feedback data-state` with an icon, "Correct" or "Not quite", and why |
| Running score | `bos-tally` items with `data-kind` correct, incorrect, streak |
| Progress | `bos-ring` (`--value` 0 to 100, `data-state` pass or fail) in `bos-ring-wrap` with the number inside; `bos-track` for questions; `bos-progress` for a bar |
| Time left | `bos-timer`, `data-state="warning"` in the last minute, `"over"` at zero |
| A number to step | `bos-counter` (minus, `output`, plus; disable at the limits) |
| End of a quiz or exam | `bos-result`: ring, pass or not-yet pill, heading, `bos-tally`, then Try again and the next step |
| Written answer graded by an assistant | `bos-graded` (textarea), `bos-grading` while it works, then `bos-score` and `bos-rubric` items with `data-state` met, partial, missed, each with what to improve |
| A course or module | `bos-module` > `bos-module-head` (title, n of total done, small ring) + `bos-lessons` of `bos-lesson` (`data-state` done, current, todo, locked; `bos-lesson-status`, title, `bos-meta` with type and length) |
| A lesson | `bos-learn`: the lesson (`bos-video`, text) with the module beside it; the module moves below on smaller screens |

Rules:
- Never show right or wrong by colour alone: every outcome has an icon and words. After a wrong answer, show the right one and say why.
- Always show where people are (question 3 of 10, lesson 3 of 5) and how much time is left.
- Nothing moves on by itself. People press Next; a timer running out says so before anything is submitted.
- Locked lessons say what unlocks them.
- Modal or side panel: a modal for a short decision that stops everything (confirm, rename, submit an exam); a side panel (Sheet) when people need the page behind it (a use case's details, notes for a lesson, a row they are editing). Cards for things people compare or pick from.

## Consistency across apps

When several apps carry the same brand, the important things must match exactly and only the page content may differ.

Must match in every app:
- The shell's parts: brand block (logo, name and, unless the app is white-label, a one-line subtitle, always the same size), the active item style (a filled primary pill in both shells), the user menu with settings, admin, theme and sign out, and the page width and spacing. Which shell (top bar or sidebar) depends on what the app is for, and must be the same for apps of the same kind.
- The layout system: page width, margins, the gap above the page title, section and block gaps, card and row padding, corner radii.
- Type: the same classes and sizes for page titles (`bos-h1`), section titles (`bos-h2`), leads and stats. No custom heading sizes.
- Colour: primary only for the main action, the active nav item, focus and the user's own status. Inputs, focus rings and selected states look the same everywhere.
- Buttons, chips, pills, cards, rows and their hover states.
- Spacing: the same gap above the page title and between sections.

- The title block, on every page of every app: the same gap below the nav (`bos-page`), an optional `bos-kicker` (a section name or a date, never the app's name, which is already in the nav), the `bos-h1` title, and one `bos-lead` line. Left-aligned, except on search and assistant pages, where it is centred over the search box or composer.

May differ: what follows the title block (stats, a queue, a search box, a composer, a featured card), what sections follow, and how many columns the content needs. Every difference must come from the page's purpose. If two apps' home pages differ, you should be able to say why in one sentence (for example "Watchtower's home is a work queue, Agent-Factory's is an overview"); if you can't, make them the same. List these reasons in your summary.

Before showing a page, compare it with the same page in the other apps (if there are any) and fix any difference in the must-match list.

## Restructure catalogue

Use these when a page part matches. They are the most common improvements, not a checklist to force.

| You see | Rebuild as |
|---|---|
| Row of links at the top, active one styled by hand | The top bar or the sidebar shell, chosen as in "Choosing the navigation" |
| Custom modal or popup div | Dialog. Destructive confirmation: Alert Dialog. Side panel or filters: Sheet. Mobile bottom panel: Drawer |
| Label and input pairs, error text in red divs | Field with FieldLabel, Input, FieldDescription, FieldError. Every input gets a visible label |
| Long settings page of checkboxes | FieldSet groups with Switch (takes effect now) or Checkbox (saved with a button) |
| Several buttons for "more actions" on a row | One primary action plus a Dropdown Menu on an icon Button |
| Hand-made tabs or segmented buttons | Tabs (switch views) or Toggle Group (set a value) |
| HTML table with sorting or row checkboxes | Data Table pattern: Table with Checkbox and Dropdown Menu |
| Coloured status text or pills | Badge with the matching variant |
| Info, warning or error boxes | Alert (inline) or a Sonner toast (after an action) |
| Loading text or gif | Skeleton for content that is loading, Spinner inside the button that triggered it |
| "No results" text | Empty with a next step |
| Boxes with a title, text and actions | Card (glass variant when it sits on imagery or colour) |
| Search box with an icon | Input Group with the icon as an addon; Command for app-wide search |
| Long list of links or items | Item rows in an Item Group |
| Chat or assistant UI | Message, Bubble, Message Scroller, Input Group composer; Trace for agent steps |

## Design rules

- One primary button per view. Everything else is secondary, outline, ghost or glass.
- Colour budget: about 90% neutrals (the brand's greys and text colours), brand colour for the few things that need attention: the one primary button, the active nav item, the focus ring, and the user's own status (current level, main progress). Progress bars, secondary buttons, links, icons, tags and chips stay neutral. The backdrop and shell are neutral with only faint brand colour. Squint test: on any page the eye should land on one coloured thing first.
- Solid for what matters, glass for the rest. In each section, the single most important thing (the next step, the user's level, a key form) is a solid `bos-surface` with a soft shadow. Secondary items next to it (lists of rows, the nav, floating controls, secondary buttons) are glass and turn solid when hovered if they are clickable. Repeating cards in a grid are outlined `bos-tile`s. Dense app screens with many panels can use the frost tiers instead. Floating menus and dialogs are the most opaque surfaces so text behind never shows through. Text must pass contrast on every surface.
- Choose the top of each page by what it is for (see "Choosing the top of a page"). Do not give every home page the same hero, and do not add stat boxes, a side card or a band just because another page has one.
- Type: one font family. Headings use `--font-heading`, which is the body font at a heavier weight. A brand only gets a separate heading font when its brand.json sets `typography.headings` to `"display"`. Never set font-family by hand.
- Brand colour in small doses beyond the colour budget: one `bos-band` per page for the closing call to action, and charms for badges, avatars and icon frames. No other gradients.
- Hover only on things you can click: buttons, links, nav and menu items, and cards that are links as a whole. Static cards and rows get no hover lift, shadow, colour change or pointer cursor. A card that is clickable as a whole must be a real link or button so it works with the keyboard.
- One spacing scale (4, 8, 12, 16, 24, 32, 48, 64, 96 px) and one shared page header, so every page starts the same way: the same gap above the title, between title and subtitle, and before the first content. No icons in front of page titles, no empty dividers, no nested cards (a card inside a card inside a card).
- One control per job: every tab bar, filter toggle and segmented choice uses the same segmented control, and its selected state is neutral (strong frost, --foreground text). Brand colour is for the main nav and the primary action only.
- Progress bars are a muted neutral (a mid warm grey from the brand's neutrals) on a light track, not black and not brand colour, except the user's one main progress bar.
- More appears only when there are more than six main pages. With six or fewer, show them all in the bar, put settings and admin in the user menu, and leave More out. Never a More with one or two items in it.
- The nav bar has the same padding on both ends, and the nav sits in the true centre of the bar. Don't add margins or padding to the brand, nav or actions to nudge them.
- No serif or display fonts on headings, row titles, labels or accents unless the brand opted in (`typography.headings: "display"`). Weight and size do the work, not a second family.
- Corners: pill radius (`--radius-control`) is for controls only: buttons, inputs, chips, the nav. Big boxes (dialogs, command menus, composers, cards, page headers with a background) use `--radius-card` and never pill, or they draw as ovals. Never change the radius scale (`--radius`, `--radius-xl` and so on) to make buttons round; that rounds every dialog and card too. Put `rounded-full` or `--radius-control` on the button itself. BrandOS also forces dialogs, command menus and popovers back to card and row radii. Anything with a background inside a rounded box gets `border-radius: inherit` or `--radius-inner`, or no background, so square corners never poke out. A composer's focus ring goes on the rounded box, not the textarea.
- Chat: any page with a composer docks it at the bottom of the screen (`bos-composer-dock`, the last thing on the page). It stays in view while the page scrolls and sits at the bottom even when the thread is short. No ancestor may have `overflow: hidden`.
- Assistants: switching who answers never means going back to the home page. Every composer has an assistant picker (`details.bos-menu-wrap.bos-composer-agent`) that keeps what was typed. Conversation pages use `bos-chat`: a rail (`bos-chat-rail`) with the assistants and recent conversations, then `bos-chat-main` with `bos-chat-head`, `bos-thread` and the dock. The rail hides below 1024px, where the picker does the job.
- When you remove a More menu or move nav items, every item must land somewhere: the bar, the user menu, or a page. List where each one went.
- The app bar must never overlap or wrap, at any width and for every role. Brand and actions keep their size, the nav takes what is left. Plan for the longest nav (usually an admin's): at most about 6 to 7 top-level items; mark the rest `data-priority="low"` so they move into a "More" menu, and put account-level things (theme switcher, settings, admin tools) in the user menu rather than the bar. Below 768px the nav collapses into a menu button.
- Check every layout at 1440, 1280, 1024, 768 and 390px wide, logged in as the role with the most items, in light and dark. Nothing may overlap, clip or scroll sideways.
- Motion is small and quick: 120 to 320ms, ease-out, only opacity and transform, no bounce or spin. Use it to show where something came from (menus pop from their trigger, content fades up once when it first appears, pages cross-fade, progress grows in), never as decoration. Entrances play once, not on every re-render or poll. Everything turns off under prefers-reduced-motion.
- Controls have breathing room on both sides: dropdown arrows sit inset from the edge, with padding so text never runs under them; inputs, selects and buttons in the same row share one height.
- Visible labels on every field. Placeholders are examples, not labels.
- Buttons say what happens ("Save changes", "Delete order"), never "Submit" or "OK".
- Error messages say how to fix the problem.
- Ordered things (levels, tiers, stages) use one hue from pale to full: the `--ramp-N` steps, never a rainbow. Always show the name or number next to the colour. In lists and tables, a neutral chip with a `bos-dot-N` is enough; the full ramp colour is for places where the order is the point (the user's own badge, a journey or stepper).
- Status is not a traffic light: done and success use the brand colour at a light tint (`bos-status-done`), info is neutral, and red (`--destructive`) is only for real errors.
- Do not add decoration the original did not have: no gradient text, no icon tiles in front of headings, no numbered section labels. Charms are for things that already had a badge, avatar or icon.
- Text contrast is handled by the theme. Do not put text on colours outside the theme tokens.

## Accessibility that comes built in, and what you still do

- Built in: one visible focus ring, text contrast checked per brand, less motion and less transparency when the person's device asks for it, 44px touch targets, and outcome colours that never carry meaning alone.
- `<html>` needs `class="style-glass"` (the installer adds it). Without it, component states such as a checked box fall back to unstyled.
- You still do: a label for every field (`<label for>` or `aria-label`), a name for every icon-only button, `tabindex="0"` and a label on anything that scrolls on its own, and a different icon for each notice tone so success and error differ by more than colour.
- A title sits 32px above its content inside `bos-page`; sections sit exactly `--section-gap` apart (64px, or 48px on content pages); stats that follow a title or hero sit one block gap (24px) below it. Inside `bos-page`, sections, bands and stats drop their own margins, so never add margins to a section, band or stats block to change this. If a gap looks doubled, look for a hand-set margin.
- A page title says what the page holds. The primary action sits in the page header, once, not in the nav bar as well.

## Framework notes

- **React:** import from the ui folder the installer used (`@/components/ui/button` or a relative path). Base UI uses `render={<a href="..." />}` where Radix uses `asChild`.
- **Vue with PrimeVue (primevue kit):** PrimeVue components are already on brand through `BrandOSPreset`. Keep them and use their props and severities (`severity="secondary"`, `outlined`, `text`) rather than restyling. Restructure with PrimeVue's own pieces (Dialog, Drawer, Menu, Tabs, DataTable, Message, Tag, Skeleton). PrimeVue cards and panels are medium frost and overlays are `--overlay` automatically; use the `bos-*` classes from brandos-ui.css for everything the app builds itself, and `bos-backdrop` on the layout root. Severities are remapped: "success" renders in the brand colour and "info" is neutral, so prefer them over custom colours. Replace hard-coded colours in `<style>` blocks with `var(--primary)`, `var(--muted-foreground)`, `var(--border)` and the other theme variables. Use `brandos/kit/markup` only for a component PrimeVue lacks.
- **Angular, Vue, Svelte, HTML:** copy the component's markup from `brandos/markup/<component>.html` into the template. Keep every class and `data-*` attribute, change only text and bindings. Interactive pieces (open state, keyboard, focus) come from the framework's headless library (Angular CDK or Spartan, Reka UI, Bits UI) or native elements (`<dialog>`, `<details>`, `<select>`). Toggle state with the same `data-*` attributes the markup uses, such as `data-open`, `data-checked` and `data-active`.

## When everything is approved

Run the `brand-audit` skill.
