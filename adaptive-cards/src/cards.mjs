/* BrandOS Adaptive Cards: component and example definitions. Whitelabel: __BRAND__ is replaced with the brand name by build.mjs.
   Every card follows the BrandOS Adaptive Cards pattern: schema 1.5, msteams width Full,
   gradient bar, __BRAND__ header, Markdown body, FactSet, footer, fallbackText and speak. */
export function buildCards() {
  const ASSET = {
    bar: "https://YOUR-CDN/brandos/gradient-bar.png",
    track: "https://YOUR-CDN/brandos/progress-track.png",
    banner: "https://YOUR-CDN/brandos/bg-gradient.png",
    bg: Object.fromEntries(["gradient", "primary", "secondary", "accent", "blend", "mesh", "night"].map((k) => [k, `https://YOUR-CDN/brandos/bg-${k}.png`])),
    logo: "https://YOUR-CDN/brandos/insight-logo-light.png",
    logoDark: "https://YOUR-CDN/brandos/insight-logo-dark.png",
  };

  // ---------- building blocks ----------
  // An Image inside a bleed Container. A Container with a backgroundImage gets padding and renders taller than 6px.
  const bar = () => ({
    type: "Container", bleed: true, spacing: "None",
    items: [{ type: "Image", url: ASSET.bar, size: "Stretch", height: "6px", altText: "" }],
  });
  // Welcome banner: a static brand image, the one place a card can carry exact brand colours at full size.
  const banner = (kind = "gradient") => ({ type: "Container", bleed: true, spacing: "None",
    items: [{ type: "Image", url: ASSET.bg[kind], size: "Stretch", altText: "" }] });
  // Brand surfaces: a Container whose backgroundImage is a deep brand colour. Text on it is always color Light,
  // which Teams draws white in both themes. Every surface is dark enough for white text at 4.5:1.
  const onBand = (t, o = {}) => ({ type: "TextBlock", text: t, wrap: true, color: "Light", ...o });
  const band = (kind, items, o = {}) => ({ type: "Container", spacing: "Large", roundedCorners: true,
    backgroundImage: { url: ASSET.bg[kind], fillMode: "Cover" }, items, ...o });
  const bigNumber = (kind, value, label) => band(kind, [onBand(value, { size: "ExtraLarge", weight: "Bolder" }), onBand(label, { spacing: "None" })]);
  const colourStat = (kind, value, label) => ({ type: "Column", width: "stretch", items: [band(kind, [onBand(value, { size: "ExtraLarge", weight: "Bolder" }), onBand(label, { size: "Small", spacing: "None" })], { spacing: "None" })] });
  // Header that sits on a colour band: white logo tile, Light title and subtitle.
  const bandHeader = (kind, title, subtitle) => ({ type: "Container", bleed: true, spacing: "None",
    backgroundImage: { url: ASSET.bg[kind], fillMode: "Cover" }, items: [
      { type: "ColumnSet", columns: [
        { type: "Column", width: "auto", verticalContentAlignment: "Center", items: [{ type: "Image", url: ASSET.logoDark, altText: "__BRAND__", width: "32px" }] },
        { type: "Column", width: "stretch", verticalContentAlignment: "Center", items: [
          onBand(title, { size: "Large", weight: "Bolder", style: "heading" }), onBand(subtitle, { size: "Small", spacing: "None" }) ] } ] } ] });
  const strip = (url, h) => ({ type: "Image", url, size: "Stretch", height: h, altText: "" });
  // Status words: what state the reply is in, readable at a glance. Colour is never the only signal.
  const STATUS = { ready: ["●", "Good"], working: ["●", "Accent"], needs: ["●", "Warning"], failed: ["●", "Attention"] };
  const statusLine = ([kind, label]) => ({ type: "TextBlock", text: `${STATUS[kind][0]} ${label}`, color: STATUS[kind][1],
    weight: "Bolder", size: "Small", spacing: "Small", wrap: true });
  // Level 1: title (Large, Bolder, heading role). Subtitle (Small, subtle) and status sit under it.
  const header = (title, subtitle, status, flat) => ({
    type: "ColumnSet", spacing: "Medium",
    columns: [
      { type: "Column", width: "auto", verticalContentAlignment: flat ? "Center" : "Top",
        items: [{ type: "Image", url: ASSET.logo, altText: "__BRAND__", width: "32px",
          themedUrls: [{ theme: "Dark", url: ASSET.logoDark }] }] },
      { type: "Column", width: "stretch", verticalContentAlignment: "Center", items: flat ? [
        { type: "TextBlock", text: title, weight: "Bolder", size: "Medium", wrap: true },
        { type: "TextBlock", text: subtitle, isSubtle: true, spacing: "None", wrap: true },
      ] : [
        { type: "TextBlock", text: title, style: "heading", weight: "Bolder", size: "Large", wrap: true },
        { type: "TextBlock", text: subtitle, isSubtle: true, size: "Small", spacing: "None", wrap: true },
        ...(status ? [statusLine(status)] : []),
      ] },
    ],
  });
  const text = (t, o = {}) => ({ type: "TextBlock", text: t, wrap: true, ...o });
  // Level 2: the lead, the one sentence that answers the question. Medium, Bolder, right under the header.
  const lead = (t) => text(t, { size: "Medium", weight: "Bolder", spacing: "Large" });
  // Level 3: section heading. Default size, Bolder, Large space above so sections read as groups.
  const heading = (t) => text(t, { weight: "Bolder", size: "Default", spacing: "Large", style: "heading" });
  const subtle = (t, o = {}) => text(t, { isSubtle: true, size: "Small", ...o });
  const facts = (pairs) => ({ type: "FactSet", spacing: "Large",
    facts: pairs.map(([title, value]) => ({ title, value })) });
  const footer = (t) => text(t, { isSubtle: true, size: "Small", separator: true, spacing: "Large" });
  const table = (head, rows, { numeric = [] } = {}) => ({
    type: "Table", spacing: "Medium", firstRowAsHeader: true, showGridLines: true, gridStyle: "default",
    columns: head.map((_, i) => ({ width: 1, horizontalCellContentAlignment: numeric.includes(i) ? "Right" : "Left" })),
    rows: [head, ...rows].map((r, ri) => ({ type: "TableRow", style: ri === 0 ? "emphasis" : undefined,
      cells: r.map((c) => ({ type: "TableCell", items: [text(String(c), ri === 0 ? { weight: "Bolder" } : {})] })) })),
  });
  const callout = (style, title, body) => ({ type: "Container", style, spacing: "Large", roundedCorners: true,
    items: [text(title, { weight: "Bolder" }), text(body, { spacing: "Small" })] });
  const progress = (label, done, total) => ({ type: "Container", spacing: "Large", items: [
    { type: "ColumnSet", columns: [
      { type: "Column", width: "stretch", items: [text(label)] },
      { type: "Column", width: "auto", items: [text(`${done} of ${total}`, { weight: "Bolder" })] } ] },
    { type: "ColumnSet", spacing: "Small", columns: [
      { type: "Column", width: done, items: [strip(ASSET.bar, "8px")] },
      ...(total - done > 0 ? [{ type: "Column", width: total - done, spacing: "None", items: [strip(ASSET.track, "8px")] }] : []) ] },
  ] });
  const step = (state, label) => {
    const g = { done: ["✓", "Good"], now: ["●", "Accent"], next: ["○", "Default"], fail: ["✕", "Attention"] }[state];
    return { type: "ColumnSet", spacing: "Small", columns: [
      { type: "Column", width: "20px", items: [text(g[0], { color: g[1], weight: "Bolder", isSubtle: state === "next" })] },
      { type: "Column", width: "stretch", items: [text(label, { isSubtle: state === "next", weight: state === "now" ? "Bolder" : "Default" })] } ] };
  };
  const stat = (value, label) => ({ type: "Column", width: "stretch", items: [{ type: "Container", style: "emphasis", roundedCorners: true,
    items: [text(value, { size: "ExtraLarge", weight: "Bolder" }), text(label, { isSubtle: true, spacing: "None", size: "Small" })] }] });
  // actionId identifies the button in every host (Foundry, Copilot Studio). messageBack is Teams only and is ignored elsewhere.
  // Menu actions use messageBack so a click re-enters the same deterministic text route as typing it.
  const act = (title, o = {}) => ({ type: "Action.Submit", title,
    data: { msteams: { type: "messageBack", text: title.toLowerCase(), displayText: title }, actionId: title.toLowerCase().replace(/\s+/g, "_") }, ...o });

  // Plain text helpers for fallbackText and speak
  const plainOf = (body) => body.map(collect).flat().filter(Boolean);
  function collect(el) {
    if (!el) return [];
    if (el.type === "TextBlock") return [el.text];
    if (el.type === "FactSet") return el.facts.map((f) => `${f.title}: ${f.value}`);
    if (el.type === "Table") return el.rows.map((r) => "| " + r.cells.map((c) => c.items.map(collect).flat().join(" ")).join(" | ") + " |");
    if (el.type === "Image") return [];
    const kids = el.items || (el.columns ? el.columns.flatMap((c) => c.items) : []);
    if (el.type && el.type.startsWith("Input.")) return [el.label ? `${el.label}` : ""];
    return kids.map(collect).flat();
  }

  // Full BrandOS shell
  function shell({ title, subtitle, status, lead: ld, body = [], facts: f, foot, actions, flat, hero, onColour }) {
    if (ld) body = [lead(ld), ...body];
    const top = onColour ? [bandHeader(onColour, title, subtitle), ...(status ? [statusLine(status)] : [])]
      : [hero ? banner(hero === true ? "gradient" : hero) : bar(), header(title, subtitle, status, flat)];
    const content = [...top, ...body];
    if (f) content.push(facts(f));
    content.push(footer(foot || "__BRAND__ agent · BrandOS"));
    const lines = [`**${title}**`, subtitle + (status ? ` · ${status[1]}` : ""), ...plainOf(body), ...(f || []).map(([a, b]) => `${a}: ${b}`), foot || ""];
    const card = {
      type: "AdaptiveCard", $schema: "http://adaptivecards.io/schemas/adaptive-card.json", version: "1.5",
      msteams: { width: "Full" },
      fallbackText: lines.filter(Boolean).join("\n\n"),
      speak: [title, subtitle, ...plainOf(body).slice(0, 3)].join(". ").replace(/[*_#|]/g, ""),
      body: content,
    };
    if (actions) card.actions = actions;
    return card;
  }
  // Bare card for a single component preview
  const bare = (body, actions) => {
    const c = { type: "AdaptiveCard", $schema: "http://adaptivecards.io/schemas/adaptive-card.json", version: "1.5",
      msteams: { width: "Full" }, body };
    if (actions) c.actions = actions;
    return c;
  };

  // ---------- components ----------
  const components = [
    { id: "gradient-bar", group: "Brand frame", name: "Gradient bar",
      use: "First element of every card. A 6px stretched image of the brand gradient, __C1__ to __C2__ to __C3__ to __C4__.",
      rule: "Always first, always 6px, bleeds to the card edge. Built as an Image inside a bleed Container: a Container backgroundImage gets padding and draws a 30px block instead of a bar. The only way to bring the brand gradient into Teams, since cards cannot carry hex colours.",
      snippet: bar(), card: bare([bar(), text("Card content starts here.", { spacing: "Medium" })]) },
    { id: "banner", group: "Brand frame", name: "Welcome banner",
      use: "The welcome card only, in place of the gradient bar. A wide image in the brand gradient. The logo stays in the header below it, so it appears once.",
      rule: "An image is the only way to show exact brand colours at size in Teams. Keep it decorative, with no words in it: the title stays real text so it is readable, translatable and announced. 1200 by 240 PNG, under 40 KB, works on light and dark.",
      snippet: banner(), card: bare([banner(), text("Translation agent", { size: "Large", weight: "Bolder", style: "heading", spacing: "Medium" })]) },
    { id: "band", group: "Brand surfaces", name: "Colour band",
      use: "The one number or fact the card is about, on a full brand colour.",
      rule: "A Container with a brand background image and Light text. One band per card. Only deep brand colours, so white text passes 4.5:1. No buttons or inputs on a band.",
      snippet: bigNumber("primary", "$41,250 CAD", "25 Surface Laptop 7 licences"),
      card: bare([bigNumber("gradient", "$11.6M", "Q3 revenue, up 3.8% on Q2"), bigNumber("primary", "$41,250 CAD", "25 Surface Laptop 7 licences"), bigNumber("night", "18 of 30", "Clauses checked")]) },
    { id: "colour-stats", group: "Brand surfaces", name: "Colour stat tiles",
      use: "Two or three headline numbers in a digest, each on its own brand colour.",
      rule: "Colours go primary, secondary, accent in that order, so every digest looks the same. Values ExtraLarge Bolder, labels Small, all Light.",
      snippet: { type: "ColumnSet", columns: [colourStat("primary", "412", "Tickets"), colourStat("secondary", "96%", "Resolved")] },
      card: bare([{ type: "ColumnSet", columns: [colourStat("primary", "412", "Tickets"), colourStat("secondary", "96%", "Resolved"), colourStat("accent", "3.1h", "Median time")] }]) },
    { id: "band-header", group: "Brand surfaces", name: "Header on colour",
      use: "Announcements, digests and other cards that should feel like __BRAND__ from the first glance.",
      rule: "The header sits on a brand surface edge to edge: white logo tile, Light title and subtitle. Replaces the gradient bar and the normal header. The status line goes under it.",
      snippet: bandHeader("blend", "Service desk, week 48", "Ops digest · Nov 23 to 29"),
      card: bare([bandHeader("blend", "Service desk, week 48", "Ops digest · Nov 23 to 29"), text("412 tickets this week.", { spacing: "Medium" })]) },
    { id: "header", group: "Brand frame", name: "Header",
      use: "Under the gradient bar on every card. Logo, title and subtitle.",
      rule: "Title is Large and Bolder with the heading style, so screen readers announce it. Subtitle is Small and subtle. An optional status line sits under them. The logo is 32px, top aligned, and swaps to the dark version with themedUrls. Over the size limit, the logo is dropped first.",
      snippet: header("Translation ready", "Supplier agreement, Groupe Laurent", ["ready", "Ready to download"]),
      card: bare([bar(), header("Translation ready", "Supplier agreement, Groupe Laurent", ["ready", "Ready to download"])]) },
    { id: "footer", group: "Brand frame", name: "Footer",
      use: "Last body element on every card. Source, timestamp or agent name.",
      rule: "Small, subtle, with a separator above. One line. Never holds an action.",
      snippet: footer("Translation agent · Azure AI Translator · Dec 3, 2026 9:10 AM"),
      card: bare([text("Card content."), footer("Translation agent · Azure AI Translator · Dec 3, 2026 9:10 AM")]) },

    { id: "text", group: "Text", name: "Text hierarchy",
      use: "Every piece of copy. Five levels, each a different size or weight, so the eye lands in the right order.",
      rule: "1 Title: Large Bolder. 2 Lead: Medium Bolder. 3 Section heading: Default Bolder with Large space above. 4 Body: Default. 5 Metadata: Small subtle. Never skip a level, never make a section heading bigger than the lead.",
      snippet: [lead("Totals moved by 2.4%."), heading("What changed"), text("The Q3 forecast now includes the Ontario renewals."), subtle("Updated 9:10 AM · 3 sources")],
      card: bare([text("Q3 forecast updated", { size: "Large", weight: "Bolder", style: "heading" }), lead("Totals moved by 2.4%."), heading("What changed"), text("The Q3 forecast now includes the Ontario renewals."), subtle("Updated 9:10 AM · 3 sources")]) },
    { id: "lead", group: "Text", name: "Lead line",
      use: "The answer, in one sentence, right under the header. The thing someone reads if they read nothing else.",
      rule: "Medium and Bolder, one per card, at most about 12 words. Put the number or outcome first. Detail goes in the plain sentence after it.",
      snippet: lead("$11.6M in Q3, up 3.8% on Q2."),
      card: bare([lead("$11.6M in Q3, up 3.8% on Q2."), text("Ontario grew fastest, Alberta dipped slightly.", { spacing: "Small" })]) },
    { id: "status", group: "Text", name: "Status line",
      use: "Under the subtitle, when the reply has a state: ready, in progress, needs you, failed.",
      rule: "A dot and a word, Small and Bolder, in the matching colour name. The word always carries the meaning, so it works without colour.",
      snippet: statusLine(["needs", "Needs your decision"]),
      card: bare([statusLine(["ready", "Ready to download"]), statusLine(["working", "In progress"]), statusLine(["needs", "Needs your decision"]), statusLine(["failed", "Failed"])]) },
    { id: "markdown", group: "Text", name: "Markdown body",
      use: "Agent answers written in Markdown. Converted on the way in.",
      rule: "Paragraphs become TextBlocks, # headings become Bolder text, lists stay as Markdown lists, pipe tables become a native Table. Links stay inline.",
      snippet: [heading("Next steps"), text("- Confirm the renewal list with Finance\n- Rerun the forecast on Friday\n- Share the [report](https://example.com/report)")],
      card: bare([heading("Next steps"), text("- Confirm the renewal list with Finance\n- Rerun the forecast on Friday\n- Share the [report](https://example.com/report)")]) },
    { id: "colours", group: "Text", name: "Semantic colour",
      use: "Status words only: done, in progress, warning, failed.",
      rule: "Teams decides what each colour name looks like. Use Accent for the current or active item, Good for done, Warning for needs attention, Attention for failed. Never colour plain body copy.",
      snippet: [text("Accent · in progress", { color: "Accent", weight: "Bolder" }), text("Good · done", { color: "Good", weight: "Bolder" })],
      card: bare([text("Accent · in progress", { color: "Accent", weight: "Bolder" }), text("Good · done", { color: "Good", weight: "Bolder", spacing: "Small" }), text("Warning · needs attention", { color: "Warning", weight: "Bolder", spacing: "Small" }), text("Attention · failed", { color: "Attention", weight: "Bolder", spacing: "Small" }), text("Default · everything else", { spacing: "Small" })]) },

    { id: "factset", group: "Data", name: "FactSet",
      use: "Three to six key facts about the reply: language pair, report name, data date, owner.",
      rule: "Labels are short nouns. Values are the data. Sits after the main body, before the footer. Never more than six facts; use a Table instead.",
      snippet: facts([["Language pair", "French → English"], ["Words", "1,284"], ["Glossary", "__BRAND__ legal v4"]]),
      card: bare([facts([["Language pair", "French → English"], ["Words", "1,284"], ["Glossary", "__BRAND__ legal v4"]])]) },
    { id: "table", group: "Data", name: "Table",
      use: "Any pipe table in the Markdown, and any data with rows and columns.",
      rule: "Header row is emphasis with Bolder text. Numbers are right aligned. Five rows at most in a card; link to the full report for more.",
      snippet: table(["Region", "Revenue", "Change"], [["Ontario", "$4.2M", "+6%"], ["Quebec", "$2.9M", "+2%"]], { numeric: [1, 2] }),
      card: bare([table(["Region", "Revenue", "Change"], [["Ontario", "$4.2M", "+6%"], ["Quebec", "$2.9M", "+2%"], ["Alberta", "$1.8M", "−1%"]], { numeric: [1, 2] })]) },
    { id: "stats", group: "Data", name: "Stat tiles",
      use: "Two to four headline numbers at the top of a summary.",
      rule: "Each tile is an emphasis container with an ExtraLarge Bolder value and a subtle label. Same width, same order every time.",
      snippet: { type: "ColumnSet", columns: [stat("412", "Tickets"), stat("96%", "Resolved")] },
      card: bare([{ type: "ColumnSet", columns: [stat("412", "Tickets"), stat("96%", "Resolved"), stat("3.1h", "Median time")] }]) },
    { id: "progress", group: "Data", name: "Progress bar",
      use: "Long running work with a known number of steps.",
      rule: "Built from two columns, the brand gradient image for done and a neutral track image for remaining, so it works in schema 1.5 and in every host. The count always shows as text. The agent sends an updated card as progress changes.",
      snippet: progress("Translating pages", 3, 5), card: bare([progress("Translating pages", 3, 5)]) },
    { id: "steps", group: "Data", name: "Step list",
      use: "Showing what the agent has done and what is next.",
      rule: "Done is a Good tick, current is an Accent dot in Bolder, upcoming is subtle, failed is an Attention cross. One current step at a time.",
      snippet: [step("done", "Read the contract"), step("now", "Check the clauses")],
      card: bare([step("done", "Read the contract"), step("done", "Find the liability clauses"), step("now", "Check them against the playbook"), step("next", "Write the summary")]) },

    { id: "callouts", group: "Layout", name: "Callout containers",
      use: "One thing in the card that must not be missed.",
      rule: "One callout per card. Emphasis for a note, Good for a success, Warning for a risk, Attention for an error. Rounded corners. A title line and one sentence.",
      snippet: callout("warning", "Two clauses need review", "Sections 4.2 and 9.1 differ from the playbook."),
      card: bare([callout("emphasis", "Note", "Figures are in CAD and exclude tax."), callout("good", "Sent", "The report went to 12 people."), callout("warning", "Two clauses need review", "Sections 4.2 and 9.1 differ from the playbook."), callout("attention", "Could not open the file", "The PDF is password protected. Send an unlocked copy.")]) },
    { id: "expand", group: "Layout", name: "Show details",
      use: "Supporting detail that most people will skip.",
      rule: "Hidden by default behind a Show details action (Action.ToggleVisibility). Use it rather than making the card long.",
      snippet: { type: "Container", id: "details", isVisible: false, items: [text("Model: Azure AI Translator · Glossary v4 · 2.1 s")] },
      card: bare([text("Translated 1,284 words."), { type: "Container", id: "details", isVisible: false, spacing: "Small", items: [subtle("Model: Azure AI Translator · Glossary: __BRAND__ legal v4 · Took 2.1 s")] }],
        [{ type: "Action.ToggleVisibility", title: "Show details", targetElements: ["details"] }]) },

    { id: "buttons", group: "Actions", name: "Buttons",
      use: "What the person can do next.",
      rule: "Three buttons at most. One positive button, the main action, first. Destructive only for something that deletes or rejects. Labels are verbs: Download, Approve, Try again.",
      snippet: [act("Download", { style: "positive" }), act("Translate another"), act("Delete", { style: "destructive" })],
      card: bare([text("Choose what to do with the translation.")], [act("Download", { style: "positive" }), act("Translate another"), act("Delete", { style: "destructive" })]) },
    { id: "link", group: "Actions", name: "Open link",
      use: "Sending the person to the full report, the source or a SharePoint page.",
      rule: "Action.OpenUrl with the destination in the label: Open report, View in SharePoint. Never a bare URL in the body.",
      snippet: { type: "Action.OpenUrl", title: "Open report", url: "https://example.com/report" },
      card: bare([text("The full report has 48 rows.")], [{ type: "Action.OpenUrl", title: "Open report", url: "https://example.com/report" }]) },
    { id: "showcard", group: "Actions", name: "Inline form",
      use: "An optional follow up, such as a comment, that should not crowd the card.",
      rule: "Action.ShowCard opens a small form under the buttons. The form has one submit button.",
      snippet: { type: "Action.ShowCard", title: "Add a comment", card: { type: "AdaptiveCard", body: [{ type: "Input.Text", id: "comment", label: "Comment", isMultiline: true }], actions: [act("Send", { style: "positive" })] } },
      card: bare([text("Approve the Q3 forecast?")], [act("Approve", { style: "positive" }), { type: "Action.ShowCard", title: "Add a comment", card: { type: "AdaptiveCard", body: [{ type: "Input.Text", id: "comment", label: "Comment", isMultiline: true, placeholder: "What should change?" }], actions: [act("Send", { style: "positive" })] } }]) },

    { id: "inputs", group: "Input", name: "Text and date fields",
      use: "Asking for a value the agent cannot find itself.",
      rule: "Every field has a label. Required fields set isRequired and an errorMessage that says how to fix it. Placeholders give an example, never the label.",
      snippet: { type: "Input.Text", id: "project", label: "Project code", isRequired: true, errorMessage: "Enter the project code, for example ATL-104.", placeholder: "ATL-104" },
      card: bare([{ type: "Input.Text", id: "project", label: "Project code", isRequired: true, errorMessage: "Enter the project code, for example ATL-104.", placeholder: "ATL-104" }, { type: "Input.Date", id: "due", label: "Due date" }], [act("Continue", { style: "positive" })]) },
    { id: "choices", group: "Input", name: "Choices",
      use: "Picking one or more options.",
      rule: "Expanded radio buttons for five options or fewer, compact dropdown for more. A toggle for one yes or no.",
      snippet: { type: "Input.ChoiceSet", id: "tone", label: "Tone", style: "expanded", value: "formal", choices: [{ title: "Formal", value: "formal" }, { title: "Neutral", value: "neutral" }] },
      card: bare([{ type: "Input.ChoiceSet", id: "tone", label: "Tone", style: "expanded", value: "formal", choices: [{ title: "Formal", value: "formal" }, { title: "Neutral", value: "neutral" }, { title: "Casual", value: "casual" }] }, { type: "Input.ChoiceSet", id: "lang", label: "Target language", value: "en", choices: [{ title: "English", value: "en" }, { title: "French", value: "fr" }, { title: "Spanish", value: "es" }] }, { type: "Input.Toggle", id: "glossary", title: "Use the __BRAND__ legal glossary", value: "true" }], [act("Translate", { style: "positive" })]) },
  ];

  // ---------- host support ----------
  // foundry: Foundry agent through an Activity host. studio: Copilot Studio agent. plugin: declarative agent API plugin response in Microsoft 365 Copilot.
  const NOT_PLUGIN = { plugin: ["no", "Plugin responses document only Action.OpenUrl. Use a Copilot Studio or Foundry agent, or a dialog."] };
  const COLS = { plugin: ["avoid", "Microsoft asks plugin cards to avoid multicolumn layouts."] };
  const HOSTS = {
    stats: COLS, progress: COLS, steps: COLS,
    expand: { plugin: ["unknown", "Not documented for plugin responses. Test before using."] },
    buttons: NOT_PLUGIN, showcard: NOT_PLUGIN, inputs: NOT_PLUGIN, choices: NOT_PLUGIN,
    banner: { plugin: ["yes", "The image domain must be in validDomains."] },
  };
  const GROUPS = ["Brand frame", "Brand surfaces", "Text", "Data", "Layout", "Actions", "Input"];
  components.sort((a, b) => GROUPS.indexOf(a.group) - GROUPS.indexOf(b.group));
  components.forEach((x) => (x.hosts = HOSTS[x.id] || {}));

  // ---------- examples ----------
  const examples = [
    { id: "greeting", name: "Welcome", note: "Sent once, from the member-added conversationUpdate. Typing \"menu\" reopens it. Every button is a real capability.",
      card: shell({ title: "Translation agent", subtitle: "__BRAND__ · Legal and contracts", hero: true,
        lead: "Hi Renee. Send me a contract or policy to translate.",
        body: [text("I work between English, French and Spanish, using the __BRAND__ legal glossary. Or start with one of these.", { spacing: "Small" })],
        foot: "Translation agent · Files stay in your OneDrive",
        actions: [act("Translate a file", { style: "positive" }), act("Paste text"), act("What can you do?")] }) },
    { id: "translation", name: "Translation result", note: "A finished task with key facts and the file to download.",
      card: shell({ title: "Translation ready", subtitle: "Supplier agreement, Groupe Laurent",
        status: ["ready", "Ready to download"], lead: "Translated 4,812 words, French to English.",
        body: [text("Two terms had no glossary match, so I kept the original in brackets.", { spacing: "Small" }), callout("warning", "Check two terms", "**force majeure** in 9.1 and **clause pénale** in 12.3.")],
        facts: [["Language pair", "French → English"], ["Words", "4,812"], ["Glossary", "__BRAND__ legal v4"], ["File", "Supplier-agreement-EN.docx"]],
        foot: "Translation agent · Dec 3, 2026 9:10 AM",
        actions: [act("Download", { style: "positive" }), act("Translate another")] }) },
    { id: "report", name: "Report delivery", note: "The headline number on a gradient band, then a short Table and a link to the full report.",
      card: shell({ title: "Q3 revenue by region", subtitle: "Finance reporting agent",
        status: ["ready", "Data as of Sep 30"],
        body: [bigNumber("gradient", "$11.6M", "Q3 revenue, up 3.8% on Q2"), text("Ontario grew fastest, Alberta dipped slightly.", { spacing: "Medium" }), heading("By region"), table(["Region", "Revenue", "vs Q2"], [["Ontario", "$4.2M", "+6.1%"], ["Quebec", "$2.9M", "+2.4%"], ["Alberta", "$1.8M", "−0.7%"], ["BC", "$2.7M", "+4.0%"]], { numeric: [1, 2] })],
        facts: [["Report", "Regional revenue"], ["Data date", "Sep 30, 2026"], ["Source", "Dynamics 365 Finance"]],
        foot: "Finance reporting agent · Refreshed 8:00 AM",
        actions: [{ type: "Action.OpenUrl", title: "Open report", url: "https://example.com/report", style: "positive" }, act("Break down by product")] }) },
    { id: "status", name: "Status update", note: "Long running task. The agent replaces this card as each step finishes.",
      card: shell({ title: "Reviewing contract", subtitle: "Contract review agent",
        status: ["working", "In progress"], lead: "Checking clauses against the playbook.",
        body: [progress("Clauses checked", 18, 30), step("done", "Read the contract, 42 pages"), step("done", "Found 30 clauses to check"), step("now", "Checking them against the playbook"), step("next", "Write the summary")],
        foot: "Contract review agent · About 2 minutes left",
        actions: [act("Cancel")] }) },
    { id: "error", name: "Error", note: "What went wrong, how to fix it, and one way forward.",
      card: shell({ title: "Couldn't open the file", subtitle: "Translation agent",
        status: ["failed", "Failed"], lead: "The PDF is password protected.",
        body: [text("I can't read a locked file.", { spacing: "Small" }), callout("emphasis", "How to fix it", "Remove the password or send a Word copy, then select Try again.")],
        facts: [["File", "Policy-2026-FR.pdf"], ["Size", "2.4 MB"]],
        foot: "Translation agent · Error code PDF_LOCKED",
        actions: [act("Try again", { style: "positive" }), act("Paste text instead")] }) },
    { id: "approval", name: "Approval request", note: "A decision with the facts beside it. Approve is positive, Reject is destructive.",
      card: shell({ title: "Approve purchase request", subtitle: "Procurement agent · PR-20931",
        status: ["needs", "Needs your decision"],
        body: [bigNumber("primary", "$41,250 CAD", "25 Surface Laptop 7 licences"), text("Marco Lee is asking for the Calgary onboarding cohort. It is within the team budget.", { spacing: "Medium" })],
        facts: [["Requested by", "Marco Lee"], ["Amount", "$41,250 CAD"], ["Budget left after", "$18,900 CAD"], ["Needed by", "Jan 12, 2027"]],
        foot: "Procurement agent · Waiting on you since 8:42 AM",
        actions: [act("Approve", { style: "positive" }), act("Reject", { style: "destructive" }), { type: "Action.ShowCard", title: "Ask a question", card: { type: "AdaptiveCard", body: [{ type: "Input.Text", id: "q", label: "Question for Marco", isMultiline: true }], actions: [act("Send", { style: "positive" })] } }] }) },
    { id: "answer", name: "Answer with sources", note: "A knowledge answer: Markdown headings and lists, then numbered sources.",
      card: shell({ title: "Travel policy: client dinners", subtitle: "HR policy agent",
        lead: "Up to $95 per person, including tax and tip.",
        body: [text("This applies when a client attends the dinner.", { spacing: "Small" }), heading("What you need"), text("1. The itemized receipt\n2. The names of everyone who attended\n3. The client and project code"), heading("Sources"), subtle("1. [Travel and expense policy, section 4.3](https://example.com/policy)  \n2. [Expense FAQ, updated Nov 2026](https://example.com/faq)")],
        foot: "HR policy agent · Answers come from __BRAND__ policy pages only",
        actions: [act("Start an expense", { style: "positive" }), act("Ask a follow up")] }) },
    { id: "summary", name: "Weekly summary", note: "Header on colour and colour stat tiles, then the detail. Good for scheduled digests.",
      card: shell({ title: "Service desk, week 48", subtitle: "Ops digest · Nov 23 to 29", onColour: "blend",
        body: [{ type: "ColumnSet", spacing: "Large", columns: [colourStat("primary", "412", "Tickets"), colourStat("secondary", "96%", "Resolved"), colourStat("accent", "3.1h", "Median time")] }, heading("Most common"), table(["Category", "Tickets"], [["Password reset", "118"], ["VPN access", "64"], ["Teams audio", "41"]], { numeric: [1] })],
        facts: [["Data date", "Nov 29, 2026"], ["Source", "ServiceNow"]],
        foot: "Ops digest · Every Monday 8:00 AM",
        actions: [{ type: "Action.OpenUrl", title: "Open dashboard", url: "https://example.com/dash", style: "positive" }] }) },
    { id: "form", name: "Missing details", note: "The agent needs input before it can continue. Labels, a required field and choices.",
      card: shell({ title: "A few details first", subtitle: "Statement of work agent",
        status: ["needs", "Waiting on you"],
        body: [text("I need these before I draft the SOW for Northwind.", { spacing: "Large" }), { type: "Input.Text", id: "code", label: "Project code", isRequired: true, errorMessage: "Enter the project code, for example ATL-104.", placeholder: "ATL-104" }, { type: "Input.ChoiceSet", id: "type", label: "Engagement type", style: "expanded", value: "fixed", choices: [{ title: "Fixed fee", value: "fixed" }, { title: "Time and materials", value: "tm" }] }, { type: "Input.Date", id: "start", label: "Start date" }],
        foot: "Statement of work agent · Draft goes to your OneDrive",
        actions: [act("Draft the SOW", { style: "positive" })] }) },
    { id: "feedback", name: "Feedback", note: "After a task. Short, optional, one submit.",
      card: shell({ title: "How did that go?", subtitle: "Translation agent",
        body: [{ type: "Input.ChoiceSet", id: "rating", label: "Was the translation usable?", style: "expanded", choices: [{ title: "Yes, as is", value: "yes" }, { title: "Yes, with edits", value: "edits" }, { title: "No", value: "no" }] }, { type: "Input.Text", id: "notes", label: "Anything to fix next time?", isMultiline: true, placeholder: "Optional" }],
        foot: "Translation agent · Feedback goes to the AI COE",
        actions: [act("Send feedback", { style: "positive" })] }) },
    { id: "handoff", name: "Handoff to a person", note: "When the agent can't finish. Says who takes over and what they already know.",
      card: shell({ title: "Passing this to Legal", subtitle: "Contract review agent",
        status: ["working", "With Legal"], lead: "Priya Shah in Legal Ops will take it from here.",
        body: [text("Clause 9.1 changes the liability cap, which needs a lawyer's sign off. I sent her the contract and my notes. She usually replies within one business day.", { spacing: "Small" })],
        facts: [["Case", "LEG-4471"], ["Assigned to", "Priya Shah, Legal Ops"]],
        foot: "Contract review agent · Handed off 9:12 AM",
        actions: [act("Open the case", { style: "positive" })] }) },
  ];

  const reportArgs = (flat) => flat ? {
      title: "Q3 revenue by region", subtitle: "Finance reporting agent", flat: true,
      body: [{ type: "TextBlock", wrap: true, text: "Revenue was **$11.6M**, up 3.8% on Q2. Ontario grew fastest." }, table(["Region", "Revenue", "vs Q2"], [["Ontario", "$4.2M", "+6.1%"], ["Quebec", "$2.9M", "+2.4%"], ["Alberta", "$1.8M", "−0.7%"]], { numeric: [1, 2] })] }
    : { title: "Q3 revenue by region", subtitle: "Finance reporting agent", status: ["ready", "Data as of Sep 30"], lead: "$11.6M in Q3, up 3.8% on Q2.",
      body: [text("Ontario grew fastest, Alberta dipped slightly.", { spacing: "Small" }), heading("By region"), table(["Region", "Revenue", "vs Q2"], [["Ontario", "$4.2M", "+6.1%"], ["Quebec", "$2.9M", "+2.4%"], ["Alberta", "$1.8M", "−0.7%"]], { numeric: [1, 2] })] };
  const compare = {
    before: shell({ ...reportArgs(true), facts: [["Report", "Regional revenue"], ["Data date", "Sep 30, 2026"]], foot: "Finance reporting agent · Refreshed 8:00 AM" }),
    after: shell({ ...reportArgs(false), facts: [["Report", "Regional revenue"], ["Data date", "Sep 30, 2026"]], foot: "Finance reporting agent · Refreshed 8:00 AM" }),
  };
  const EX_HOSTS = { greeting: NOT_PLUGIN, translation: {}, status: { plugin: ["no", "Plugin responses aren't updated as work progresses."] },
    error: {}, approval: NOT_PLUGIN, answer: {}, summary: COLS, form: NOT_PLUGIN, feedback: NOT_PLUGIN, handoff: {}, report: {} };
  examples.forEach((x) => (x.hosts = EX_HOSTS[x.id] || {}));
  ["greeting","translation","error","answer","handoff"].forEach(id => { const x = examples.find(e => e.id === id); if (x && x.card.actions) x.hosts = { plugin: ["adapt", "In a plugin, keep only Action.OpenUrl buttons."] , ...x.hosts }; });

  // Declarative agent (API plugin) version: one column, data-bound template, Action.OpenUrl only.
  const pluginTemplate = {
    type: "AdaptiveCard", $schema: "http://adaptivecards.io/schemas/adaptive-card.json", version: "1.5",
    body: [
      { type: "Container", bleed: true, spacing: "None", items: [{ type: "Image", url: ASSET.bar, size: "Stretch", height: "6px", altText: "" }] },
      { type: "ColumnSet", spacing: "Medium", columns: [
        { type: "Column", width: "auto", items: [{ type: "Image", url: ASSET.logo, altText: "__BRAND__", width: "32px", themedUrls: [{ theme: "Dark", url: ASSET.logoDark }] }] },
        { type: "Column", width: "stretch", items: [
          { type: "TextBlock", text: "${reportName}", style: "heading", weight: "Bolder", size: "Large", wrap: true },
          { type: "TextBlock", text: "Finance reporting agent", isSubtle: true, size: "Small", spacing: "None", wrap: true },
          { type: "TextBlock", text: "● Data as of ${dataDate}", color: "Good", weight: "Bolder", size: "Small", spacing: "Small", wrap: true } ] } ] },
      { type: "TextBlock", text: "${formatNumber(total, 1)}M in ${period}, ${change} on the last quarter.", size: "Medium", weight: "Bolder", spacing: "Large", wrap: true },
      { type: "TextBlock", text: "By region", weight: "Bolder", size: "Default", style: "heading", spacing: "Large", wrap: true },
      { type: "FactSet", spacing: "Small", facts: [{ $data: "${regions}", title: "${name}", value: "${revenue} (${change})" }] },
      { type: "TextBlock", text: "Source: ${source}", isSubtle: true, size: "Small", separator: true, spacing: "Large", wrap: true },
    ],
    actions: [{ type: "Action.OpenUrl", title: "Open report", url: "${reportUrl}" }],
  };
  const pluginSample = { reportName: "Q3 revenue by region", dataDate: "Sep 30", total: 11.6, period: "Q3", change: "up 3.8%",
    regions: [{ name: "Ontario", revenue: "$4.2M", change: "+6.1%" }, { name: "Quebec", revenue: "$2.9M", change: "+2.4%" }, { name: "Alberta", revenue: "$1.8M", change: "−0.7%" }],
    source: "Dynamics 365 Finance", reportUrl: "https://example.com/report" };
  // Filled version for the preview
  const pluginCard = JSON.parse(JSON.stringify(pluginTemplate));
  pluginCard.body[1].columns[1].items[0].text = pluginSample.reportName;
  pluginCard.body[1].columns[1].items[2].text = "● Data as of Sep 30";
  pluginCard.body[2].text = "$11.6M in Q3, up 3.8% on the last quarter.";
  pluginCard.body[4].facts = pluginSample.regions.map((r) => ({ title: r.name, value: `${r.revenue} (${r.change})` }));
  pluginCard.body[5].text = "Source: Dynamics 365 Finance";
  pluginCard.actions[0].url = pluginSample.reportUrl;
  pluginCard.fallbackText = "Q3 revenue by region. $11.6M in Q3, up 3.8% on the last quarter.";
  examples.push({ id: "plugin-report", name: "Report, as a Copilot plugin template", note: "The same report for a declarative agent. One column, data bound with ${} expressions, Open report as the only button. Lives in response_semantics.static_template.",
    card: pluginCard, template: pluginTemplate, sample: pluginSample,
    hosts: { foundry: ["yes", ""], studio: ["yes", ""], plugin: ["yes", "Built for this host."] } });

  const welcomeArgs = { title: "Translation agent", subtitle: "__BRAND__ · Legal and contracts",
    lead: "Hi Renee. Send me a contract or policy to translate.",
    body: [text("I work between English, French and Spanish, using the __BRAND__ legal glossary.", { spacing: "Small" })],
    foot: "Translation agent · Files stay in your OneDrive",
    actions: [act("Translate a file", { style: "positive" }), act("Paste text"), act("What can you do?")] };
  const backgrounds = [
    ["gradient", "Gradient", "The full brand gradient. The default for welcome cards."],
    ["primary", "Primary glow", "The deep primary colour with a glow of the secondary. Calm, good for HR, legal and policy agents."],
    ["secondary", "Secondary", "The brightest option. For launches and announcements."],
    ["accent", "Accent", "Led by the accent colour. Suits data, finance and reporting agents."],
    ["blend", "Blend", "Primary into accent, without the secondary. Quieter than the full gradient."],
    ["mesh", "Mesh", "Soft blended colour fields. The most decorative option."],
    ["night", "Night", "Near black with brand light. Reads as premium and sits well in dark mode."],
  ].map(([k, name, note]) => ({ id: "bg-" + k, name, note, file: `bg-${k}.png`, card: shell({ ...welcomeArgs, hero: k }) }));
  backgrounds.push({ id: "bg-onheader", name: "Title on colour", note: "The header itself sits on the surface. The boldest version; best for digests and announcements.", file: "bg-mesh.png",
    card: shell({ ...welcomeArgs, onColour: "mesh" }) });

  return { ASSET, components, examples, compare, backgrounds };
}
