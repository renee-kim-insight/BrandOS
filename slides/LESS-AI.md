---
name: less-ai
description: Find and fix the design tells that make an app page, slide deck, Word document or Adaptive Card look AI-made, offering three fixes per tell for a person to choose from. Use when someone says "make it look less AI", "less generic", "less like AI slop", "less templated", or asks for a design critique of BrandOS output.
---

# Less AI

Goal: the output reads as designed by a person for this brand, not generated. Based on the Impeccable slop catalogue (impeccable.style/slop) and BrandOS's own review of its 2.0 examples.

The same file sits in every BrandOS folder (`apps/skills/less-ai/SKILL.md`, `slides/LESS-AI.md`, `docs/LESS-AI.md`, `adaptive-cards/LESS-AI.md`). Keep them identical.

## How to run it

1. **Find.** Go through the output (screenshot it if you can) and list every tell below that you see, even slightly. Mark each one *clear* or *slight*.
2. **Offer.** For each tell, give the person the three options listed, by name, with one line on what changes. Say which one you would pick for this output and why, in one sentence. Fixes are named with Impeccable's commands so people learn the vocabulary: **distill** (remove), **quieter** (tone down), **bolder** (make it count), **layout** (restructure), **typeset** (fix the type), **colorize** (let brand colour do the work), **clarify** (say it plainly), **harden** (fix the bug).
3. **Wait.** Let the person choose per tell. Do not apply fixes they did not choose. If they say "your picks" or "just do it", apply your recommendations and list what you chose.
4. **Apply** through the brand and the components, never by hand-styling: theme tokens in apps, `brand.json` and the library options in docs and slides, card templates in Adaptive Cards. Then check the result again for new tells.

Things that always hold, whatever is picked: one font family (sans), no small all-caps labels above titles, numbers in their own boxes (never a stat strip divided by hairlines), no em dashes in copy, brand colours only. The brand aura stays: the soft glow of brand colour behind the page (`bos-backdrop` in apps, `aura` and `glow` backgrounds in slides) is part of the BrandOS look, not a tell, so never offer to remove it. Fix how glows are used, not whether there is one.

## Tells and fixes

### Type and copy

**T1. Oversized hero with crushed tracking** (Oversized hero headline, Crushed letter spacing). A headline far over 60px with tight negative letter spacing.
- **distill**: one colour, about 48px, normal tracking, a sentence that says what the product is.
- **layout**: short headline on one side, a live working component on the other, so the page shows the product.
- **typeset**: smaller headline with proof right under it (for BrandOS: the same button in three brands).

**T2. Two tone or gradient headline** (Gradient text, Forced contrast). The headline changes colour partway, or is a gradient. Fix with T1, and keep every heading one colour.

**T3. Slogan cadence** (Forced contrast, Generic marketing claims). "Not X. Y." two-beat lines, "Nothing bounces, nothing performs", "entirely yours", "just work".
- **clarify**: state the fact plainly ("Three files, each with one job").
- **layout**: show it instead (a small diagram of how the parts connect).
- **typeset**: definition rows, term on the left and a plain explanation on the right.

**T4. Small label above a heading** (Label above a heading, Badge above the main headline). Kickers and eyebrows such as "Proposal", "THE STANDARD", "Option A", "Now", "USE FOR".
- **distill**: move the information into the metadata line under the title ("Proposal · Platform team · December 2026").
- **quieter**: remove it; the title and first line already say what it is.
- **layout**: put it in the page header or running header, away from the title, like a letterhead. For field labels inside a card, use inline bold sentence case ("**Use for:** ...") or label and value rows.

**T5. Numbered labels** (Tiny numbered section labels). 01 / 02 / 03, or numbered circles, where order does not matter.
- **clarify**: make the finding itself the big text.
- **layout**: each point in its own box, with a short real quote or example.
- **typeset**: one lead point set large, the others smaller under it. Where order does matter (levels, steps), show the order directly: a stacked type sample biggest to smallest, an annotated example, or a simple table.

### Surfaces and colour

**S1. Off-brand or stacked glows** (Radial-gradient halo, Soft spotlight). The tell is not the aura itself. It is glow that is not the brand's: stock lilac, cyan or pink blobs, heavy blur pools behind every section, a glow behind a glow, or a neon shadow on buttons and text. Keep the brand aura and pick how it should sit:
- **colorize**: one aura from the brand's own colours only, through the theme (`bos-backdrop`, which reads `--backdrop-1..3` and `--primary`). Remove any hand-written gradients beside it.
- **quieter**: the default edge glow at the top of the page, lower strength (`--aura-strength`) so muted text over it still passes 4.5:1. No extra glows lower down.
- **layout**: `data-aura="soft"` pools in the corners, with the extra `bos-aura` glow only on long pages, and no glow on buttons, text or cards.

**S2. Ghost cards, nested cards, extreme radius** (Hairline border with wide shadow, Nested cards, Extreme border-radius). Cards with a hairline and a wide soft shadow at 24px+ radius, inside another rounded panel.
- **distill**: no outer panel; cards at 16px radius with a border and no shadow.
- **quieter**: short tight shadow and no border.
- **layout**: one surface split by dividers into columns; no cards inside cards. Every card in a set has a title.

**S3. Decoration on decoration** (Accent stripe plus wash). Aura, gradient bar, glow card, gradient band and charms all on one view. The aura always stays; cap the rest at one more device per view.
- **quieter**: aura plus the gradient bar; nothing else decorative.
- **colorize**: aura only, a little stronger; drop the bar.
- **distill**: aura plus a thin rule above the footer; logo top left.

**S4. Side-tab accent border** (Side-tab accent border). A thick coloured bar down one side of a callout.
- **distill**: full tinted box, no bar, matching the other callouts.
- **quieter**: hairline border all the way round, no fill.
- **typeset**: drop the box; the takeaways become the opening paragraph, slightly larger, key numbers in bold.

**S5. Cream or beige page** (Cream / beige palette). A warm off-white ground picked by reflex. Use white or the brand's own neutral (Clarity for Insight). Combine with the T4 fix where it appears.

**S6. Big number with nothing behind it** (Hero metric layout). A giant figure that is the whole slide, often with an extra glow or neon shadow on the number. Keep the brand glow background; fix what the number says.
- **quieter**: keep the number on the glow, remove any shadow or glow on the text itself.
- **colorize**: number on the aura slide in the primary colour, with before and after bars so the change is visible.
- **layout**: number on one side, a small chart of the trend on the other, on the glow.

### Layout

**L1. Identical card grid** (Identical card grids). Equal tiles in a grid, often with a hole in the last row.
- **distill**: a plain list, bold lead then one sentence each.
- **layout**: group into a few themes, one box each, so counts stop mattering.
- **clarify**: do and don't pairs in a small table.

**L2. Icon tile above every heading or stat** (Icon tile stacked above heading).
- **distill**: number then label, nothing above.
- **colorize**: colour each number in a brand colour, in order (primary, secondary, accent).
- **layout**: one lead number large, the others smaller beside it, so the slide has a point.

**L3. Hairline columns / stat strip.** Three columns with a rule above each title. Fix with L1 or put each item in its own box.

**L4. Stock dark closing band** (Generic marketing claims). A near-black band with a short slogan and a button.
- **layout**: make it a working demo (for BrandOS: a brand switcher restyling a sample card).
- **quieter**: light band, normal tracking, plain heading and one button.
- **distill**: drop it; end with the footer and put the link where it already lives.

**L5. Equal options with letter labels.** "Option A, B, C" over identical boxes.
- **distill**: the option names as titles only.
- **clarify**: keep only the comparison table.
- **bolder**: the recommended option gets the filled box; the others stay plain.

**L6. Redundant "current" marker.** A label on an item already shown as current.
- **distill**: remove it.
- **clarify**: put "Now" on the timeline itself.
- **layout**: a today line across the timeline.

**L7. Every section the same shape.** Title on the left and content on the right, section after section (or every section centred).
- **layout**: give each section the shape its content needs: full width under the title, a title row with controls on the right, a bento of unequal cards, a narrow centred column. No two sections in a row share a layout.
- **distill**: keep the split only where two things truly sit side by side, such as a hero beside a working example.
- **bolder**: make one section the clear centrepiece (full width, the product in use) and let the others be quieter.

### Imagery and quality

**Q1. Placeholder image** (Broken or placeholder image). A grey box labelled Photo.
- **bolder**: a real image (Pixabay for decks), falling back to colorize if none is found.
- **colorize**: a solid brand colour field with the large logo mark.
- **distill**: a full-width title layout with no image slot.

**Q2. Broken characters** (General quality). "Â·", "â†’", "â–" where dots, arrows or icons should be. Always **harden** first: declare `<!doctype html>` and `<meta charset="utf-8">`, save files as UTF-8. Then choose how status shows:
- **harden**: keep the symbols as designed.
- **quieter**: a coloured dot and a word.
- **distill**: the status word only, in the host's named colour.

### Also check

Pulsing status dots, blinking cursors, marquees, bounce easing, glass inside glass, body text under 13px, all-caps body text, justified text, low-contrast grey on colour, one word alone on a heading's last line, em dashes, "theater" phrasing and buzzwords (world-class, supercharge, next-generation). Fix each the obvious way and mention it.
