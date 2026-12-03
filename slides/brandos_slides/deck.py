"""Brand-themed PowerPoint decks for agents.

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

from .brand import WHITE, Brand, gradient_bar, letter_mark, mix, surface

W, H = Inches(13.333), Inches(7.5)
X = Inches(0.7)          # side margin
CW = W - 2 * X           # content width
TOP = Inches(1.75)       # content starts under the title
BOTTOM = Inches(6.7)     # content ends above the footer
TITLE_ONLY = 5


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
                   "hlink": b.heading, "folHlink": b.heading}
        for name, value in colours.items():
            el = xml.find(f".//a:clrScheme/a:{name}", ns)
            if el is None:
                continue
            for child in list(el):
                el.remove(child)
            srgb = etree.SubElement(el, qn("a:srgbClr"))
            srgb.set("val", value.lstrip("#"))
        for which, face in (("majorFont", b.heading_font), ("minorFont", b.font)):
            latin = xml.find(f".//a:fontScheme/a:{which}/a:latin", ns)
            if latin is not None:
                latin.set("typeface", face)
        part._blob = etree.tostring(xml, xml_declaration=True, encoding="UTF-8", standalone=True)

    def _image(self, key: str, make) -> str:
        if key not in self._img:
            self._img[key] = make(self._tmp / f"{key}.png")
        return str(self._img[key])

    def _slide(self, title: str, dark: bool = False, background: str | None = None):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[TITLE_ONLY])
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx != 0:
                ph._element.getparent().remove(ph._element)
        if background:
            pic = s.shapes.add_picture(self._image("bg-" + background, lambda p: surface(self.brand, background, p)), 0, 0, W, H)
            self._alt(pic, "")
            s.shapes._spTree.remove(pic._element)
            s.shapes._spTree.insert(2, pic._element)
        t = s.shapes.title
        t.text = title
        return s, t

    @staticmethod
    def _flat(shape, fill: str) -> None:
        """Solid fill, no outline, no theme shadow."""
        shape.fill.solid()
        shape.fill.fore_color.rgb = _rgb(fill)
        shape.line.fill.background()
        st = shape._element.find(qn("p:style"))
        if st is not None:
            shape._element.remove(st)

    @staticmethod
    def _alt(shape, text: str) -> None:
        cNvPr = shape._element.find(".//" + qn("p:cNvPr"))
        if cNvPr is not None:
            cNvPr.set("descr", text)
            if not text:
                cNvPr.set("title", "Decorative")

    def _style(self, tf, size: float, colour: str, bold: bool = False, font: str | None = None, align=None) -> None:
        for p in tf.paragraphs:
            if align is not None:
                p.alignment = align
            for r in p.runs:
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.color.rgb = _rgb(colour)
                r.font.name = font or self.brand.font

    def _place_title(self, t, top=Inches(0.55), size=30, colour=None, left=X, width=CW, height=Inches(1.0), font=None):
        t.left, t.top, t.width, t.height = left, top, width, height
        tf = t.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = 0
        self._style(tf, size, colour or self.brand.ink, bold=True, font=font or self.brand.heading_font, align=PP_ALIGN.LEFT)

    def _chrome(self, s) -> None:
        """Content slides: thin gradient bar along the top, brand name and slide number at the bottom."""
        b = self.brand
        bar = s.shapes.add_picture(self._image("bar", lambda p: gradient_bar(b, p)), 0, 0, W, Inches(0.08))
        self._alt(bar, "")
        n = len(self.prs.slides)
        for text, left, align in ((self.footer_text, X, PP_ALIGN.LEFT), (str(n), W - X - Inches(1), PP_ALIGN.RIGHT)):
            tb = s.shapes.add_textbox(left, Inches(6.95), Inches(6) if align == PP_ALIGN.LEFT else Inches(1), Inches(0.3))
            tb.text_frame.text = text
            tb.text_frame.word_wrap = True
            tb.text_frame.margin_left = tb.text_frame.margin_right = 0
            self._style(tb.text_frame, 11, b.muted, align=align)

    def _text(self, s, left, top, width, height, paragraphs: list[tuple[str, dict]]):
        tb = s.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = 0
        for i, (text, o) in enumerate(paragraphs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            self._runs(p, text, o.get("size", 20), o.get("colour", self.brand.ink), o.get("bold", False), o.get("font"))
            p.space_after = Pt(o.get("after", 10))
            p.alignment = o.get("align", PP_ALIGN.LEFT)
            if o.get("bullet"):
                self._bullet(p, o.get("colour_bullet", self.brand.deep[0]))
        return tb

    _INLINE = re.compile(r"(\*\*[^*]+\*\*)")

    def _runs(self, p, text, size, colour, bold=False, font=None):
        for part in self._INLINE.split(text):
            if not part:
                continue
            r = p.add_run()
            strong = part.startswith("**") and part.endswith("**")
            r.text = part[2:-2] if strong else part
            r.font.size = Pt(size)
            r.font.bold = bold or strong
            r.font.color.rgb = _rgb(colour)
            r.font.name = font or self.brand.font

    @staticmethod
    def _bullet(p, colour: str) -> None:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(0.32)))
        pPr.set("indent", str(-Inches(0.32)))
        for tag in ("a:buNone", "a:buChar", "a:buClr"):
            for el in pPr.findall(qn(tag)):
                pPr.remove(el)
        clr = etree.SubElement(pPr, qn("a:buClr"))
        etree.SubElement(clr, qn("a:srgbClr")).set("val", colour.lstrip("#"))
        ch = etree.SubElement(pPr, qn("a:buChar"))
        ch.set("char", "•")

    def notes(self, text: str):
        """Speaker notes for the last slide."""
        self.prs.slides[-1].notes_slide.notes_text_frame.text = text
        return self

    # ---------- slide types ----------
    def title(self, title: str, subtitle: str = "", meta: str = "", background: str = "gradient"):
        s, t = self._slide(title, background=background)
        mark = s.shapes.add_picture(self._image("mark-dark", lambda p: letter_mark(self.brand, p, on_dark=True)), X, Inches(0.7), Inches(0.6), Inches(0.6))
        self._alt(mark, self.brand.name)
        self._place_title(t, top=Inches(2.55), size=48, colour=WHITE, width=Inches(10.5), height=Inches(1.9))
        t.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
        paras = []
        if subtitle:
            paras.append((subtitle, {"size": 22, "colour": WHITE, "after": 6}))
        if paras:
            self._text(s, X, Inches(4.55), Inches(10.5), Inches(1.2), paras)
        if meta:
            self._text(s, X, Inches(6.55), Inches(10), Inches(0.4), [(meta, {"size": 13, "colour": WHITE})])
        return self

    def section(self, title: str, subtitle: str = "", background: str = "primary"):
        """A section opener. Sections are numbered, because the order of a deck is real."""
        self._sections += 1
        s, t = self._slide(title, background=background)
        self._text(s, X, Inches(2.3), Inches(3), Inches(0.5), [(f"{self._sections:02d}", {"size": 18, "colour": WHITE, "bold": True})])
        self._place_title(t, top=Inches(2.85), size=42, colour=WHITE, width=Inches(10.5), height=Inches(1.4))
        if subtitle:
            self._text(s, X, Inches(4.3), Inches(10), Inches(1), [(subtitle, {"size": 20, "colour": WHITE})])
        return self

    def bullets(self, title: str, points: list[str], lead: str | None = None):
        """Up to five points. A lead line, if given, is the one sentence that matters most."""
        s, t = self._slide(title)
        self._place_title(t)
        self._chrome(s)
        paras = []
        if lead:
            paras.append((lead, {"size": 24, "bold": True, "colour": self.brand.heading, "after": 18}))
        paras += [(p, {"size": 20, "bullet": True, "after": 12}) for p in points[:6]]
        self._text(s, X, TOP, Inches(10.8), BOTTOM - TOP, paras)
        return self

    def two_column(self, title: str, left: tuple[str, list[str]], right: tuple[str, list[str]]):
        s, t = self._slide(title)
        self._place_title(t)
        self._chrome(s)
        gap = Inches(0.6)
        colw = int((CW - gap) / 2)
        for i, (head, points) in enumerate((left, right)):
            x = X + i * (colw + gap)
            n = min(len(points), 5)
            bh = min(BOTTOM - TOP - Inches(0.2), Inches(1.5) + Inches(0.62) * n)
            box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, TOP, colw, bh)
            box.adjustments[0] = 0.04
            self._flat(box, self.brand.tint)
            pad = Inches(0.4)
            self._text(s, x + pad, TOP + pad, colw - 2 * pad, BOTTOM - TOP - 2 * pad,
                       [(head, {"size": 22, "bold": True, "colour": self.brand.heading, "after": 14, "font": self.brand.heading_font})]
                       + [(p, {"size": 18, "bullet": True, "after": 10}) for p in points[:5]])
        return self

    def stats(self, title: str, items: list[tuple[str, str]], caption: str | None = None):
        """Two to four headline numbers on deep brand colours: primary, secondary, accent, then primary."""
        s, t = self._slide(title)
        self._place_title(t)
        self._chrome(s)
        items = items[:4]
        gap = Inches(0.3)
        tw = int((CW - gap * (len(items) - 1)) / len(items))
        th = Inches(2.6)
        y = TOP + Inches(0.6)
        for i, (value, label) in enumerate(items):
            x = X + i * (tw + gap)
            tile = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, tw, th)
            tile.adjustments[0] = 0.05
            self._flat(tile, self.brand.deep[i % 3])
            pad = Inches(0.35)
            self._text(s, x + pad, y + Inches(0.5), tw - 2 * pad, th - Inches(0.7),
                       [(value, {"size": 54 if len(items) < 4 else 44, "bold": True, "colour": WHITE, "after": 4, "font": self.brand.heading_font}),
                        (label, {"size": 18, "colour": WHITE})])
        if caption:
            self._text(s, X, y + th + Inches(0.45), CW, Inches(0.8), [(caption, {"size": 16, "colour": self.brand.muted})])
        return self

    def table(self, title: str, headers: list[str], rows: list[list], numeric: list[int] | None = None, caption: str | None = None):
        """Up to seven rows. Header in the deep primary with white text, quiet zebra rows, numbers right aligned."""
        b, numeric = self.brand, numeric or []
        s, t = self._slide(title)
        self._place_title(t)
        self._chrome(s)
        rows = rows[:7]
        rh = Inches(0.55)
        gt = s.shapes.add_table(len(rows) + 1, len(headers), X, TOP, CW, rh * (len(rows) + 1)).table
        tblPr = gt._tbl.find(qn("a:tblPr"))
        for k in ("bandRow", "firstRow"):
            tblPr.set(k, "0")
        style = tblPr.find(qn("a:tableStyleId"))
        if style is not None:
            tblPr.remove(style)
        for r in range(len(rows) + 1):
            for c in range(len(headers)):
                cell = gt.cell(r, c)
                cell.fill.solid()
                cell.fill.fore_color.rgb = _rgb(b.deep[0] if r == 0 else (b.tint if r % 2 == 0 else WHITE))
                cell.margin_left = cell.margin_right = Inches(0.15)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                text = str(headers[c] if r == 0 else (rows[r - 1][c] if c < len(rows[r - 1]) else ""))
                cell.text = text
                tcPr = cell._tc.get_or_add_tcPr()
                for edge in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                    ln = etree.SubElement(tcPr, qn(edge))
                    if edge in ("a:lnL", "a:lnR"):
                        ln.set("w", "0")
                        etree.SubElement(ln, qn("a:noFill"))
                    else:
                        ln.set("w", "9525")
                        sf = etree.SubElement(ln, qn("a:solidFill"))
                        etree.SubElement(sf, qn("a:srgbClr")).set("val", b.line.lstrip("#"))
                # tcPr children must come before the cell fill; move the fill to the end
                for f in tcPr.findall(qn("a:solidFill")):
                    tcPr.remove(f)
                    tcPr.append(f)
                self._style(cell.text_frame, 16, WHITE if r == 0 else b.ink, bold=(r == 0),
                            align=PP_ALIGN.RIGHT if c in numeric else PP_ALIGN.LEFT)
        if caption:
            self._text(s, X, TOP + rh * (len(rows) + 1) + Inches(0.25), CW, Inches(0.6), [(caption, {"size": 14, "colour": b.muted})])
        return self

    def chart(self, title: str, categories: list[str], series: dict[str, list[float]], kind: str = "column",
              number_format: str = "General", caption: str | None = None):
        """A native, editable chart. Series take the deep brand colours in order. kind: column, bar or line."""
        b = self.brand
        s, t = self._slide(title)
        self._place_title(t)
        self._chrome(s)
        data = CategoryChartData()
        data.categories = categories
        for name, values in series.items():
            data.add_series(name, values)
        ct = {"column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS}[kind]
        gh = BOTTOM - TOP - (Inches(0.6) if caption else 0)
        ch = s.shapes.add_chart(ct, X, TOP, CW, gh, data).chart
        ch.font.size = Pt(14)
        ch.font.name = b.font
        ch.font.color.rgb = _rgb(b.ink)
        ch.has_legend = len(series) > 1
        if ch.has_legend:
            ch.legend.position = XL_LEGEND_POSITION.TOP
            ch.legend.include_in_layout = False
        va = ch.value_axis
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = _rgb(b.line)
        va.format.line.fill.background()
        va.tick_labels.number_format = number_format
        va.tick_labels.number_format_is_linked = False
        ch.category_axis.format.line.color.rgb = _rgb(b.line)
        for i, ser in enumerate(ch.series):
            colour = _rgb(b.deep[i % 3])
            if kind == "line":
                ser.format.line.color.rgb = colour
                ser.format.line.width = Pt(3)
                ser.marker.format.fill.solid()
                ser.marker.format.fill.fore_color.rgb = colour
                ser.smooth = False
            else:
                ser.format.fill.solid()
                ser.format.fill.fore_color.rgb = colour
        if kind != "line":
            ch.plots[0].gap_width = 60
        if caption:
            self._text(s, X, BOTTOM - Inches(0.45), CW, Inches(0.5), [(caption, {"size": 14, "colour": b.muted})])
        return self

    def quote(self, text: str, attribution: str = "", title: str = "Quote"):
        """A pull quote on the quiet brand tint. The slide title is kept for the outline but placed off the slide's visual focus."""
        b = self.brand
        s, t = self._slide(title)
        bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
        self._flat(bg, b.tint)
        s.shapes._spTree.remove(bg._element)
        s.shapes._spTree.insert(2, bg._element)
        self._place_title(t, size=16, colour=b.muted, font=b.font)
        self._chrome(s)
        self._text(s, Inches(1.2), Inches(1.9), Inches(10.6), Inches(3.4),
                   [(f"“{text}”", {"size": 34, "bold": True, "colour": b.heading, "font": b.heading_font, "after": 18})]
                   + ([(attribution, {"size": 18, "colour": b.muted})] if attribution else []))
        return self

    def image(self, title: str, path: str | Path, alt: str, caption: str | None = None):
        """A picture fitted into the content area. Always give alt text."""
        from PIL import Image as _I
        s, t = self._slide(title)
        self._place_title(t)
        self._chrome(s)
        iw, ih = _I.open(path).size
        maxw, maxh = CW, BOTTOM - TOP - (Inches(0.6) if caption else 0)
        scale = min(maxw / iw, maxh / ih)
        w, h = int(iw * scale), int(ih * scale)
        pic = s.shapes.add_picture(str(path), X + int((CW - w) / 2), TOP, w, h)
        self._alt(pic, alt)
        if caption:
            self._text(s, X, TOP + h + Inches(0.2), CW, Inches(0.5), [(caption, {"size": 14, "colour": self.brand.muted})])
        return self

    def closing(self, title: str = "Thank you", subtitle: str = "", background: str = "gradient"):
        s, t = self._slide(title, background=background)
        self._place_title(t, top=Inches(2.7), size=48, colour=WHITE, width=Inches(10.5), height=Inches(1.3))
        if subtitle:
            self._text(s, X, Inches(4.1), Inches(10.5), Inches(1.4), [(subtitle, {"size": 20, "colour": WHITE})])
        mark = s.shapes.add_picture(self._image("mark-dark", lambda p: letter_mark(self.brand, p, on_dark=True)), X, Inches(6.1), Inches(0.6), Inches(0.6))
        self._alt(mark, self.brand.name)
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
