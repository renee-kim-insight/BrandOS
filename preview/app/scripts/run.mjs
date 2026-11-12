import fs from "node:fs"
import { render } from "./render-markup.js"
const { out, meta } = render()
// Static markup has no script to connect a custom checkbox, radio or switch to its label, so do it here:
// the control points at its label with aria-labelledby, and the label gets a stable id.
function nameToggles(html) {
  const inputs = [...html.matchAll(/<input\b[^>]*\bid="([^"]+)"[^>]*aria-hidden="true"[^>]*>/g)]
  for (const m of inputs) {
    const id = m[1]
    if (!new RegExp(`<label\\b[^>]*for="${id}"`).test(html)) continue
    const before = html.slice(0, html.indexOf(m[0]))
    const spans = [...before.matchAll(/<(?:span|button)\b[^>]*role="(?:checkbox|radio|switch)"[^>]*>/g)]
    const control = spans[spans.length - 1]?.[0]
    if (!control || /aria-labelledby=/.test(control)) continue
    html = html.replace(control, control.replace(/>$/, ` aria-labelledby="${id}-label">`))
    html = html.replace(new RegExp(`(<label\\b)([^>]*for="${id}")`), `$1 id="${id}-label"$2`)
  }
  return html
}
const dir = process.env.BRANDOS_MARKUP_DIR ?? "../../../../kits/css/markup"
let ok = 0, failed = []
for (const m of meta) {
  const html = out[m.slug]
  if (!html) continue
  if (html.startsWith("<!-- could not")) failed.push(m.slug)
  else ok++
  const behaviour = m.base ? "Interactive behaviour (open/close, keyboard, focus) is not included. Add it with your framework's headless library (Angular: Spartan or CDK; Vue: Reka UI; Svelte: Bits UI) or with the native element, keeping these classes and data attributes." : "Static component: this markup is complete."
  fs.writeFileSync(dir + "/" + m.slug + ".html", "<!--\n  " + m.name + " (BrandOS CSS kit)\n  " + m.description + "\n  Generated from the React component, so classes and data attributes match exactly. Keep them; change only text and wiring.\n  " + behaviour + "\n-->\n" + nameToggles(html).replace(/></g, ">\n<") + "\n")
}
console.log("rendered", ok, "failed", failed)
