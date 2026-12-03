"""Brand-themed PowerPoint decks for agents, in the look of the BrandOS app: a light aura background,
large medium-weight type, white featured surfaces with soft shadows, glass rows and stat boxes.

    from brandos_slides import BrandDeck, load_brand
    deck = BrandDeck(load_brand("brand.json"))
    deck.title("Q3 revenue", "Finance reporting agent")
    deck.stats("Q3 at a glance", [("$11.6M", "Revenue"), ("+3.8%", "vs Q2")])
    deck.save("q3.pptx")

Every slide has a real title (for the outline and screen readers), 16:9, and the brand's colours and fonts
are also written into the theme, so slides people add by hand pick up the brand too.
"""
from __future__ import annotations

import re
import tempfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from .brand import WHITE, Brand, aura, mix, surface

W, H = Inches(13.333), Inches(7.5)
X = Inches(0.75)         # side margin
CW = W - 2 * X           # content width
TOP = Inches(1.85)       # content starts under the title
BOTTOM = Inches(6.75)    # content ends above the footer
TITLE_ONLY = 5
DARK = ("gradient", "primary", "secondary", "accent", "blend", "night")


def _rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#").upper())


class BrandDeck:
    def __init__(self, brand: Brand, footer: str | None = None):
        self.brand = brand
        self.footer_text = footer if footer is not None else brand.name
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = W, H
        self._tmp = Path(tempfile.mkdtemp(prefix="brandos-slides-"))
        self._img: dict[str, Path] = {}
        self._sections = 0
        self._theme()

    # ---------- setup ----------
    def _theme(self) -> None:
        """Write brand colours and fonts into the theme, so anything added by hand is on brand."""
        b = self.brand
        part = self.prs.slide_master.part.part_related_by(RT.THEME)
        xml = etree.fromstring(part.blob)
        ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
        colours = {"dk1": b.ink, "lt1": WHITE, "dk2": b.deep[0], "lt2": b.tint,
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
        for which, face in (("majorFont", b.face("medium")[0]), ("minorFont", b.face("regular")[0])):
            latin = xml.find(f".//a:fontScheme/a:{which}/a:latin", ns)
            if latin is not None:
                latin.set("typeface", face)
        part._blob = etree.tostring(xml, xml_declaration=True, encoding="UTF-8", standalone=True)

    def _image(self, key: str, make) -> str:
        if key not in self._img:
            self._img[key] = make(self._tmp / f"{key}.png")
        return str(self._img[key])

    def _background(self, s, kind: str, strength: float = 1.0):
        if kind in DARK:
            path = self._image("bg-" + kind, lambda p: surface(self.brand, kind, p))
        else:
            path = self._image(f"aura-{strength}", lambda p: aura(self.brand, p, strength=strength))
        pic = s.shapes.add_picture(path, 0, 0, W, H)
        self._alt(pic, "")
        s.shapes._spTree.remove(pic._element)
        s.shapes._spTree.insert(2, pic._element)

    def _slide(self, title: str, background: str = "aura", strength: float = 0.8):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[TITLE_ONLY])
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx != 0:
                ph._element.getparent().remove(ph._element)
        self._background(s, background, strength)
        t = s.shapes.title
        t.text = title
        return s, t

    @staticmethod
    def _alt(shape, text: str) -> None:
        cNvPr = shape._element.find(".//" + qn("p:cNvPr"))
        if cNvPr is not None:
            cNvPr.set("descr", text)
            if not text:
                cNvPr.set("title", "Decorative")

    def _face(self, run, weight, font=None) -> None:
        """weight: False/"regular", True/"semibold", "medium" or "bold"."""
        if font:
            run.font.name, run.font.bold = font, weight not in (False, "regular")
            return
        w = {False: "regular", True: "semibold"}.get(weight, weight)
        name, flag = self.brand.face(w)
        run.font.name, run.font.bold = name, flag

    def _style(self, tf, size: float, colour: str, weight=False, align=None) -> None:
        for p in tf.paragraphs:
            if align is not None:
                p.alignment = align
            for r in p.runs:
                r.font.size = Pt(size)
                r.font.color.rgb = _rgb(colour)
                self._face(r, weight)

    def _place_title(self, t, top=Inches(0.6), size=32, colour=None, left=X, width=CW, height=Inches(1.0), weight="medium"):
        t.left, t.top, t.width, t.height = left, top, width, height
        tf = t.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        self._style(tf, size, colour or self.brand.ink, weight, align=PP_ALIGN.LEFT)
        for p in tf.paragraphs:
            p.line_spacing = 0.95

    def _footer(self, s, dark: bool = False) -> None:
        b = self.brand
        colour = WHITE if dark else b.muted
        n = len(self.prs.slides)
        for text, left, width, align in ((self.footer_text, X, Inches(6), PP_ALIGN.LEFT), (str(n), W - X - Inches(1), Inches(1), PP_ALIGN.RIGHT)):
            tb = s.shapes.add_textbox(left, Inches(6.98), width, Inches(0.3))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_right = 0
            tf.text = text
            self._style(tf, 11, colour, "medium" if align == PP_ALIGN.LEFT else False, align=align)

    def _text(self, s, left, top, width, height, paragraphs: list[tuple[str, dict]], anchor=MSO_ANCHOR.TOP):
        tb = s.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for i, (text, o) in enumerate(paragraphs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            self._runs(p, text, o.get("size", 20), o.get("colour", self.brand.ink), o.get("weight", False))
            p.space_after = Pt(o.get("after", 10))
            p.alignment = o.get("align", PP_ALIGN.LEFT)
            if o.get("line"):
                p.line_spacing = o["line"]
        return tb

    _INLINE = re.compile(r"(\*\*[^*]+\*\*)")

    def _runs(self, p, text, size, colour, weight=False):
        for part in self._INLINE.split(text):
            if not part:
                continue
            r = p.add_run()
            strong = part.startswith("**") and part.endswith("**")
            r.text = part[2:-2] if strong else part
            r.font.size = Pt(size)
            r.font.color.rgb = _rgb(colour)
            self._face(r, "semibold" if strong else weight)

    def _card(self, s, x, y, w, h, glass: bool = False, radius: float = 0.07):
        """A featured surface (solid white, soft shadow) or a glass row (translucent white, hairline edge)."""
        shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        shp.adjustments[0] = radius
        st = shp._element.find(qn("p:style"))
        if st is not None:
            shp._element.remove(st)
        spPr = shp._element.spPr
        for tag in ("a:solidFill", "a:noFill", "a:ln", "a:effectLst"):
            for el in spPr.findall(qn(tag)):
                spPr.remove(el)
        fill = etree.SubElement(spPr, qn("a:solidFill"))
        clr = etree.SubElement(fill, qn("a:srgbClr"))
        clr.set("val", "FFFFFF")
        if glass:
            etree.SubElement(clr, qn("a:alpha")).set("val", "62000")
        ln = etree.SubElement(spPr, qn("a:ln"))
        ln.set("w", "9525")
        lf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(lf, qn("a:srgbClr")).set("val", mix(self.brand.line, WHITE, 0.3 if glass else 0.5).lstrip("#"))
        eff = etree.SubElement(spPr, qn("a:effectLst"))
        if not glass:
            sh = etree.SubElement(eff, qn("a:outerShdw"))
            for k, v in (("blurRad", "254000"), ("dist", "38100"), ("dir", "5400000"), ("algn", "t"), ("rotWithShape", "0")):
                sh.set(k, v)
            c = etree.SubElement(sh, qn("a:srgbClr"))
            c.set("val", self.brand.ink.lstrip("#"))
            etree.SubElement(c, qn("a:alpha")).set("val", "9000")
        self._alt(shp, "")
        return shp

    def _hairline(self, s, x1, y1, x2, y2, colour=None):
        ln = s.shapes.add_connector(1, x1, y1, x2, y2)
        ln.line.color.rgb = _rgb(colour or self.brand.line)
        ln.line.width = Pt(0.75)
        return ln

    def notes(self, text: str):
        """Speaker notes for the last slide."""
        self.prs.slides[-1].notes_slide.notes_text_frame.text = text
        return self

    def _wordmark(self, s, dark: bool) -> None:
        b = self.brand
        if (b.logo_on_dark if dark else b.logo):
            pic = s.shapes.add_picture(str(b.logo_on_dark if dark else b.logo), X, Inches(0.6), height=Inches(0.4))
            self._alt(pic, b.name)
        else:
            self._text(s, X, Inches(0.62), Inches(6), Inches(0.5), [(b.name, {"size": 18, "weight": "bold", "colour": WHITE if dark else b.deep[0]})])

    # ---------- slide types ----------
    def title(self, title: str, subtitle: str = "", meta: str = "", background: str = "aura"):
        """The opening slide: the app's hero. An eyebrow, a large title, a meta line."""
        dark = background in DARK
        s, t = self._slide(title, background, 1.7)
        self._wordmark(s, dark)
        if subtitle:
            self._text(s, X, Inches(2.35), Inches(10), Inches(0.5), [(subtitle, {"size": 20, "weight": "semibold", "colour": WHITE if dark else self.brand.deep[0]})])
        self._place_title(t, top=Inches(2.9), size=60, colour=WHITE if dark else None, width=Inches(11), height=Inches(2.2))
        if meta:
            self._text(s, X, Inches(6.55), Inches(10), Inches(0.4), [(meta, {"size": 14, "colour": WHITE if dark else self.brand.muted})])
        return self

    def section(self, title: str, subtitle: str = "", background: str = "aura"):
        """A section opener. Sections are numbered, because the order of a deck is real."""
        self._sections += 1
        dark = background in DARK
        s, t = self._slide(title, background, 1.7)
        self._text(s, X, Inches(2.5), Inches(4), Inches(0.5), [(f"{self._sections:02d}", {"size": 20, "weight": "semibold", "colour": WHITE if dark else self.brand.deep[0]})])
        self._place_title(t, top=Inches(3.0), size=48, colour=WHITE if dark else None, width=Inches(11), height=Inches(1.4))
        if subtitle:
            self._text(s, X, Inches(4.35), Inches(10), Inches(1), [(subtitle, {"size": 22, "colour": WHITE if dark else self.brand.muted})])
        return self

    def bullets(self, title: str, points: list[str], lead: str | None = None):
        """Up to five points as glass rows. A lead line, if given, is the one sentence that matters most."""
        b = self.brand
        s, t = self._slide(title)
        self._place_title(t)
        self._footer(s)
        y = TOP
        if lead:
            self._text(s, X, y, Inches(11), Inches(0.6), [(lead, {"size": 22, "colour": b.muted})])
            y += Inches(0.8)
        points = points[:5]
        rh, gap = Inches(0.72), Inches(0.16)
        for p in points:
            self._card(s, X, y, Inches(10.4), rh, glass=True, radius=0.28)
            self._text(s, X + Inches(0.32), y, Inches(9.8), rh, [(p, {"size": 20, "after": 0})], anchor=MSO_ANCHOR.MIDDLE)
            y += rh + gap
        return self

    def two_column(self, title: str, left: tuple[str, list[str]], right: tuple[str, list[str]]):
        """Two featured surfaces side by side, each with a heading and up to five points."""
        s, t = self._slide(title)
        self._place_title(t)
        self._footer(s)
        gap = Inches(0.4)
        colw = int((CW - gap) / 2)
        n = max(min(len(left[1]), 5), min(len(right[1]), 5))
        bh = min(BOTTOM - TOP - Inches(0.2), Inches(1.6) + Inches(0.6) * n)
        for i, (head, points) in enumerate((left, right)):
            x = X + i * (colw + gap)
            self._card(s, x, TOP, colw, bh)
            pad = Inches(0.45)
            self._text(s, x + pad, TOP + pad, colw - 2 * pad, bh - 2 * pad,
                       [(head, {"size": 22, "weight": "semibold", "after": 14})]
                       + [(f"•  {p}", {"size": 18, "after": 10, "colour": self.brand.ink}) for p in points[:5]])
        return self

    def stats(self, title: str, items: list[tuple[str, str]], caption: str | None = None):
        """Stat boxes: two to four big numbers, each on its own featured surface. Never a strip divided by hairlines."""
        b = self.brand
        s, t = self._slide(title)
        self._place_title(t)
        self._footer(s)
        items = items[:4]
        gap = Inches(0.35)
        bw = int((CW - gap * (len(items) - 1)) / len(items))
        y, h = TOP + Inches(0.35), Inches(2.3)
        for i, (value, label) in enumerate(items):
            x = X + i * (bw + gap)
            self._card(s, x, y, bw, h, radius=0.08)
            pad = Inches(0.4)
            self._text(s, x + pad, y, bw - 2 * pad, h,
                       [(value, {"size": 60 if len(items) < 4 else 48, "weight": "medium", "after": 4, "line": 0.9}),
                        (label, {"size": 18, "colour": b.muted, "after": 0})], anchor=MSO_ANCHOR.MIDDLE)
        if caption:
            self._text(s, X, y + h + Inches(0.4), CW, Inches(0.8), [(caption, {"size": 18, "colour": b.muted})])
        return self

    def table(self, title: str, headers: list[str], rows: list[list], numeric: list[int] | None = None, caption: str | None = None):
        """Up to seven rows on a featured surface: a muted header over a firm rule, hairlines between rows."""
        b, numeric = self.brand, numeric or []
        s, t = self._slide(title)
        self._place_title(t)
        self._footer(s)
        rows = rows[:7]
        rh = Inches(0.56)
        pad = Inches(0.35)
        th = rh * (len(rows) + 1)
        self._card(s, X, TOP, CW, th + 2 * pad)
        gt = s.shapes.add_table(len(rows) + 1, len(headers), X + pad, TOP + pad, CW - 2 * pad, th).table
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
                    last = r == len(rows)
                    if edge in ("a:lnL", "a:lnR", "a:lnT") or last:
                        ln.set("w", "0")
                        etree.SubElement(ln, qn("a:noFill"))
                    else:
                        heavy = r == 0
                        ln.set("w", "15875" if heavy else "9525")
                        sf = etree.SubElement(ln, qn("a:solidFill"))
                        etree.SubElement(sf, qn("a:srgbClr")).set("val", (b.ink if heavy else b.line).lstrip("#"))
                etree.SubElement(tcPr, qn("a:noFill"))
                self._style(cell.text_frame, 14 if r == 0 else 17, b.muted if r == 0 else b.ink, "medium" if r == 0 else False,
                            align=PP_ALIGN.RIGHT if c in numeric else PP_ALIGN.LEFT)
        if caption:
            self._text(s, X, TOP + th + 2 * pad + Inches(0.25), CW, Inches(0.6), [(caption, {"size": 16, "colour": b.muted})])
        return self

    def chart(self, title: str, categories: list[str], series: dict[str, list[float]], kind: str = "column",
              number_format: str = "General", caption: str | None = None):
        """A native, editable chart on a featured surface. Series take the deep brand colours in order."""
        b = self.brand
        s, t = self._slide(title)
        self._place_title(t)
        self._footer(s)
        ch_h = BOTTOM - TOP - (Inches(0.55) if caption else 0)
        self._card(s, X, TOP, CW, ch_h)
        pad = Inches(0.35)
        data = CategoryChartData()
        data.categories = categories
        for name, values in series.items():
            data.add_series(name, values)
        ct = {"column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS}[kind]
        ch = s.shapes.add_chart(ct, X + pad, TOP + pad, CW - 2 * pad, ch_h - 2 * pad, data).chart
        ch.font.size = Pt(14)
        ch.font.name = b.face("regular")[0]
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
        if caption:
            self._text(s, X, BOTTOM - Inches(0.4), CW, Inches(0.5), [(caption, {"size": 15, "colour": b.muted})])
        return self

    def quote(self, text: str, attribution: str = "", title: str = "Quote"):
        """A pull quote on the aura. The slide title stays for the outline, set as a small eyebrow."""
        b = self.brand
        s, t = self._slide(title, strength=1.4)
        self._place_title(t, size=18, colour=b.deep[0], weight="semibold", top=Inches(1.6))
        self._footer(s)
        self._text(s, X, Inches(2.3), Inches(11), Inches(3.2),
                   [(f"“{text}”", {"size": 44, "weight": "medium", "after": 22, "line": 1.0})]
                   + ([(attribution, {"size": 20, "colour": b.muted})] if attribution else []))
        return self

    def image(self, title: str, path: str | Path, alt: str, caption: str | None = None):
        """A picture on a featured surface, fitted without stretching. Always give alt text."""
        from PIL import Image as _I
        s, t = self._slide(title)
        self._place_title(t)
        self._footer(s)
        iw, ih = _I.open(path).size
        pad = Inches(0.35)
        maxw, maxh = CW - 2 * pad, BOTTOM - TOP - 2 * pad - (Inches(0.55) if caption else 0)
        scale = min(maxw / iw, maxh / ih)
        w, h = int(iw * scale), int(ih * scale)
        cx = X + int((CW - w - 2 * pad) / 2)
        self._card(s, cx, TOP, w + 2 * pad, h + 2 * pad)
        pic = s.shapes.add_picture(str(path), cx + pad, TOP + pad, w, h)
        self._alt(pic, alt)
        if caption:
            self._text(s, X, TOP + h + 2 * pad + Inches(0.2), CW, Inches(0.5), [(caption, {"size": 15, "colour": self.brand.muted})])
        return self

    def closing(self, title: str = "Thank you", subtitle: str = "", background: str = "aura"):
        dark = background in DARK
        s, t = self._slide(title, background, 1.7)
        self._wordmark(s, dark)
        self._place_title(t, top=Inches(2.8), size=60, colour=WHITE if dark else None, width=Inches(11), height=Inches(1.3))
        if subtitle:
            self._text(s, X, Inches(4.2), Inches(10.5), Inches(1.2), [(subtitle, {"size": 22, "colour": WHITE if dark else self.brand.muted})])
        return self

    # ---------- from an outline ----------
    def outline(self, slides: list[dict]):
        """Build from a list of dicts, the easiest shape for an agent to produce:
        {"type": "title"|"section"|"bullets"|"two_column"|"stats"|"table"|"chart"|"quote"|"image"|"closing", ...,
         "notes": "optional speaker notes"}"""
        for sl in slides:
            sl = dict(sl)
            kind = sl.pop("type")
            notes = sl.pop("notes", None)
            if kind == "two_column":
                sl["left"], sl["right"] = tuple(sl["left"]), tuple(sl["right"])
            if kind == "stats":
                sl["items"] = [tuple(x) for x in sl["items"]]
            getattr(self, kind)(**sl)
            if notes:
                self.notes(notes)
        return self

    def markdown(self, md: str):
        """Build from Markdown: the first # line is the title slide (the next line is its subtitle),
        later # lines are section slides, ## starts a content slide. Bullets become a bullets slide,
        a pipe table a table slide, a > line a quote slide. Lines starting "Notes:" become speaker notes."""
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
            if bl["level"] == 1:
                sub = lines[0].strip() if lines else ""
                self.title(bl["title"], sub) if first else self.section(bl["title"], sub)
                first = False
            else:
                table = [l for l in lines if l.strip().startswith("|")]
                quote = [l.strip().lstrip(">").strip() for l in lines if l.strip().startswith(">")]
                points = [re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", l) for l in lines if re.match(r"^\s*([-*+]|\d+[.)])\s+", l)]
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
                    self.quote(m2.group(1) if m2 else text, m2.group(2) if m2 else "", title=bl["title"])
                else:
                    self.bullets(bl["title"], points, lead=" ".join(prose) or None)
            if notes:
                self.notes(notes)
        return self

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.prs.core_properties.title = next((sl.shapes.title.text for sl in self.prs.slides if sl.shapes.title is not None), self.brand.name)
        self.prs.core_properties.author = self.brand.name
        self.prs.save(path)
        return path
