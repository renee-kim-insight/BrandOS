"""Brand-themed PowerPoint decks for agents, in the BrandOS look: a strict grid, flat brand colour, hairline
rules, clear type hierarchy, icons and real photography.

    from brandos_slides import BrandDeck, load_brand
    deck = BrandDeck(load_brand("brand.json"))
    deck.title("Q3 revenue", "Finance reporting agent", image="team.jpg")
    deck.stats("Q3 at a glance", [("$11.6M", "Revenue"), ("+3.8%", "vs Q2")])
    deck.save("q3.pptx")

Hierarchy, the same on every slide: the title (Bold), a lead
(Regular, muted), headings inside the slide (Demi Bold), body (Regular), numbers (Bold), labels and metadata
(Medium, muted). One grid: 0.75in margins, content from 2.3in to 6.8in, 0.3in gutters, 0.4in inside every
panel.

Every slide has a real title (for the outline and screen readers) and is 16:9. The brand's colours and fonts
are written into the theme, so slides people add by hand pick up the brand too. Slides fade, and content
enters in reading order; pass animate=False for a static deck.

Photos: pass a JPG or PNG path, or image=True for a placeholder (a blank frame with a picture icon) to fill
in later.
"""
from __future__ import annotations

import re
import tempfile
from pathlib import Path

from lxml import etree
from PIL import Image as _Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from .brand import BLACK, WHITE, Brand, aura, contrast, glow, gradient_bar, mix, scrim

W, H = Inches(13.333), Inches(7.5)
X = Inches(0.75)          # side margin
CW = W - 2 * X            # content width
TITLE_Y = Inches(1.05)    # slide title
TOP = Inches(2.3)         # content starts here on every content slide
BOTTOM = Inches(6.8)      # and ends here
GUT = Inches(0.3)         # gutter between columns and panels
PAD = Inches(0.4)         # inside every panel
RADIUS = Inches(0.18)     # panel and photo corners
TITLE_ONLY = 5
ICONS = Path(__file__).parent / "icons"
DARK = ("primary", "secondary", "accent", "ink", "gradient", "glow", "glow-1", "glow-2", "glow-3", "dark")
LIGHT_AURAS = ("aura", "aura-1", "aura-2", "aura-3")


def _rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#").upper())


def icon_names() -> list[str]:
    """Names of the bundled icons (Lucide, ISC licence)."""
    return sorted(p.stem for p in ICONS.glob("*.png"))


class BrandDeck:
    def __init__(self, brand: Brand, footer: str | None = None, animate: bool = True, transition: str | None = "morph"):
        """footer: the running label at the top right (defaults to the title of the first slide).
        animate: content enters in reading order. transition: "morph" (falls back to a fade where Morph isn't
        available), "fade", "push" or None."""
        self.brand = brand
        self.label = footer
        self.animate = animate
        self.transition_kind = transition
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = W, H
        self._tmp = Path(tempfile.mkdtemp(prefix="brandos-slides-"))
        self._img: dict[str, Path] = {}
        self._sections = 0
        self._glows = 0
        self._auras = 0
        self._theme()

    # ---------- colours ----------
    @property
    def paper(self) -> str:
        return mix(self.brand.primary, WHITE, 0.955)

    @property
    def ink_bg(self) -> str:
        return mix(self.brand.primary, BLACK, 0.82)

    def _fill_of(self, background: str) -> str:
        b = self.brand
        return {"white": WHITE, "light": WHITE, "paper": self.paper, "primary": b.deep[0], "secondary": b.deep[1],
                "accent": b.deep[2], "ink": self.ink_bg, "dark": self.ink_bg}.get(background, WHITE)

    def _on(self, dark: bool):
        """Text colours for a background: (strong, muted, accent)."""
        b = self.brand
        if dark:
            return WHITE, mix(WHITE, b.ink, 0.22), WHITE
        return b.ink, b.muted, b.deep[0]

    # ---------- setup ----------
    def _theme(self) -> None:
        """Write brand colours and fonts into the theme, so anything added by hand is on brand."""
        b = self.brand
        part = self.prs.slide_master.part.part_related_by(RT.THEME)
        xml = etree.fromstring(part.blob)
        ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
        colours = {"dk1": b.ink, "lt1": WHITE, "dk2": b.deep[0], "lt2": self.paper,
                   "accent1": b.deep[0], "accent2": b.deep[1], "accent3": b.deep[2],
                   "accent4": b.gradient[1], "accent5": mix(b.deep[0], WHITE, 0.45), "accent6": b.muted,
                   "hlink": b.deep[0], "folHlink": b.deep[0]}
        for name, value in colours.items():
            el = xml.find(f".//a:clrScheme/a:{name}", ns)
            if el is None:
                continue
            for child in list(el):
                el.remove(child)
            etree.SubElement(el, qn("a:srgbClr")).set("val", value.lstrip("#"))
        for which, face in (("majorFont", b.face("bold")[0]), ("minorFont", b.face("regular")[0])):
            latin = xml.find(f".//a:fontScheme/a:{which}/a:latin", ns)
            if latin is not None:
                latin.set("typeface", face)
        part._blob = etree.tostring(xml, xml_declaration=True, encoding="UTF-8", standalone=True)

    def _image(self, key: str, make) -> str:
        if key not in self._img:
            self._img[key] = make(self._tmp / f"{key}.png")
        return str(self._img[key])

    def _background(self, s, kind: str):
        """Flat backgrounds are real slide fills, so people can change them in PowerPoint. The aura and the
        glow are generated images."""
        b = self.brand
        if kind in ("white", "light", "paper", "primary", "secondary", "accent", "ink", "dark"):
            s.background.fill.solid()
            s.background.fill.fore_color.rgb = _rgb(self._fill_of(kind))
            return
        if kind == "gradient":
            fill = s.background.fill
            fill.gradient()
            fill.gradient_angle = 20
            gs = fill._xPr.find(".//" + qn("a:gsLst"))
            for g in list(gs):
                gs.remove(g)
            stops = [b.deep[0], b.gradient[1], b.gradient[2]]
            for i, c in enumerate(stops):
                g = etree.SubElement(gs, qn("a:gs"))
                g.set("pos", str(int(i * 100000 / (len(stops) - 1))))
                etree.SubElement(g, qn("a:srgbClr")).set("val", c.lstrip("#"))
            return
        # "aura" and "glow" rotate through their three variants, so no two neighbouring slides look the same;
        # "aura-2" or "glow-3" picks one.
        if kind.startswith("glow"):
            if kind == "glow":
                v = self._glows % 3
                self._glows += 1
            else:
                v = int(kind.split("-")[1]) - 1
            path = self._image(f"glow-{v}", lambda p: glow(b, p, variant=v))
        else:
            if kind in ("aura",):
                v = self._auras % 3
                self._auras += 1
            else:
                v = int(kind.split("-")[1]) - 1 if "-" in kind else 0
            path = self._image(f"aura-{v}", lambda p: aura(b, p, strength=1.2, variant=v))
        pic = s.shapes.add_picture(path, 0, 0, W, H)
        self._alt(pic, "")
        s.shapes._spTree.remove(pic._element)
        s.shapes._spTree.insert(2, pic._element)

    def _slide(self, title: str, background: str = "white", chrome: bool = True):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[TITLE_ONLY])
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx != 0:
                ph._element.getparent().remove(ph._element)
        self._background(s, background)
        if self.label is None:
            self.label = title
        t = s.shapes.title
        t.text = title
        s._groups = []
        s._dark = background in DARK
        self._transition(s)
        if chrome:
            self._chrome(s, s._dark)
        return s, t

    @staticmethod
    def _alt(shape, text: str) -> None:
        cNvPr = shape._element.find(".//" + qn("p:cNvPr"))
        if cNvPr is not None:
            cNvPr.set("descr", text)
            if not text:
                cNvPr.set("title", "Decorative")

    def _face(self, run, weight) -> None:
        """weight: "regular", "medium", "semibold" (Demi Bold) or "bold"."""
        w = {False: "regular", True: "semibold", None: "regular"}.get(weight, weight)
        name, flag = self.brand.face(w)
        run.font.name, run.font.bold = name, flag

    def _style(self, tf, size: float, colour: str, weight="regular", align=None) -> None:
        for p in tf.paragraphs:
            if align is not None:
                p.alignment = align
            for r in p.runs:
                r.font.size = Pt(size)
                r.font.color.rgb = _rgb(colour)
                self._face(r, weight)

    def _place_title(self, t, top=TITLE_Y, size=36, colour=None, left=X, width=CW, height=Inches(1.0),
                     weight="bold", anchor=MSO_ANCHOR.TOP, line=1.0):
        t.left, t.top, t.width, t.height = left, top, width, height
        tf = t.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        self._style(tf, size, colour or self.brand.ink, weight, align=PP_ALIGN.LEFT)
        for p in tf.paragraphs:
            p.line_spacing = line

    def _label(self, s, text, left, top, width, dark=None):
        """A short label inside a panel (Option A, Phase 1): Demi Bold, sentence case, brand colour."""
        if not text:
            return None
        dark = s._dark if dark is None else dark
        return self._text(s, left, top, width, Inches(0.35), [(text, {"size": 15, "weight": "semibold", "colour": self._on(dark)[2], "after": 0})])

    def _heading(self, s, t, kicker: str | None = None, width=CW, left=X):
        """The title, at the same place on every content slide. (kicker is accepted for older outlines and
        not shown: small all-caps labels above titles read as template filler.)"""
        self._place_title(t, colour=self._on(s._dark)[0], width=width, left=left)

    def _chrome(self, s, dark: bool) -> None:
        """Running elements: the gradient hairline along the top edge (the same one as the document header
        and the card bar), the logo top left, the deck label top right and the page number."""
        b = self.brand
        bar = self._image("hairline", lambda p: gradient_bar(b, p))
        pic = s.shapes.add_picture(bar, 0, 0, W, Inches(0.04))
        self._alt(pic, "")
        logo = b.logo_on_dark if dark else b.logo
        if logo:
            lp = s.shapes.add_picture(str(logo), X, Inches(0.4), height=Inches(0.28))
            self._alt(lp, b.name)
        else:
            self._text(s, X, Inches(0.4), Inches(4), Inches(0.3), [(b.name, {"size": 13, "weight": "bold", "colour": WHITE if dark else b.deep[0], "after": 0})])
        _, muted, _ = self._on(dark)
        n = len(self.prs.slides)
        if self.label and n > 1:
            self._text(s, W - X - Inches(6), Inches(0.44), Inches(6), Inches(0.3), [(self.label, {"size": 11, "weight": "medium", "colour": muted, "align": PP_ALIGN.RIGHT, "after": 0})])
        if n > 1:
            self._text(s, W - X - Inches(1), Inches(6.98), Inches(1), Inches(0.3), [(f"{n:02d}", {"size": 11, "weight": "medium", "colour": muted, "align": PP_ALIGN.RIGHT, "after": 0})])

    def _text(self, s, left, top, width, height, paragraphs: list[tuple[str, dict]], anchor=MSO_ANCHOR.TOP):
        tb = s.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for i, (text, o) in enumerate(paragraphs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            self._runs(p, text, o.get("size", 18), o.get("colour", self.brand.ink), o.get("weight", "regular"), o.get("strong"))
            p.space_after = Pt(o.get("after", 8))
            p.alignment = o.get("align", PP_ALIGN.LEFT)
            p.line_spacing = o.get("line", 1.12)
        return tb

    _INLINE = re.compile(r"(\*\*[^*]+\*\*)")

    def _runs(self, p, text, size, colour, weight="regular", strong=None):
        """**phrase** is set in Bold, in the brand colour (or `strong`)."""
        for part in self._INLINE.split(text):
            if not part:
                continue
            r = p.add_run()
            hit = part.startswith("**") and part.endswith("**")
            r.text = part[2:-2] if hit else part
            r.font.size = Pt(size)
            r.font.color.rgb = _rgb((strong or self.brand.deep[0]) if hit else colour)
            self._face(r, "bold" if hit else weight)

    # ---------- shapes ----------
    def _box(self, s, x, y, w, h, fill: str | None = WHITE, line: str | None = None, alpha: int | None = None,
             line_alpha: int | None = None, radius=RADIUS, shadow: bool = False, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
        """A panel: fill, optional hairline edge, the deck's corner radius, an optional soft shadow."""
        shp = s.shapes.add_shape(shape, x, y, w, h)
        if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            shp.adjustments[0] = min(0.5, radius / min(w, h)) if radius else 0
        st = shp._element.find(qn("p:style"))
        if st is not None:
            shp._element.remove(st)
        spPr = shp._element.spPr
        for tag in ("a:solidFill", "a:noFill", "a:ln", "a:effectLst"):
            for el in spPr.findall(qn(tag)):
                spPr.remove(el)
        if fill:
            sf = etree.SubElement(spPr, qn("a:solidFill"))
            c = etree.SubElement(sf, qn("a:srgbClr"))
            c.set("val", fill.lstrip("#"))
            if alpha is not None:
                etree.SubElement(c, qn("a:alpha")).set("val", str(alpha * 1000))
        else:
            etree.SubElement(spPr, qn("a:noFill"))
        ln = etree.SubElement(spPr, qn("a:ln"))
        if line:
            ln.set("w", "9525")
            lf = etree.SubElement(ln, qn("a:solidFill"))
            lc = etree.SubElement(lf, qn("a:srgbClr"))
            lc.set("val", line.lstrip("#"))
            if line_alpha is not None:
                etree.SubElement(lc, qn("a:alpha")).set("val", str(line_alpha * 1000))
        else:
            etree.SubElement(ln, qn("a:noFill"))
        eff = etree.SubElement(spPr, qn("a:effectLst"))
        if shadow:
            sh = etree.SubElement(eff, qn("a:outerShdw"))
            for k, v in (("blurRad", "190500"), ("dist", "25400"), ("dir", "5400000"), ("algn", "t"), ("rotWithShape", "0")):
                sh.set(k, v)
            c = etree.SubElement(sh, qn("a:srgbClr"))
            c.set("val", self.brand.ink.lstrip("#"))
            etree.SubElement(c, qn("a:alpha")).set("val", "7000")
        self._alt(shp, "")
        return shp

    def _panel(self, s, x, y, w, h):
        """The standard content panel: white with a hairline edge on light slides, a faint white wash with a
        light edge on dark ones."""
        if s._dark:
            return self._box(s, x, y, w, h, WHITE, WHITE, alpha=8, line_alpha=28)
        return self._box(s, x, y, w, h, WHITE, mix(self.brand.line, WHITE, 0.35), shadow=True)

    def _rule(self, s, x1, y1, x2, y2, colour=None, width=0.75):
        ln = s.shapes.add_connector(1, x1, y1, x2, y2)
        st = ln._element.find(qn("p:style"))
        if st is not None:
            ln._element.remove(st)
        ln.line.color.rgb = _rgb(colour or self.brand.line)
        ln.line.width = Pt(width)
        return ln

    def _dot(self, s, cx, cy, d, colour):
        return self._box(s, cx - d // 2, cy - d // 2, d, d, colour, shape=MSO_SHAPE.OVAL)

    def _icon(self, s, name: str, x, y, size, colour: str, alt: str = ""):
        """A bundled line icon, recoloured to the brand."""
        src = ICONS / f"{name}.png"
        if not src.exists():
            raise ValueError(f"Unknown icon {name!r}. Available: {', '.join(icon_names())}")

        def make(p):
            m = _Image.open(src).getchannel("A")
            img = _Image.new("RGBA", m.size, colour)
            img.putalpha(m)
            img.save(p)
            return p
        pic = s.shapes.add_picture(self._image(f"icon-{name}-{colour.lstrip('#')}", make), x, y, size, size)
        self._alt(pic, alt)
        return pic

    def _badge(self, s, name: str, x, y, size=Inches(0.62)):
        """An icon in a tinted rounded square, as in the app's icon badges."""
        b = self.brand
        dark = s._dark
        bg = self._box(s, x, y, size, size, WHITE if dark else mix(b.primary, WHITE, 0.9), alpha=14 if dark else None, radius=Inches(0.14))
        ic = self._icon(s, name, x + int(size * 0.22), y + int(size * 0.22), int(size * 0.56), WHITE if dark else b.deep[0])
        return bg, ic

    def _photo(self, s, path, x, y, w, h, alt: str = "", radius=RADIUS):
        """A photo cropped to fill the frame (never stretched). path=True (or "placeholder") draws a blank
        frame with a picture icon instead, to fill in later."""
        b = self.brand
        if path is True or path == "placeholder" or path is None:
            dark = getattr(s, "_dark", False)
            frame = self._box(s, x, y, w, h, WHITE if dark else mix(b.ink, WHITE, 0.9), alpha=10 if dark else None,
                              radius=radius, shape=MSO_SHAPE.OVAL if radius and radius >= min(w, h) // 2 else MSO_SHAPE.ROUNDED_RECTANGLE)
            frame._element.find(".//" + qn("p:cNvPr")).set("descr", "Photo placeholder")
            d = min(Inches(0.5), int(min(w, h) * 0.3))
            tone = mix(WHITE, b.ink, 0.5) if dark else mix(b.ink, WHITE, 0.55)
            label = min(w, h) > Inches(1.6)
            ic = self._icon(s, "image", x + (w - d) // 2, y + (h - d) // 2 - (Inches(0.15) if label else 0), d, tone)
            lb = self._text(s, x, y + (h + d) // 2 - Inches(0.05), w, Inches(0.3), [("Photo", {"size": 12, "weight": "medium", "colour": tone, "align": PP_ALIGN.CENTER, "after": 0})]) if label else None
            return tuple(z for z in (frame, ic, lb) if z is not None)
        iw, ih = _Image.open(path).size
        pic = s.shapes.add_picture(str(path), x, y, w, h)
        fr, ir = w / h, iw / ih
        if ir > fr:
            c = (1 - fr / ir) / 2
            pic.crop_left = pic.crop_right = c
        else:
            c = (1 - ir / fr) / 2
            pic.crop_top = pic.crop_bottom = c
        if radius:
            geom = pic._element.spPr.find(qn("a:prstGeom"))
            round_ = radius >= min(w, h) // 2
            geom.set("prst", "ellipse" if round_ else "roundRect")
            if not round_:
                av = geom.find(qn("a:avLst"))
                if av is None:
                    av = etree.SubElement(geom, qn("a:avLst"))
                gd = etree.SubElement(av, qn("a:gd"))
                gd.set("name", "adj")
                gd.set("fmla", f"val {int(min(50000, radius / min(w, h) * 100000))}")
        self._alt(pic, alt)
        return (pic,)

    # ---------- motion ----------
    def _transition(self, s) -> None:
        """Between slides. "morph" (the default) uses PowerPoint's Morph, so the logo, header and title glide
        from slide to slide like an app changing pages; versions without Morph fall back to a fade."""
        if not self.transition_kind:
            return
        sld = s._element
        anchor = sld.find(qn("p:clrMapOvr"))
        if self.transition_kind == "morph":
            MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
            P159 = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
            ac = etree.Element(f"{{{MC}}}AlternateContent", nsmap={"mc": MC})
            ch = etree.SubElement(ac, f"{{{MC}}}Choice", nsmap={"p159": P159})
            ch.set("Requires", "p159")
            tr = etree.SubElement(ch, qn("p:transition"))
            tr.set("spd", "slow")
            etree.SubElement(tr, f"{{{P159}}}morph").set("option", "byObject")
            fb = etree.SubElement(ac, f"{{{MC}}}Fallback")
            tr2 = etree.SubElement(fb, qn("p:transition"))
            tr2.set("spd", "med")
            etree.SubElement(tr2, qn("p:fade"))
            anchor.addnext(ac)
            return
        tr = etree.Element(qn("p:transition"))
        tr.set("spd", "med")
        etree.SubElement(tr, qn({"fade": "p:fade", "push": "p:push"}.get(self.transition_kind, "p:fade")))
        anchor.addnext(tr)

    def _enter(self, s, *shapes, fx: str = "float") -> None:
        """Queue shapes to enter together, after the group before them. fx: "float" (fade and rise, the
        default), "fade", "wipe-left" (draws left to right), "wipe-up" (rises from the bottom), "wheel"
        (sweeps clockwise) or "zoom" (scales up gently)."""
        flat = []
        for sh in shapes:
            if isinstance(sh, tuple):
                flat.extend(z for z in sh if z is not None)
            elif sh is not None:
                flat.append(sh)
        if flat:
            s._groups.append((flat, fx))

    def _timing(self, s) -> None:
        """Entrance animations: each group floats up and fades in, 120ms after the one before, starting on
        its own when the slide appears. Written as PowerPoint's own Float In effect, so people can edit it."""
        groups = [g for g in getattr(s, "_groups", []) if g and g[0]]
        if not self.animate or not groups:
            return
        ids = iter(range(3, 100_000))

        def sub(parent, tag, **kw):
            el = etree.SubElement(parent, qn(f"p:{tag}"))
            for k, v in kw.items():
                el.set(k, str(v))
            return el

        timing = etree.Element(qn("p:timing"))
        root = sub(sub(sub(timing, "tnLst"), "par"), "cTn", id=1, dur="indefinite", restart="never", nodeType="tmRoot")
        seq = sub(sub(root, "childTnLst"), "seq", concurrent=1, nextAc="seek")
        main = sub(seq, "cTn", id=2, dur="indefinite", nodeType="mainSeq")
        click = sub(sub(sub(main, "childTnLst"), "par"), "cTn", id=next(ids), fill="hold")
        conds = sub(click, "stCondLst")
        sub(conds, "cond", delay="indefinite")
        sub(sub(conds, "cond", evt="onBegin", delay=0), "tn", val=2)
        inner = sub(sub(sub(click, "childTnLst"), "par"), "cTn", id=next(ids), fill="hold")
        sub(sub(inner, "stCondLst"), "cond", delay=0)
        effects = sub(inner, "childTnLst")
        # (presetID, subtype, filter, duration ms) for each effect, as PowerPoint writes them, so they show by
        # name in the Animation pane.
        FX = {"float": (42, 0, "fade", 550), "fade": (10, 0, "fade", 700), "wipe-left": (22, 8, "wipe(left)", 650),
              "wipe-up": (22, 4, "wipe(down)", 700), "wheel": (21, 1, "wheel(1)", 900), "zoom": (53, 16, "fade", 650)}
        t0 = 100
        for gi, (group, fx) in enumerate(groups):
            preset, subtype, filt, dur = FX.get(fx, FX["float"])
            for shp in group:
                spid = shp.shape_id
                ctn = sub(sub(effects, "par"), "cTn", id=next(ids), presetID=preset, presetClass="entr", presetSubtype=subtype, fill="hold", nodeType="withEffect")
                sub(sub(ctn, "stCondLst"), "cond", delay=t0)
                kids = sub(ctn, "childTnLst")
                st = sub(kids, "set")
                bh = sub(st, "cBhvr")
                sub(sub(sub(bh, "cTn", id=next(ids), dur=1, fill="hold"), "stCondLst"), "cond", delay=0)
                sub(sub(bh, "tgtEl"), "spTgt", spid=spid)
                sub(sub(bh, "attrNameLst"), "attrName").text = "style.visibility"
                sub(sub(st, "to"), "strVal", val="visible")
                bh = sub(sub(kids, "animEffect", transition="in", filter=filt), "cBhvr")
                sub(bh, "cTn", id=next(ids), dur=dur)
                sub(sub(bh, "tgtEl"), "spTgt", spid=spid)
                moves = {"float": (("ppt_x", "#ppt_x"), ("ppt_y", "#ppt_y+0.025")),
                         "zoom": (("ppt_w", "#ppt_w*0.9"), ("ppt_h", "#ppt_h*0.9"))}.get(fx, ())
                for attr, frm in moves:
                    an = sub(kids, "anim", calcmode="lin", valueType="num")
                    bh = sub(an, "cBhvr")
                    sub(bh, "cTn", id=next(ids), dur=dur, decel=100000, fill="hold")
                    sub(sub(bh, "tgtEl"), "spTgt", spid=spid)
                    sub(sub(bh, "attrNameLst"), "attrName").text = attr
                    tav = sub(an, "tavLst")
                    sub(sub(sub(tav, "tav", tm=0), "val"), "strVal", val=frm)
                    sub(sub(sub(tav, "tav", tm=100000), "val"), "strVal", val=f"#{attr}")
            # The next group starts a beat later; lines and arcs get a little longer so they read as drawn.
            t0 += 220 if fx in ("wipe-left", "wheel", "wipe-up") else 120
        sub(sub(sub(seq, "prevCondLst"), "cond", evt="onPrev", delay=0), "tgtEl").append(etree.Element(qn("p:sldTgt")))
        sub(sub(sub(seq, "nextCondLst"), "cond", evt="onNext", delay=0), "tgtEl").append(etree.Element(qn("p:sldTgt")))
        sld = s._element
        anchor = sld.find("{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent")
        if anchor is None:
            anchor = sld.find(qn("p:transition"))
        if anchor is None:
            anchor = sld.find(qn("p:clrMapOvr"))
        anchor.addnext(timing)

    def _done(self, s):
        self._timing(s)
        return self

    def notes(self, text: str):
        """Speaker notes for the last slide."""
        self.prs.slides[-1].notes_slide.notes_text_frame.text = text
        return self

    # =====================================================================
    # Openers and dividers
    # =====================================================================
    def title(self, title: str, subtitle: str = "", meta: str = "", background: str = "aura", image=None, alt: str = ""):
        """The opening slide. A kicker, a large Bold title and a meta line on the left; with an image (or
        image=True for a placeholder), the photo fills the right side."""
        s, t = self._slide(title, background)
        strong, muted, _ = self._on(s._dark)
        width = Inches(6.4) if image else Inches(10.5)
        if image:
            self._photo(s, image, Inches(7.6), 0, W - Inches(7.6), H, alt, radius=0)
        self._place_title(t, top=Inches(1.9), size=56 if image else 66, colour=strong, width=width, height=Inches(2.8), anchor=MSO_ANCHOR.BOTTOM, line=0.95)
        sub = self._text(s, X, Inches(4.95), width, Inches(1.0), [(subtitle, {"size": 22, "colour": muted, "after": 0})]) if subtitle else None
        m = self._text(s, X, Inches(6.3), width, Inches(0.4), [(meta, {"size": 14, "weight": "medium", "colour": muted, "after": 0})]) if meta else None
        self._enter(s, t)
        self._enter(s, sub, m)
        return self._done(s)

    def agenda(self, title: str, items: list, kicker: str | None = None, background: str = "white"):
        """What the deck covers: large Bold numbers in the brand colour, a Demi Bold label and a muted line,
        with hairline rules between. Items are strings or (label, detail) pairs; up to eight, two columns
        past four."""
        b = self.brand
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        self._heading(s, t, kicker)
        items = [(i, "") if isinstance(i, str) else tuple(i) for i in items][:8]
        cols = 2 if len(items) > 4 else 1
        per = (len(items) + cols - 1) // cols
        cw = int((CW - GUT * 2 * (cols - 1)) / cols)
        rh = int((BOTTOM - TOP) / max(per, 3))
        for k, (label, detail) in enumerate(items):
            c, r = divmod(k, per)
            x, y = X + c * (cw + GUT * 2), TOP + r * rh
            ln = self._rule(s, x, y, x + cw, y, mix(WHITE, b.ink, 0.6) if s._dark else b.line)
            n = self._text(s, x, y + Inches(0.18), Inches(1.0), rh, [(f"{k + 1:02d}", {"size": 28, "weight": "bold", "colour": acc, "after": 0, "line": 1.0})])
            tx = self._text(s, x + Inches(1.1), y + Inches(0.2), cw - Inches(1.1), rh - Inches(0.25),
                            [(label, {"size": 22, "weight": "semibold", "colour": strong, "after": 3})] + ([(detail, {"size": 15, "colour": muted, "after": 0})] if detail else []))
            self._enter(s, ln, fx="wipe-left"); self._enter(s, n, tx)
        return self._done(s)

    def section(self, title: str, subtitle: str = "", background: str = "primary", image=None, alt: str = ""):
        """A section opener on flat brand colour: a very large number, the title in Bold and one line.
        Sections are numbered, because the order of a deck is real."""
        self._sections += 1
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        width = Inches(6.4) if image else Inches(10.5)
        if image:
            self._photo(s, image, Inches(7.6), 0, W - Inches(7.6), H, alt, radius=0)
        tone = mix(WHITE, self._fill_of(background), 0.55) if s._dark else mix(self.brand.deep[0], WHITE, 0.6)
        num = self._text(s, X, Inches(1.35), Inches(4), Inches(1.6), [(f"{self._sections:02d}", {"size": 96, "weight": "bold", "colour": tone, "after": 0, "line": 1.0})])
        self._place_title(t, top=Inches(4.05), size=60 if not image else 50, colour=strong, width=width, height=Inches(1.6), anchor=MSO_ANCHOR.BOTTOM, line=0.95)
        sub = self._text(s, X, Inches(5.85), width, Inches(0.8), [(subtitle, {"size": 20, "colour": muted, "after": 0})]) if subtitle else None
        self._enter(s, num, fx="fade")
        self._enter(s, t)
        self._enter(s, sub)
        return self._done(s)

    def statement(self, text: str, kicker: str | None = None, background: str = "paper", title: str | None = None):
        """One sentence that carries the slide, very large. Put the phrase that matters in **double stars**:
        it is set in Bold in the brand colour."""
        s, t = self._slide(title or re.sub(r"\*\*", "", text), background)
        strong, muted, acc = self._on(s._dark)
        k = None
        t.text = ""
        self._place_title(t, top=TITLE_Y, width=Inches(11.2), height=BOTTOM - TITLE_Y, anchor=MSO_ANCHOR.MIDDLE)
        p = t.text_frame.paragraphs[0]
        p.line_spacing = 1.05
        self._runs(p, text, 50, strong, "medium", strong=acc if s._dark else self.brand.deep[0])
        self._enter(s, k)
        self._enter(s, t, fx="fade")
        return self._done(s)

    # =====================================================================
    # Words
    # =====================================================================
    def bullets(self, title: str, points: list[str], lead: str | None = None, kicker: str | None = None,
                image=None, alt: str = "", numbered: bool = False, background: str = "white"):
        """Up to six points, each on its own line between hairline rules, with a small brand-colour marker
        (or a number). A lead line, if given, is the sentence that matters most. With an image, the points take
        the left and the photo the right."""
        b = self.brand
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        width = Inches(6.9) if image else Inches(9.5)
        self._heading(s, t, kicker, width=width)
        if image:
            px = X + width + GUT * 2
            self._enter(s, self._photo(s, image, px, TOP, W - X - px, BOTTOM - TOP, alt))
        y = TOP
        if lead:
            self._enter(s, self._text(s, X, y, width, Inches(0.8), [(lead, {"size": 20, "colour": muted, "after": 0})]))
            y += Inches(0.85)
        points = points[:6]
        rh = min(Inches(0.75), int((BOTTOM - y) / max(len(points), 1)))
        for i, p in enumerate(points):
            ln = self._rule(s, X, y, X + width, y, mix(WHITE, b.ink, 0.6) if s._dark else b.line)
            if numbered:
                mk = self._text(s, X, y, Inches(0.6), rh, [(f"{i + 1:02d}", {"size": 16, "weight": "bold", "colour": acc, "after": 0})], anchor=MSO_ANCHOR.MIDDLE)
            else:
                mk = self._box(s, X + Inches(0.02), y + rh // 2 - Inches(0.05), Inches(0.1), Inches(0.1), acc, radius=0, shape=MSO_SHAPE.RECTANGLE)
            tx = self._text(s, X + Inches(0.55), y, width - Inches(0.55), rh, [(p, {"size": 19, "colour": strong, "after": 0})], anchor=MSO_ANCHOR.MIDDLE)
            self._enter(s, ln, fx="wipe-left"); self._enter(s, mk, tx)
            y += rh
        return self._done(s)

    def split(self, title: str, body: str = "", points: list[str] | None = None, image=True, alt: str = "",
              kicker: str | None = None, side: str = "right", panel: str | None = None):
        """Words on one side; on the other, a photo bleeding off the edge (image), or a flat panel of brand
        colour (panel="primary", "secondary", "accent" or "ink")."""
        s, t = self._slide(title)
        strong, muted, acc = self._on(False)
        pw = Inches(5.7)
        px = W - pw if side == "right" else 0
        if panel:
            self._box(s, px, 0, pw, H, self._fill_of(panel), radius=0, shape=MSO_SHAPE.RECTANGLE)
        else:
            self._photo(s, image, px, 0, pw, H, alt, radius=0)
        tx_left = X if side == "right" else pw + X
        width = W - pw - 2 * X
        self._heading(s, t, kicker, width=width, left=tx_left)
        paras = []
        if body:
            paras.append((body, {"size": 19, "colour": muted, "after": 14, "line": 1.2}))
        for p in (points or [])[:5]:
            paras.append((f"–  {p}", {"size": 17, "colour": strong, "after": 8}))
        if paras:
            self._enter(s, self._text(s, tx_left, TOP, width, BOTTOM - TOP, paras))
        return self._done(s)

    def cards(self, title: str, items: list[tuple[str, str]], labels: list[str] | None = None, icons: list[str] | None = None,
              kicker: str | None = None, background: str = "white"):
        """Two to four panels: options, pillars, workstreams. Each has a label, icon or number at the top, a
        Demi Bold heading and a muted body, headings lined up across the row. Four go two by two."""
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        self._heading(s, t, kicker)
        items = items[:4]
        n = len(items)
        cols, rows = (2, 2) if n == 4 else (n, 1)
        cw = int((CW - GUT * (cols - 1)) / cols)
        ch = int((BOTTOM - TOP - GUT * (rows - 1)) / rows)
        for k, (head, body) in enumerate(items):
            r, c = divmod(k, cols)
            x, y = X + c * (cw + GUT), TOP + r * (ch + GUT)
            card = self._panel(s, x, y, cw, ch)
            if icons and k < len(icons):
                top = self._badge(s, icons[k], x + PAD, y + PAD)
            elif labels and k < len(labels):
                top = (self._label(s, labels[k], x + PAD, y + PAD, cw - 2 * PAD),)
            else:
                top = (self._text(s, x + PAD, y + PAD - Inches(0.05), Inches(1), Inches(0.5), [(f"{k + 1:02d}", {"size": 20, "weight": "bold", "colour": acc, "after": 0})]),)
            hy = y + PAD + (Inches(1.05) if rows == 1 else Inches(0.85))
            tx = self._text(s, x + PAD, hy, cw - 2 * PAD, y + ch - PAD - hy,
                            [(head, {"size": 22 if rows == 1 else 20, "weight": "semibold", "colour": strong, "after": 8}),
                             (body, {"size": 16, "colour": muted, "after": 0, "line": 1.2})])
            self._enter(s, card, top, tx)
        return self._done(s)

    def icon_grid(self, title: str, items: list[tuple[str, str, str]], kicker: str | None = None, background: str = "white"):
        """Features or capabilities: (icon, heading, body), three to six of them, open on the slide with no
        panels. One row: the icon badge above each. Two rows: the badge beside each, so rows never crowd.
        See icon_names() for the icons."""
        s, t = self._slide(title, background)
        strong, muted, _ = self._on(s._dark)
        self._heading(s, t)
        items = items[:6]
        n = len(items)
        cols = 4 if n == 4 else min(n, 3)
        rows = (n + cols - 1) // cols
        cw = int((CW - GUT * 2 * (cols - 1)) / cols)
        badge_d = Inches(0.74) if rows == 1 else Inches(0.6)
        if rows == 1:
            for k, (icon, head, body) in enumerate(items):
                x, y = X + k * (cw + GUT * 2), TOP + Inches(0.4)
                badge = self._badge(s, icon, x, y, badge_d)
                tx = self._text(s, x, y + Inches(1.0), cw, BOTTOM - y - Inches(1.0),
                                [(head, {"size": 22, "weight": "semibold", "colour": strong, "after": 6}),
                                 (body, {"size": 16, "colour": muted, "after": 0, "line": 1.2})])
                self._enter(s, badge, tx)
            return self._done(s)
        rh = int((BOTTOM - TOP - GUT) / rows)
        for k, (icon, head, body) in enumerate(items):
            r, c = divmod(k, cols)
            x, y = X + c * (cw + GUT * 2), TOP + r * (rh + GUT)
            badge = self._badge(s, icon, x, y, badge_d)
            tx = self._text(s, x + badge_d + Inches(0.25), y + Inches(0.05), cw - badge_d - Inches(0.25), rh - Inches(0.05),
                            [(head, {"size": 20, "weight": "semibold", "colour": strong, "after": 6}),
                             (body, {"size": 15, "colour": muted, "after": 0, "line": 1.2})])
            self._enter(s, badge, tx)
        return self._done(s)

    def numbered(self, title: str, items: list[tuple[str, str]], kicker: str | None = None, background: str = "white"):
        """Three or four ideas in columns, each under a firm rule with a large Bold number: reasons,
        principles, findings."""
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        self._heading(s, t, kicker)
        items = items[:4]
        n = len(items)
        cw = int((CW - GUT * 2 * (n - 1)) / n)
        for k, (head, body) in enumerate(items):
            x = X + k * (cw + GUT * 2)
            y = TOP + Inches(0.3)
            ln = self._rule(s, x, y, x + cw, y, acc, 2.25)
            num = self._text(s, x, y + Inches(0.3), cw, Inches(1.3), [(f"{k + 1:02d}", {"size": 80, "weight": "bold", "colour": acc, "after": 0, "line": 1.0})])
            tx = self._text(s, x, y + Inches(1.85), cw, BOTTOM - y - Inches(1.85),
                            [(head, {"size": 24, "weight": "semibold", "colour": strong, "after": 8}),
                             (body, {"size": 17, "colour": muted, "after": 0, "line": 1.2})])
            self._enter(s, ln, fx="wipe-left"); self._enter(s, num, tx)
        return self._done(s)

    def process(self, title: str, steps: list[tuple[str, str]], kicker: str | None = None, icons: list[str] | None = None,
                background: str = "white"):
        """A process left to right, three to five steps: flat blocks stepping from the deep brand colour to a
        lighter tint, joined by arrows, each with its heading and detail underneath."""
        b = self.brand
        s, t = self._slide(title, background)
        strong, muted, _ = self._on(s._dark)
        self._heading(s, t, kicker)
        steps = steps[:5]
        n = len(steps)
        aw = Inches(0.42)
        cw = int((CW - aw * (n - 1)) / n)
        bh = Inches(1.5)
        top0 = TOP + Inches(0.3)
        for k, (head, body) in enumerate(steps):
            x = X + k * (cw + aw)
            # Light to dark: the process builds toward the last step. The lightest block is only as light as
            # white text and icons allow (4.5:1), so they stay white on every step.
            lightest = 0.0
            while lightest < 0.8 and contrast(WHITE, mix(b.deep[0], WHITE, lightest + 0.02)) >= 4.5:
                lightest += 0.02
            shade = mix(b.deep[0], WHITE, (n - 1 - k) * lightest / max(n - 1, 1))
            on = WHITE
            blk = self._box(s, x, top0, cw, bh, shade, radius=Inches(0.14))
            if icons and k < len(icons):
                inner = self._icon(s, icons[k], x + Inches(0.32), top0 + Inches(0.3), Inches(0.5), on)
                lbl = self._text(s, x + Inches(0.32), top0 + bh - Inches(0.6), cw - Inches(0.5), Inches(0.35), [(f"Step {k + 1}", {"size": 15, "weight": "semibold", "colour": on, "after": 0})])
            else:
                inner = self._text(s, x + Inches(0.32), top0, cw - Inches(0.4), bh, [(f"{k + 1:02d}", {"size": 40, "weight": "bold", "colour": on, "after": 0})], anchor=MSO_ANCHOR.MIDDLE)
                lbl = None
            arrow = self._icon(s, "arrow-right", x + cw + (aw - Inches(0.3)) // 2, top0 + (bh - Inches(0.3)) // 2, Inches(0.3), b.muted if not s._dark else WHITE) if k < n - 1 else None
            tx = self._text(s, x, top0 + bh + Inches(0.4), cw, BOTTOM - top0 - bh - Inches(0.4),
                            [(head, {"size": 22, "weight": "semibold", "colour": strong, "after": 6}),
                             (body, {"size": 16, "colour": muted, "after": 0, "line": 1.2})])
            self._enter(s, blk, inner, lbl, fx="wipe-left"); self._enter(s, tx); self._enter(s, arrow, fx="fade")
        return self._done(s)

    def two_column(self, title: str, left: tuple[str, list[str]], right: tuple[str, list[str]], kicker: str | None = None,
                   highlight: int | None = None, background: str = "white"):
        """Two panels side by side, each with a Demi Bold heading and up to five points. highlight=0 or 1 fills
        one panel with the brand colour: the recommendation, the after, the answer."""
        b = self.brand
        s, t = self._slide(title, background)
        self._heading(s, t, kicker)
        colw = int((CW - GUT) / 2)
        n = max(min(len(left[1]), 5), min(len(right[1]), 5))
        bh = min(BOTTOM - TOP, Inches(1.5) + Inches(0.6) * n)
        for i, (head, points) in enumerate((left, right)):
            x = X + i * (colw + GUT)
            lit = highlight == i
            card = self._box(s, x, TOP, colw, bh, b.deep[0]) if lit else self._panel(s, x, TOP, colw, bh)
            strong, muted, acc = self._on(lit or s._dark)
            paras = [(head, {"size": 24, "weight": "semibold", "colour": strong, "after": 14})]
            paras += [(f"–  {p}", {"size": 18, "colour": strong if lit else b.ink, "after": 10}) for p in points[:5]]
            tx = self._text(s, x + PAD, TOP + PAD, colw - 2 * PAD, bh - 2 * PAD, paras)
            self._enter(s, card, tx)
        return self._done(s)

    # =====================================================================
    # Numbers
    # =====================================================================
    def stats(self, title: str, items: list[tuple[str, str]], caption: str | None = None, kicker: str | None = None,
              icons: list[str] | None = None, background: str = "white"):
        """Stat boxes: two to four big numbers, each in its own panel, the value in Bold and the label in
        Medium underneath. Never a strip divided by hairlines."""
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        self._heading(s, t, kicker)
        items = items[:4]
        bw = int((CW - GUT * (len(items) - 1)) / len(items))
        h = Inches(3.1) if caption else BOTTOM - TOP
        longest = max(len(v) for v, _ in items)
        size = min(72 if len(items) < 4 else 56, int((bw - 2 * PAD) / Pt(1) / (0.62 * max(longest, 1))))
        for i, (value, label) in enumerate(items):
            x = X + i * (bw + GUT)
            card = self._panel(s, x, TOP, bw, h)
            ic = self._badge(s, icons[i], x + PAD, TOP + PAD) if icons and i < len(icons) else None
            tx = self._text(s, x + PAD, TOP + PAD, bw - 2 * PAD, h - 2 * PAD,
                            [(value, {"size": size, "weight": "bold", "colour": strong, "after": 4, "line": 0.95}),
                             (label, {"size": 17, "weight": "medium", "colour": muted, "after": 0})], anchor=MSO_ANCHOR.BOTTOM)
            self._enter(s, card, ic, tx)
        if caption:
            self._enter(s, self._text(s, X, TOP + h + Inches(0.35), Inches(9), Inches(0.8), [(caption, {"size": 16, "colour": muted})]))
        return self._done(s)

    def big_number(self, value: str, label: str, detail: str = "", background: str = "glow", title: str | None = None):
        """One number that carries the slide: the value very large in Bold, a Demi Bold label, one line."""
        s, t = self._slide(title or f"{value} {label}", background)
        strong, muted, acc = self._on(s._dark)
        t.text = value
        self._place_title(t, top=Inches(1.9), size=160, colour=strong if s._dark else self.brand.deep[0], height=Inches(2.5), line=0.9)
        lb = self._text(s, X, Inches(4.65), Inches(9), Inches(1.6),
                        [(label, {"size": 30, "weight": "semibold", "colour": strong, "after": 8})]
                        + ([(detail, {"size": 18, "colour": muted, "after": 0})] if detail else []))
        self._enter(s, t, fx="zoom")
        self._enter(s, lb)
        return self._done(s)

    def kpi(self, title: str, value: str, label: str, categories: list[str], series: dict[str, list[float]],
            kind: str = "column", number_format: str = "General", kicker: str | None = None, detail: str = ""):
        """A headline number on the left and the chart behind it on the right."""
        b = self.brand
        s, t = self._slide(title)
        strong, muted, acc = self._on(False)
        self._heading(s, t, kicker)
        lw = Inches(3.6)
        v = self._text(s, X, TOP, lw, Inches(1.3), [(value, {"size": 72, "weight": "bold", "colour": b.deep[0], "after": 0, "line": 0.95})])
        lb = self._text(s, X, TOP + Inches(1.35), lw - GUT, Inches(2.4),
                        [(label, {"size": 20, "weight": "semibold", "colour": strong, "after": 8})] + ([(detail, {"size": 16, "colour": muted, "after": 0})] if detail else []))
        self._enter(s, v, fx="zoom"); self._enter(s, lb)
        self._chart_on(s, X + lw + GUT, TOP, CW - lw - GUT, BOTTOM - TOP, categories, series, kind, number_format)
        return self._done(s)

    def rings(self, title: str, items: list[tuple[float, str, str]], kicker: str | None = None, background: str = "white"):
        """Two to four shares of a whole as rings: (value from 0 to 1, label, detail). Drawn as shapes (a
        track and an arc in the deep brand colours), so they look the same in every viewer."""
        b = self.brand
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        self._heading(s, t, kicker)
        items = items[:4]
        cw = int((CW - GUT * (len(items) - 1)) / len(items))
        d = Inches(2.2)
        thick = 0.13  # ring thickness, as a share of the diameter
        for i, (v, label, detail) in enumerate(items):
            v = max(0.0, min(1.0, v))
            x = X + i * (cw + GUT)
            card = self._panel(s, x, TOP, cw, BOTTOM - TOP)
            cx, cy = x + (cw - d) // 2, TOP + PAD + Inches(0.1)
            track = self._box(s, cx, cy, d, d, WHITE if s._dark else mix(b.primary, WHITE, 0.88), alpha=16 if s._dark else None, shape=MSO_SHAPE.DONUT)
            track.adjustments[0] = thick
            arc = None
            if v > 0:
                colour = WHITE if s._dark else b.deep[i % 3]
                if v >= 0.999:
                    arc = self._box(s, cx, cy, d, d, colour, shape=MSO_SHAPE.DONUT)
                    arc.adjustments[0] = thick
                else:
                    arc = self._box(s, cx, cy, d, d, colour, shape=MSO_SHAPE.BLOCK_ARC)
                    start = 270.0
                    end = (start + v * 360) % 360
                    arc.adjustments[0] = start * 0.6   # angles are stored in 60000ths of a degree
                    arc.adjustments[1] = end * 0.6
                    arc.adjustments[2] = thick
                self._alt(arc, f"{label}: {round(v * 100)}%")
            pct = self._text(s, cx, cy, d, d, [(f"{round(v * 100)}%", {"size": 30, "weight": "bold", "colour": strong, "align": PP_ALIGN.CENTER, "after": 0})], anchor=MSO_ANCHOR.MIDDLE)
            tx = self._text(s, x + PAD, cy + d + Inches(0.35), cw - 2 * PAD, Inches(1.3),
                            [(label, {"size": 19, "weight": "semibold", "colour": strong, "align": PP_ALIGN.CENTER, "after": 4}),
                             (detail, {"size": 15, "colour": muted, "align": PP_ALIGN.CENTER, "after": 0})])
            self._enter(s, card, track, tx); self._enter(s, arc, fx="wheel"); self._enter(s, pct, fx="fade")
        return self._done(s)

    def timeline(self, title: str, items: list[tuple[str, str, str]], kicker: str | None = None, background: str = "white",
                 current: int | None = None):
        """A plan or a history: (when, what, detail), left to right, up to five. current (0 based) marks where
        things stand: the line fills up to it, its panel is filled with the brand colour and marked Now, and
        later steps go quieter. Without current, every step is shown the same."""
        b = self.brand
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        self._heading(s, t)
        items = items[:5]
        n = len(items)
        cw = int((CW - GUT * (n - 1)) / n)
        ly = TOP + Inches(0.75)
        d = Inches(0.26)
        track = mix(WHITE, b.ink, 0.6) if s._dark else mix(b.line, WHITE, 0.2)
        fill = WHITE if s._dark else b.deep[0]
        line = self._rule(s, X + d // 2, ly, X + CW - d // 2, ly, track, 2)
        done = None
        if current is not None and current > 0:
            done = self._rule(s, X + d // 2, ly, X + min(current, n - 1) * (cw + GUT) + d // 2, ly, fill, 3)
        self._enter(s, line, fx="wipe-left"); self._enter(s, done, fx="wipe-left")
        py = ly + Inches(0.5)
        for i, (when, head, detail) in enumerate(items):
            x = X + i * (cw + GUT)
            past = current is None or i <= current
            now = current == i
            wl = self._text(s, x, TOP, cw, Inches(0.45), [(when, {"size": 17, "weight": "semibold", "colour": acc if past else muted, "after": 0})])
            if now:
                halo = self._box(s, x - Inches(0.08), ly - d // 2 - Inches(0.08), d + Inches(0.16), d + Inches(0.16), fill, alpha=22, shape=MSO_SHAPE.OVAL)
            else:
                halo = None
            dot = self._box(s, x, ly - d // 2, d, d, fill if past else (WHITE if not s._dark else self._fill_of(background)),
                            line=None if past else track, shape=MSO_SHAPE.OVAL)
            if not past:
                dot.line.width = Pt(2)
            if now:
                panel = self._box(s, x, py, cw, BOTTOM - py, b.deep[0] if not s._dark else WHITE)
                on_s, on_m = (WHITE, mix(WHITE, b.deep[0], 0.2)) if not s._dark else (b.ink, b.muted)
                tag = self._text(s, x + PAD, py + PAD, cw - 2 * PAD, Inches(0.35), [("Now", {"size": 14, "weight": "semibold", "colour": on_m, "after": 0})])
            else:
                panel = self._panel(s, x, py, cw, BOTTOM - py)
                on_s, on_m = (strong, muted) if past else (muted, muted)
                tag = None
            tx = self._text(s, x + PAD, py + PAD + (Inches(0.45) if now else 0), cw - 2 * PAD, BOTTOM - py - 2 * PAD,
                            [(head, {"size": 22, "weight": "bold" if now else "semibold", "colour": on_s, "after": 8}),
                             (detail, {"size": 16, "colour": on_m, "after": 0, "line": 1.2})])
            self._enter(s, wl, halo, dot, panel, tag, tx)
        return self._done(s)

    def table(self, title: str, headers: list[str], rows: list[list], numeric: list[int] | None = None,
              caption: str | None = None, kicker: str | None = None):
        """Up to seven rows, open on the slide: Medium muted headers over a firm rule, hairlines between rows,
        the first column in Demi Bold, numbers right aligned."""
        b, numeric = self.brand, numeric or []
        s, t = self._slide(title)
        self._heading(s, t, kicker)
        rows = rows[:7]
        avail = BOTTOM - TOP - (Inches(0.55) if caption else 0)
        rh = min(Inches(0.62), int(avail / (len(rows) + 1)))
        gf = s.shapes.add_table(len(rows) + 1, len(headers), X, TOP, CW, rh * (len(rows) + 1))
        gt = gf.table
        tblPr = gt._tbl.find(qn("a:tblPr"))
        for k in ("bandRow", "firstRow"):
            tblPr.set(k, "0")
        style = tblPr.find(qn("a:tableStyleId"))
        if style is not None:
            tblPr.remove(style)
        for r in range(len(rows) + 1):
            for c in range(len(headers)):
                cell = gt.cell(r, c)
                cell.margin_left = Inches(0 if c == 0 else 0.15)
                cell.margin_right = Inches(0 if c == len(headers) - 1 else 0.15)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.text = str(headers[c] if r == 0 else (rows[r - 1][c] if c < len(rows[r - 1]) else ""))
                tcPr = cell._tc.get_or_add_tcPr()
                for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                    ln = etree.SubElement(tcPr, qn(edge))
                    if edge != "a:lnB":
                        ln.set("w", "0")
                        etree.SubElement(ln, qn("a:noFill"))
                    else:
                        heavy = r == 0
                        ln.set("w", "19050" if heavy else "9525")
                        sf = etree.SubElement(ln, qn("a:solidFill"))
                        etree.SubElement(sf, qn("a:srgbClr")).set("val", (b.ink if heavy else b.line).lstrip("#"))
                etree.SubElement(tcPr, qn("a:noFill"))
                weight = "medium" if r == 0 else ("semibold" if c == 0 else "regular")
                self._style(cell.text_frame, 13 if r == 0 else 17, b.muted if r == 0 else b.ink, weight,
                            align=PP_ALIGN.RIGHT if c in numeric else PP_ALIGN.LEFT)
        self._enter(s, gf)
        if caption:
            self._enter(s, self._text(s, X, TOP + rh * (len(rows) + 1) + Inches(0.25), CW, Inches(0.5), [(caption, {"size": 15, "colour": b.muted})]))
        return self._done(s)

    def _chart_on(self, s, x, y, w, h, categories, series, kind, number_format):
        b = self.brand
        card = self._panel(s, x, y, w, h)
        pad = Inches(0.3)
        data = CategoryChartData()
        data.categories = categories
        for name, values in series.items():
            data.add_series(name, values)
        ct = {"column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS}[kind]
        gf = s.shapes.add_chart(ct, x + pad, y + pad, w - 2 * pad, h - 2 * pad, data)
        ch = gf.chart
        ch.has_title = False
        ch.font.size = Pt(13)
        ch.font.name = b.face("medium")[0]
        ch.font.color.rgb = _rgb(b.muted)
        ch.has_legend = len(series) > 1
        if ch.has_legend:
            ch.legend.position = XL_LEGEND_POSITION.TOP
            ch.legend.include_in_layout = False
            ch.legend.font.color.rgb = _rgb(b.ink)
        va = ch.value_axis
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = _rgb(mix(b.line, WHITE, 0.3))
        va.format.line.fill.background()
        va.tick_labels.number_format = number_format
        va.tick_labels.number_format_is_linked = False
        ch.category_axis.format.line.color.rgb = _rgb(b.line)
        ch.category_axis.tick_labels.font.color.rgb = _rgb(b.ink)
        for i, ser in enumerate(ch.series):
            colour = _rgb(b.deep[i % 3])
            if kind == "line":
                ser.format.line.color.rgb = colour
                ser.format.line.width = Pt(3)
                ser.marker.format.fill.solid()
                ser.marker.format.fill.fore_color.rgb = colour
                ser.marker.format.line.color.rgb = colour
                ser.smooth = False
            else:
                ser.format.fill.solid()
                ser.format.fill.fore_color.rgb = colour
        if kind != "line":
            ch.plots[0].gap_width = 70
            ch.plots[0].overlap = -10
        # The panel floats in, then the chart draws: columns rise from the bottom, lines run left to right.
        self._enter(s, card)
        self._enter(s, gf, fx="wipe-left" if kind == "line" else "wipe-up")

    def chart(self, title: str, categories: list[str], series: dict[str, list[float]], kind: str = "column",
              number_format: str = "General", caption: str | None = None, kicker: str | None = None,
              points: list[str] | None = None, lead: str | None = None):
        """A native, editable chart in a panel. Series take the deep brand colours in order. With a lead or
        points, the words take a column on the left."""
        b = self.brand
        s, t = self._slide(title)
        self._heading(s, t, kicker)
        side = Inches(3.8) if (points or lead) else 0
        if side:
            paras = ([(lead, {"size": 19, "weight": "medium", "colour": b.ink, "after": 14, "line": 1.2})] if lead else []) + \
                    [(f"–  {p}", {"size": 16, "colour": b.muted, "after": 8}) for p in (points or [])[:5]]
            self._enter(s, self._text(s, X, TOP, side - GUT, BOTTOM - TOP, paras))
        ch_h = BOTTOM - TOP - (Inches(0.5) if caption else 0)
        self._chart_on(s, X + side, TOP, CW - side, ch_h, categories, series, kind, number_format)
        if caption:
            self._enter(s, self._text(s, X + side, BOTTOM - Inches(0.35), CW - side, Inches(0.4), [(caption, {"size": 14, "colour": b.muted})]))
        return self._done(s)

    # =====================================================================
    # Pictures and people
    # =====================================================================
    def gallery(self, title: str, images: list | int = 4, alts: list[str] | None = None, caption: str | None = None, kicker: str | None = None):
        """Three to six photos: three side by side, four as one large and three small, five or six in a grid.
        images=4 draws four placeholders."""
        b = self.brand
        s, t = self._slide(title)
        self._heading(s, t, kicker)
        images = [True] * images if isinstance(images, int) else list(images)
        images = images[:6]
        alts = (alts or []) + [""] * 6
        n = len(images)
        bh = BOTTOM - TOP - (Inches(0.5) if caption else 0)
        if n <= 3:
            w = int((CW - GUT * (n - 1)) / n)
            frames = [(X + i * (w + GUT), TOP, w, bh) for i in range(n)]
        elif n == 4:
            big = int((CW - GUT) * 0.5)
            w = CW - big - GUT
            sh = int((bh - GUT) / 2)
            sw = int((w - GUT) / 2)
            frames = [(X, TOP, big, bh), (X + big + GUT, TOP, w, sh), (X + big + GUT, TOP + sh + GUT, sw, sh), (X + big + GUT + sw + GUT, TOP + sh + GUT, sw, sh)]
        else:
            w = int((CW - 2 * GUT) / 3)
            h = int((bh - GUT) / 2)
            frames = [(X + (i % 3) * (w + GUT), TOP + (i // 3) * (h + GUT), w, h) for i in range(n)]
        for (x, y, w, h), img, alt in zip(frames, images, alts):
            self._enter(s, self._photo(s, img, x, y, w, h, alt), fx="fade")
        if caption:
            self._enter(s, self._text(s, X, BOTTOM - Inches(0.35), CW, Inches(0.4), [(caption, {"size": 14, "colour": b.muted})]))
        return self._done(s)

    def photo(self, title: str, image=True, alt: str = "", caption: str | None = None, kicker: str | None = None):
        """A full-bleed photo with the title low on the left, over a dark fade so it always reads."""
        s, t = self._slide(title, "ink", chrome=False)
        self._photo(s, image, 0, 0, W, H, alt, radius=0)
        if image is not True and image != "placeholder":
            sc = s.shapes.add_picture(self._image("scrim", lambda p: scrim(p)), 0, 0, W, H)
            self._alt(sc, "")
        self._chrome(s, True)
        lines = max(1, -(-len(title) // 34))
        th = Inches(0.8) * lines
        bottom = Inches(6.0) if caption else Inches(6.5)
        k = None
        self._place_title(t, top=bottom - th, size=46, colour=WHITE, width=Inches(10.5), height=th, anchor=MSO_ANCHOR.BOTTOM, line=1.0)
        cp = self._text(s, X, Inches(6.3), Inches(10), Inches(0.4), [(caption, {"size": 15, "weight": "medium", "colour": mix(WHITE, self.brand.ink, 0.15), "after": 0})]) if caption else None
        sp = s.shapes._spTree
        sp.remove(t._element)
        sp.append(t._element)
        self._enter(s, k, t, fx="fade")
        self._enter(s, cp)
        return self._done(s)

    def team(self, title: str, people: list[tuple], kicker: str | None = None, background: str = "white"):
        """The people behind the work: (name, role) or (name, role, photo), three to six. Round photos
        (placeholders until you have them), the name in Demi Bold, the role in Medium."""
        s, t = self._slide(title, background)
        strong, muted, _ = self._on(s._dark)
        self._heading(s, t, kicker)
        people = people[:6]
        n = len(people)
        cols = n if n <= 4 else 3
        rows = (n + cols - 1) // cols
        cw = int((CW - GUT * (cols - 1)) / cols)
        rh = int((BOTTOM - TOP) / rows)
        d = min(Inches(2.3) if rows == 1 else Inches(1.1), cw - Inches(0.4))
        for k, person in enumerate(people):
            name, role = person[0], person[1]
            photo = person[2] if len(person) > 2 else True
            r, c = divmod(k, cols)
            x, y = X + c * (cw + GUT), TOP + r * rh + (Inches(0.3) if rows == 1 else 0)
            pic = self._photo(s, photo, x, y, d, d, name, radius=d // 2)
            tx = self._text(s, x, y + d + Inches(0.3), cw - GUT, Inches(0.9),
                            [(name, {"size": 21, "weight": "semibold", "colour": strong, "after": 2}), (role, {"size": 16, "weight": "medium", "colour": muted, "after": 0})])
            self._enter(s, pic, tx)
        return self._done(s)

    def image(self, title: str, path, alt: str, caption: str | None = None, kicker: str | None = None):
        """A picture with its whole frame showing (a chart image, a screenshot, a diagram) in a panel, fitted
        without stretching. Always give alt text. For photos, use photo, split or gallery."""
        s, t = self._slide(title)
        self._heading(s, t, kicker)
        iw, ih = _Image.open(path).size
        pad = Inches(0.3)
        maxw, maxh = CW - 2 * pad, BOTTOM - TOP - 2 * pad - (Inches(0.5) if caption else 0)
        scale = min(maxw / iw, maxh / ih)
        w, h = int(iw * scale), int(ih * scale)
        cx = X + int((CW - w - 2 * pad) / 2)
        card = self._panel(s, cx, TOP, w + 2 * pad, h + 2 * pad)
        pic = s.shapes.add_picture(str(path), cx + pad, TOP + pad, w, h)
        self._alt(pic, alt)
        self._enter(s, card, pic)
        if caption:
            self._enter(s, self._text(s, X, TOP + h + 2 * pad + Inches(0.2), CW, Inches(0.4), [(caption, {"size": 14, "colour": self.brand.muted})]))
        return self._done(s)

    def quote(self, text: str, attribution: str = "", title: str = "Quote", image=None, alt: str = "", background: str = "paper"):
        """A pull quote: a large Bold quotation mark in the brand colour, the quote in Medium, the person in
        Demi Bold and their role in Medium. The quote itself is the slide title, for the outline. With an
        image, the photo fills the left."""
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        left = Inches(5.6) if image else X
        width = W - left - X
        if image:
            self._photo(s, image, 0, 0, Inches(4.85), H, alt, radius=0)
        # The quote is the slide's title, so the outline and screen readers get the words themselves.
        t.text = text
        mark = self._text(s, left - Inches(0.04), Inches(1.15), Inches(1.5), Inches(1.0), [("“", {"size": 120, "weight": "bold", "colour": acc, "after": 0, "line": 0.75})])
        self._place_title(t, top=Inches(2.25), size=34 if image else 40, colour=strong, weight="medium", left=left, width=width, height=Inches(2.9), line=1.1)
        who, _, role = attribution.partition(",")
        q = self._text(s, left, Inches(5.35), width, Inches(1.0),
                       ([(who.strip(), {"size": 17, "weight": "semibold", "colour": strong, "after": 2})] if who else [])
                       + ([(role.strip(), {"size": 15, "weight": "medium", "colour": muted, "after": 0})] if role else [])) if attribution else None
        self._enter(s, mark, t)
        self._enter(s, q)
        return self._done(s)

    def closing(self, title: str = "Thank you", subtitle: str = "", background: str = "glow",
                contact: list[str] | None = None, image=None, alt: str = ""):
        """The last slide: a large Bold title, one line, and how to reach the people behind the deck."""
        s, t = self._slide(title, background)
        strong, muted, acc = self._on(s._dark)
        width = Inches(6.4) if image else Inches(10.5)
        if image:
            self._photo(s, image, Inches(7.6), 0, W - Inches(7.6), H, alt, radius=0)
        self._place_title(t, top=Inches(2.5), size=66, colour=strong, width=width, height=Inches(1.4), line=0.95)
        sub = self._text(s, X, Inches(3.95), width, Inches(1.0), [(subtitle, {"size": 22, "colour": muted, "after": 0})]) if subtitle else None
        ct = None
        if contact:
            ct = self._text(s, X, Inches(5.4), width, Inches(1.3),
                            [(c, {"size": 16, "weight": "semibold" if i == 0 else "medium", "colour": strong if i == 0 else muted, "after": 3}) for i, c in enumerate(contact)])
        self._enter(s, t)
        self._enter(s, sub)
        self._enter(s, ct)
        return self._done(s)

    # ---------- from an outline ----------
    def outline(self, slides: list[dict]):
        """Build from a list of dicts, the easiest shape for an agent to produce:
        {"type": "title"|"agenda"|"section"|"statement"|"bullets"|"split"|"cards"|"icon_grid"|"numbered"|
         "process"|"two_column"|"stats"|"big_number"|"kpi"|"rings"|"timeline"|"table"|"chart"|"gallery"|"photo"|
         "team"|"image"|"quote"|"closing", ..., "notes": "optional speaker notes"}"""
        for sl in slides:
            sl = dict(sl)
            kind = sl.pop("type")
            notes = sl.pop("notes", None)
            if "eyebrow" in sl:  # outlines written for 1.8.0
                sl["kicker"] = sl.pop("eyebrow")
            if "eyebrows" in sl:
                sl["labels"] = sl.pop("eyebrows")
            if kind == "two_column":
                sl["left"], sl["right"] = tuple(sl["left"]), tuple(sl["right"])
            for key in ("items", "steps", "people"):
                if key in sl and isinstance(sl[key], list):
                    sl[key] = [tuple(x) if isinstance(x, list) else x for x in sl[key]]
            getattr(self, kind)(**sl)
            if notes:
                self.notes(notes)
        return self

    def markdown(self, md: str):
        """Build from Markdown: the first # line is the title slide (the next line is its subtitle), later #
        lines are section slides, ## starts a content slide. Bullets become a bullets slide (numbered if the
        list is), a pipe table a table slide, a > line a quote slide, an image line ![alt](path) on its own a
        photo slide, and a slide with only a sentence a statement. Lines starting "Notes:" become speaker
        notes."""
        IMG = r"^!\[([^\]]*)\]\(([^)]+)\)$"
        blocks, cur = [], None
        for raw in md.replace("\r\n", "\n").split("\n"):
            line = raw.rstrip()
            m = re.match(r"^(#{1,2})\s+(.*)$", line)
            if m:
                cur = {"level": len(m.group(1)), "title": m.group(2).strip(), "lines": []}
                blocks.append(cur)
            elif cur is not None:
                cur["lines"].append(line)
        first = True
        for bl in blocks:
            lines = [l for l in bl["lines"] if l.strip()]
            notes = " ".join(l.strip()[6:].strip() for l in lines if l.strip().lower().startswith("notes:"))
            lines = [l for l in lines if not l.strip().lower().startswith("notes:")]
            img = next((re.match(IMG, l.strip()) for l in lines if re.match(IMG, l.strip())), None)
            lines = [l for l in lines if not re.match(IMG, l.strip())]
            if bl["level"] == 1:
                sub = lines[0].strip() if lines else ""
                if first:
                    self.title(bl["title"], sub, image=img.group(2) if img else None, alt=img.group(1) if img else "")
                else:
                    self.section(bl["title"], sub)
                first = False
                if notes:
                    self.notes(notes)
                continue
            table = [l for l in lines if l.strip().startswith("|")]
            quote = [l.strip().lstrip(">").strip() for l in lines if l.strip().startswith(">")]
            points = [re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", l) for l in lines if re.match(r"^\s*([-*+]|\d+[.)])\s+", l)]
            numbered = any(re.match(r"^\s*\d+[.)]\s+", l) for l in lines)
            prose = [l.strip() for l in lines if l not in table and not l.strip().startswith(">") and not re.match(r"^\s*([-*+]|\d+[.)])\s+", l)]
            if len(table) >= 3:
                head = [c.strip() for c in table[0].strip().strip("|").split("|")]
                aligns = [c.strip() for c in table[1].strip().strip("|").split("|")]
                rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table[2:]]
                numeric = [k for k, a in enumerate(aligns) if a.endswith(":") and not a.startswith(":")]
                self.table(bl["title"], head, rows, numeric, caption=" ".join(prose) or None)
            elif quote:
                text = " ".join(quote)
                m2 = re.match(r"^(.*?)\s+[—-]{1,2}\s+(.*)$", text)
                self.quote(m2.group(1) if m2 else text, m2.group(2) if m2 else "", title=bl["title"],
                           image=img.group(2) if img else None, alt=img.group(1) if img else "")
            elif img and not points:
                self.photo(bl["title"], img.group(2), alt=img.group(1), caption=" ".join(prose) or None)
            elif not points and prose:
                self.statement(" ".join(prose), kicker=bl["title"], title=bl["title"])
            else:
                self.bullets(bl["title"], points, lead=" ".join(prose) or None, numbered=numbered,
                             image=img.group(2) if img else None, alt=img.group(1) if img else "")
            if notes:
                self.notes(notes)
        return self

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.prs.core_properties.title = next((sl.shapes.title.text for sl in self.prs.slides if sl.shapes.title is not None), self.brand.name)
        self.prs.core_properties.author = self.brand.name
        if self.brand.tracking:
            apply_tracking(self.prs, self.brand.tracking, self.brand.mono_font)
        self.prs.save(path)
        return path


def apply_tracking(prs, em: float, mono: str = "Consolas") -> None:
    """Letter spacing for everything in the brand font: em x font size on every run that has a size.
    PowerPoint measures both in hundredths of a point, so spc = em x sz. Mono (code) text keeps normal spacing."""
    from pptx.oxml.ns import qn
    tags = (qn("a:rPr"), qn("a:defRPr"), qn("a:endParaRPr"))
    roots = [s.element for s in prs.slides] + [l.element for l in prs.slide_layouts] + [prs.slide_master.element]
    for root in roots:
        for el in root.iter(*tags):
            sz = el.get("sz")
            latin = el.find(qn("a:latin"))
            if sz is None or (latin is not None and latin.get("typeface") == mono):
                continue
            el.set("spc", str(round(em * int(sz))))
