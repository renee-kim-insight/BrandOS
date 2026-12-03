#!/usr/bin/env node
// Builds the Adaptive Cards gallery and card JSON.
//   node build.mjs                              every example brand in examples/brands.json
//   node build.mjs --brand path/to/brand.json [--gradient "#hex,#hex,#hex,#hex"] [--out dir]
// Each brand is written to examples/<slug>/ unless --out is given.
import fs from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"
import { buildCards } from "./src/cards.mjs"

const HERE = path.dirname(fileURLToPath(import.meta.url))
const args = process.argv.slice(2)
const opt = (name, fallback) => { const i = args.indexOf("--" + name); return i >= 0 ? args[i + 1] : fallback }
function build(brandPath, given, out) {
  const brand = JSON.parse(fs.readFileSync(brandPath, "utf8"))
  const slug = brand.slug || brand.name.toLowerCase().replace(/[^a-z0-9]+/g, "-")
  const outDir = path.resolve(out || path.join(HERE, "examples", slug))

  // ---- colour helpers ----
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.replace("#", "").padEnd(6, "0").slice(i - 1, i + 1), 16))
  const hex = (c) => "#" + c.map((v) => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, "0")).join("").toUpperCase()
  const mix = (a, b, t) => hex(rgb(a).map((v, i) => v + (rgb(b)[i] - v) * t))
  const lum = (h) => { const [r, g, b] = rgb(h).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4 }); return 0.2126 * r + 0.7152 * g + 0.0722 * b }
  const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05) }
  // Darken toward black until white text reaches the target contrast.
  const deepen = (h, target = 4.7) => { let c = h; for (let t = 0; t <= 1 && contrast(c, "#FFFFFF") < target; t += 0.02) c = mix(h, "#000000", t); return c }
  const lighten = (h, bg, target = 4.6) => { let c = h; for (let t = 0; t <= 1 && contrast(c, bg) < target; t += 0.02) c = mix(h, "#FFFFFF", t); return c }

  const col = brand.colors || {}
  const primary = col.primary, secondary = col.secondary || col.primary, accent = (col.accents && col.accents[0]) || secondary
  const stops = given ? (Array.isArray(given) ? given : given.split(",").map((s) => s.trim())) : [primary, mix(primary, accent, 0.5), accent, secondary]
  const [C1, C2, C3, C4] = stops.map((s) => deepen(s))
  const tokens = {
    __C1__: C1, __C2__: C2, __C3__: C3, __C4__: C4,
    __P_DEEP__: mix(C1, "#000000", 0.4), __P_DARK__: mix(C1, "#000000", 0.2), __PS_MIX__: mix(C1, C3, 0.5),
    __S_DEEP__: mix(C3, "#000000", 0.2), __S_MID__: C3, __A_DEEP__: mix(C4, "#000000", 0.3), __A_MID__: C4,
    __NIGHT__: mix(C1, "#000000", 0.88), __TEXT_ON_DARK__: lighten(C3, "#151012"),
    __BRAND__: brand.name, __LETTER__: brand.name.trim()[0].toUpperCase(),
}
const font = brand.fonts && brand.fonts.sans ? brand.fonts.sans : { family: "Inter", source: "google" }
tokens.__FONT__ = font.family
tokens.__FONTQ__ = font.source === "google" ? `family=${encodeURIComponent(font.family).replace(/%20/g, "+")}:wght@400;500;600;700&` : ""
const fill = (s) => Object.entries(tokens).reduce((acc, [k, v]) => acc.split(k).join(v), s)

// ---- cards ----
const cards = JSON.parse(fill(JSON.stringify(buildCards())))

// ---- gallery ----
const renderer = fs.readFileSync(path.join(HERE, "node_modules/adaptivecards/dist/adaptivecards.min.js"), "utf8").replace(/<\/script/g, "<\\/script")
let html = fill(fs.readFileSync(path.join(HERE, "src/gallery.html"), "utf8"))
html = html.replace("__CARDS__", () => JSON.stringify(cards).replace(/<\/script/g, "<\\/script")).replace("__RENDERER__", () => renderer)

// ---- write ----
fs.rmSync(outDir, { recursive: true, force: true })
for (const d of ["components", "examples", "backgrounds"]) fs.mkdirSync(path.join(outDir, d), { recursive: true })
fs.writeFileSync(path.join(outDir, "index.html"), html)
const w = (p, o) => fs.writeFileSync(path.join(outDir, p), typeof o === "string" ? o : JSON.stringify(o, null, 2) + "\n")
cards.components.forEach((c) => w(`components/${c.id}.json`, c.snippet))
cards.backgrounds.forEach((c) => w(`backgrounds/welcome-${c.id}.card.json`, c.card))
cards.examples.forEach((x) => {
  if (x.template) { w(`examples/${x.id}.template.json`, x.template); w(`examples/${x.id}.sample.json`, x.sample); return }
  w(`examples/${x.id}.card.json`, x.card); w(`examples/${x.id}.fallback.md`, x.card.fallbackText + "\n")
})
w("palette.json", { brand: brand.name, gradient: [C1, C2, C3, C4], note: "Every colour here carries white text at 4.7:1 or more." })
console.log(`Built ${brand.name}: ${cards.components.length} components, ${cards.examples.length} examples, ${cards.backgrounds.length} backgrounds -> ${path.relative(process.cwd(), outDir)}`)
}

if (opt("brand")) {
  build(path.resolve(opt("brand")), opt("gradient"), opt("out"))
} else {
  const { brands } = JSON.parse(fs.readFileSync(path.join(HERE, "examples/brands.json"), "utf8"))
  for (const b of brands) build(path.join(HERE, "examples", b.file), b.gradient)
}
