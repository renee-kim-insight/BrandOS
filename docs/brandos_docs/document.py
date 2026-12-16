"""Brand-themed Word documents for agents.

    from brandos_docs import BrandDocument, load_brand
    doc = BrandDocument(load_brand("brand.json"), title="Q3 revenue", subtitle="Finance reporting agent")
    doc.markdown(agent_markdown)          # or doc.heading(), doc.paragraph(), doc.table() ...
    doc.save("q3-revenue.docx")
"""
from __future__ import annotations

import datetime as _dt
import re
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Emu

from .brand import Brand, WHITE, aura, glow, gradient_bar, mix, surface
from .embed import embed_fonts

PAGE = {"letter": (Inches(8.5), Inches(11)), "a4": (Inches(8.27), Inches(11.69))}
MARGIN = Inches(0.75)  # Word's "Moderate" margins: 0.75in sides

# Semantic callout tints. Colour is never the only signal: every callout has a title.


def _rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h.lstrip("#").upper())


def _shade(cell, fill: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill.lstrip("#"))
    tcPr.append(shd)


def _cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, v in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tcPr.append(mar)


def _borders(table, colour: str | None, inside_h: bool = True) -> None:
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        show = colour and edge in (("top", "bottom", "insideH") if inside_h else ("top", "bottom"))
        e.set(qn("w:val"), "single" if show else "nil")
        if show:
            e.set(qn("w:sz"), "4")
            e.set(qn("w:color"), colour.lstrip("#"))
        b.append(e)
    tblPr.append(b)


def _widths(table, widths) -> None:
    """Fixed layout at the given column widths, so Word and LibreOffice draw the table full width."""
    table.autofit = False
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    w = OxmlElement("w:tblW")
    w.set(qn("w:w"), str(int(sum(widths) / 635)))
    w.set(qn("w:type"), "dxa")
    tblPr.append(w)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    grid = table._tbl.tblGrid
    for gc, wd in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(wd / 635)))
    for row in table.rows:
        for cell, wd in zip(row.cells, widths):
            cell.width = wd


def _cell_rule(cell, edge: str, colour: str, size: int) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        tcPr.append(b)
    e = OxmlElement(f"w:{edge}")
    e.set(qn("w:val"), "single")
    e.set(qn("w:sz"), str(size))
    e.set(qn("w:color"), colour.lstrip("#"))
    b.append(e)


def _set_font(style_or_run_font, family: str) -> None:
    """Set a font on every script slot and drop theme-font links, which would override it."""
    f = style_or_run_font
    f.name = family
    el = f._element
    for rFonts in el.iter(qn("w:rFonts")):
        for k in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            rFonts.attrib.pop(qn(f"w:{k}"), None)
        for k in ("ascii", "hAnsi", "eastAsia", "cs"):
            rFonts.set(qn(f"w:{k}"), family)


def _field(paragraph, code: str, font: str, size: float, colour: str) -> None:
    run = paragraph.add_run()
    for kind, text in (("begin", None), (None, code), ("separate", None), (None, "1"), ("end", None)):
        if kind:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            run._r.append(fc)
        elif text == code:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {code} "
            run._r.append(it)
        else:
            t = OxmlElement("w:t")
            t.text = text
            run._r.append(t)
    run.font.size = Pt(size)
    run.font.color.rgb = _rgb(colour)
    run.font.name = font


BLOCK = 12  # points between boxed blocks and the text around them


class BrandDocument:
    """A Word document in the brand. Every block method returns self, so calls can be chained.

    cover: "aura" (default, the BrandOS app's light wash with soft brand glows behind the title), "bar"
    (a thin gradient strip along the top edge), or a brand surface ("gradient", "primary", "secondary",
    "accent", "blend", "night") as a short band across the top."""

    def __init__(self, brand: Brand, title: str, subtitle: str = "", meta: str | None = None,
                 page: str = "letter", cover: str = "aura"):
        self.brand = brand
        self.title = title
        self._tmp = Path(tempfile.mkdtemp(prefix="brandos-docs-"))
        self.doc = Document()
        self._styles()
        self._page(page)
        self._header_footer(cover)
        self._title_block(title, subtitle, meta)

    # ---------- fonts ----------
    def _font(self, font_obj, weight: str = "regular") -> None:
        name, bold = self.brand.face(weight)
        _set_font(font_obj, name)
        font_obj.bold = bold

    def _run(self, p, text: str, size: float, colour: str, weight: str = "regular"):
        r = p.add_run(text)
        self._font(r.font, weight)
        r.font.size = Pt(size)
        r.font.color.rgb = _rgb(colour)
        return r

    # ---------- setup ----------
    def _styles(self) -> None:
        b, st = self.brand, self.doc.styles
        normal = st["Normal"]
        self._font(normal.font, "regular")
        normal.font.size = Pt(10.5)
        normal.font.color.rgb = _rgb(b.ink)
        pf = normal.paragraph_format
        pf.space_after = Pt(8)
        pf.line_spacing = 1.15

        def head(name, size, before, after, colour=None, weight="semibold"):
            s = st[name]
            self._font(s.font, weight)
            s.font.size = Pt(size)
            s.font.italic = False
            s.font.color.rgb = _rgb(colour or b.ink)
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(after)
            s.paragraph_format.line_spacing = 1.15
            s.paragraph_format.keep_with_next = True
            return s

        head("Title", 34, 0, 10, weight="medium")
        st["Title"].paragraph_format.line_spacing = 1.0
        pPr = st["Title"].element.pPr
        if pPr is not None:
            for bdr in pPr.findall(qn("w:pBdr")):
                pPr.remove(bdr)
        head("Subtitle", 13, 0, 4, b.muted, "regular")
        for name in ("Title", "Subtitle"):  # the default template adds letter spacing to both
            for sp in list(st[name].element.iter(qn("w:spacing"))):
                if sp.getparent().tag == qn("w:rPr"):
                    sp.getparent().remove(sp)
        # Anything without a style of its own falls back to the brand font, never the theme font.
        rpr_default = st.element.find(qn("w:docDefaults") + "/" + qn("w:rPrDefault") + "/" + qn("w:rPr"))
        if rpr_default is not None:
            for rf in rpr_default.findall(qn("w:rFonts")):
                rpr_default.remove(rf)
            rf = OxmlElement("w:rFonts")
            for k in ("ascii", "hAnsi", "eastAsia", "cs"):
                rf.set(qn(f"w:{k}"), b.face("regular")[0])
            rpr_default.insert(0, rf)
        head("Heading 1", 20, 24, 8, weight="medium")
        head("Heading 2", 14, 18, 6)
        head("Heading 3", 11.5, 12, 4)
        for name in ("List Bullet", "List Number"):
            self._font(st[name].font, "regular")
            st[name].paragraph_format.space_after = Pt(4)
            st[name].paragraph_format.line_spacing = 1.15

        def para(name, size, colour, weight="regular", after=8, line=1.3):
            s = st.add_style(name, 1)
            s.base_style = normal
            self._font(s.font, weight)
            s.font.size = Pt(size)
            s.font.color.rgb = _rgb(colour)
            s.paragraph_format.space_after = Pt(after)
            s.paragraph_format.line_spacing = line
            return s

        para("Lead", 13, b.muted, after=12, line=1.3)
        para("Eyebrow", 10, b.deep[0], "semibold", after=8)
        para("Meta", 9.5, b.muted, after=2)
        para("Caption Text", 9, b.muted, after=12)
        para("Table Text", 9.5, b.ink, after=0, line=1.15)
        para("Table Head", 9, b.muted, "medium", after=0, line=1.15)
        para("Callout Title", 10.5, b.ink, "semibold", after=2)
        sp = para("Spacer", 1, b.ink, after=0)
        sp.paragraph_format.line_spacing = Pt(1)
        sp.paragraph_format.space_before = Pt(0)

    def _page(self, page: str) -> None:
        s = self.doc.sections[0]
        s.page_width, s.page_height = PAGE[page]
        s.left_margin = s.right_margin = MARGIN
        s.top_margin = Inches(1.1)
        s.bottom_margin = Inches(0.85)
        s.header_distance = Inches(0.4)
        s.footer_distance = Inches(0.4)
        s.different_first_page_header_footer = True
        self._content_width = s.page_width - s.left_margin - s.right_margin

    def _header_footer(self, cover: str) -> None:
        b, s = self.brand, self.doc.sections[0]
        page_w = s.page_width
        s.first_page_header.is_linked_to_previous = False
        hp = s.first_page_header.paragraphs[0]
        hp.paragraph_format.space_after = Pt(0)
        run = hp.add_run()
        if cover == "bar":
            img, h = gradient_bar(b, self._tmp / "edge.png", 2550, 24), Emu(int(page_w * 24 / 2550))
        elif cover == "aura":
            img, h = aura(b, self._tmp / "aura.png", 2550, 1250, fade=True), Emu(int(page_w * 1250 / 2550))
        elif cover == "glow":
            img, h = glow(b, self._tmp / "band.png", 2550, 300), Emu(int(page_w * 300 / 2550))
        elif cover in ("primary", "secondary", "accent", "ink", "paper", "gradient"):
            # Flat brand colour (or the plain brand gradient), the same fills the decks use.
            from PIL import Image as _I
            from .brand import BLACK, _gradient_strip
            fills = {"primary": b.deep[0], "secondary": b.deep[1], "accent": b.deep[2],
                     "ink": mix(b.primary, BLACK, 0.82), "paper": mix(b.primary, WHITE, 0.955)}
            band = _gradient_strip([b.deep[0], b.gradient[1], b.gradient[2]], 2550, 300) if cover == "gradient" else _I.new("RGB", (2550, 300), fills[cover])
            img = self._tmp / "band.png"
            band.save(img)
            h = Emu(int(page_w * 300 / 2550))
        else:
            img, h = surface(b, cover, self._tmp / "band.png", 2550, 300), Emu(int(page_w * 300 / 2550))
        self._cover_h, self._cover = h, cover
        run.add_picture(str(img), width=page_w, height=h)
        self._anchor_top(run, page_w)
        # Pages after the first: a hairline gradient bar, then the brand name.
        bar = gradient_bar(b, self._tmp / "bar.png")
        p = s.header.paragraphs[0]
        p.add_run().add_picture(str(bar), width=self._content_width, height=Pt(1.5))
        p.paragraph_format.space_after = Pt(5)
        p2 = s.header.add_paragraph()
        p2.paragraph_format.space_after = Pt(12)  # room between the header and the page's first line
        if b.logo:
            p2.add_run().add_picture(str(b.logo), height=Pt(13))
        else:
            self._run(p2, b.name, 8.5, b.muted, "medium")
        for footer in (s.footer, s.first_page_footer):
            fp = footer.paragraphs[0]
            fp.style = self.doc.styles["Normal"]
            fp.paragraph_format.space_after = Pt(0)
            fp.paragraph_format.tab_stops.add_tab_stop(self._content_width, WD_TAB_ALIGNMENT.RIGHT)
            self._run(fp, self.title, 8.5, b.muted)
            fp.add_run("\t")
            self._run(fp, "Page ", 8.5, b.muted)
            _field(fp, "PAGE", b.face("regular")[0], 8.5, b.muted)
            self._run(fp, " of ", 8.5, b.muted)
            _field(fp, "NUMPAGES", b.face("regular")[0], 8.5, b.muted)

    @staticmethod
    def _anchor_top(run, width) -> None:
        """Turn the inline picture into one anchored to the top-left page corner, behind text."""
        inline = run._r.find(".//" + qn("wp:inline"))
        if inline is None:
            return
        anchor = OxmlElement("wp:anchor")
        for k, v in {"distT": "0", "distB": "0", "distL": "0", "distR": "0", "simplePos": "0", "relativeHeight": "1",
                     "behindDoc": "1", "locked": "1", "layoutInCell": "1", "allowOverlap": "1"}.items():
            anchor.set(k, v)
        sp = OxmlElement("wp:simplePos")
        sp.set("x", "0")
        sp.set("y", "0")
        anchor.append(sp)
        for axis in ("positionH", "positionV"):
            pos = OxmlElement(f"wp:{axis}")
            pos.set("relativeFrom", "page")
            off = OxmlElement("wp:posOffset")
            off.text = "0"
            pos.append(off)
            anchor.append(pos)
        for child in list(inline):
            if child.tag == qn("wp:extent"):
                anchor.append(child)
                eff = OxmlElement("wp:effectExtent")
                for k in ("l", "t", "r", "b"):
                    eff.set(k, "0")
                anchor.append(eff)
                anchor.append(OxmlElement("wp:wrapNone"))
            elif child.tag != qn("wp:effectExtent"):
                anchor.append(child)
        inline.getparent().replace(inline, anchor)

    def _title_block(self, title: str, subtitle: str, meta: str | None) -> None:
        b, d = self.brand, self.doc
        first = d.paragraphs[0] if d.paragraphs else d.add_paragraph()
        # Below a band, leave room for it; with the edge bar, the page margin is enough.
        band = self._cover_h > Pt(40) and self._cover != "aura"
        first.paragraph_format.space_before = Pt(max(0, self._cover_h / 12700 - 40)) if band else Pt(0)
        first.paragraph_format.space_after = Pt(28)
        if b.logo:
            first.add_run().add_picture(str(b.logo), height=Pt(40))
        else:  # wordmark
            self._run(first, b.name, 14, b.deep[0], "bold")
        # As in the app's hero: an eyebrow in the brand colour, a large title, then the quieter lines.
        if subtitle:
            d.add_paragraph(subtitle, style="Eyebrow")
        d.add_paragraph(title, style="Title")
        meta = meta if meta is not None else f"{b.name} · {_dt.date.today():%B %-d, %Y}"
        if meta:
            d.add_paragraph(meta, style="Meta")
        d.paragraphs[-1].paragraph_format.space_after = Pt(24)

    # ---------- inline text ----------
    _INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|_[^_\s][^_]*_|`[^`]+`|\[[^\]]+\]\([^)]+\))")

    def _inline(self, p, text: str, weight: str | None = None, colour: str | None = None) -> None:
        for part in self._INLINE.split(text):
            if not part:
                continue
            w = weight
            if part.startswith("**"):
                r, w = p.add_run(part[2:-2]), "semibold"
            elif part.startswith("`"):
                r = p.add_run(part[1:-1])
                _set_font(r.font, self.brand.mono_font)
            elif part.startswith("[") and "](" in part:
                label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
                self._link(p, label, url)
                continue
            elif (part.startswith("*") and part.endswith("*")) or (part.startswith("_") and part.endswith("_")):
                r = p.add_run(part[1:-1])
                r.italic = True
            else:
                r = p.add_run(part)
            if w:
                self._font(r.font, w)
            if colour:
                r.font.color.rgb = _rgb(colour)

    def _link(self, p, label: str, url: str) -> None:
        rid = p.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        h = OxmlElement("w:hyperlink")
        h.set(qn("r:id"), rid)
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        c = OxmlElement("w:color")
        c.set(qn("w:val"), self.brand.deep[0].lstrip("#"))
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rpr.extend([c, u])
        r.append(rpr)
        t = OxmlElement("w:t")
        t.text = label
        t.set(qn("xml:space"), "preserve")
        r.append(t)
        h.append(r)
        p._p.append(h)

    # ---------- blocks ----------
    def heading(self, text: str, level: int = 1):
        self.doc.add_paragraph(text, style=f"Heading {max(1, min(level, 3))}")
        return self

    def lead(self, text: str):
        """The one sentence that answers the question. Once, near the top."""
        self._inline(self.doc.add_paragraph(style="Lead"), text)
        return self

    def paragraph(self, text: str):
        self._inline(self.doc.add_paragraph(), text)
        return self

    def bullets(self, items: list[str], numbered: bool = False):
        for item in items:
            self._inline(self.doc.add_paragraph(style="List Number" if numbered else "List Bullet"), item)
        return self

    def caption(self, text: str):
        self._inline(self.doc.add_paragraph(style="Caption Text"), text)
        return self

    @staticmethod
    def _keep(table) -> None:
        """Keep a short block on one page: every row stays with the next, and no row splits."""
        rows = table.rows
        for i, row in enumerate(rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if i < len(rows) - 1:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        para.paragraph_format.keep_with_next = True

    def _gap(self, pts: float = BLOCK):
        """An exact spacer between blocks: a 1pt line plus `pts`, so the gap is the same everywhere."""
        p = self.doc.add_paragraph(style="Spacer")
        p.paragraph_format.space_after = Pt(pts)

    def _open(self, pts: float = BLOCK):
        """Space above a boxed block (table, callout, stats, facts, image), so it never touches the text
        before it. Tops up whatever space the previous paragraph already leaves."""
        body = self.doc.element.body
        last = body[-2] if len(body) > 1 and body[-1].tag == qn("w:sectPr") else body[-1]
        if last.tag != qn("w:p"):
            return
        from docx.text.paragraph import Paragraph
        p = Paragraph(last, self.doc._body)
        name = p.style.name if p.style is not None else ""
        if name == "Spacer" or name.startswith("Heading") or name in ("Title", "Meta", "Eyebrow"):
            return
        after = p.paragraph_format.space_after or p.style.paragraph_format.space_after or Pt(0)
        rest = pts - after.pt
        if rest > 1:
            self._gap(rest)

    def table(self, headers: list[str], rows: list[list], numeric: list[int] | None = None, caption: str | None = None,
              total: bool = False, highlight: int | None = None, widths: list[float] | None = None):
        """Open table: a muted header row over a firm rule, hairlines between rows, no fills, numbers right aligned.
        The header row repeats on every page.
        total: the last row is a total, in Demi Bold over a firm rule.
        highlight: a column to recommend, in a faint brand tint (comparisons).
        widths: column shares, e.g. [2, 1, 1]. A cell can be (text, kind) for a status pill:
        note, success, warning or error."""
        self._open()
        b, numeric = self.brand, numeric or []
        t = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _borders(t, None)
        shares = widths or [1] * len(headers)
        _widths(t, [int(self._content_width * s / sum(shares)) for s in shares])
        last = len(rows)
        for ri, row in enumerate([headers] + rows):
            is_total = total and ri == last and ri > 0
            for ci in range(len(headers)):
                c = t.rows[ri].cells[ci]
                lit = highlight is not None and ci == highlight
                edge = 0 if (ci == 0 and not lit) else 100
                _cell_margins(c, 90, 90, 120 if lit else edge, 120 if lit else (0 if ci == len(headers) - 1 else 100))
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                if lit:
                    _shade(c, mix(b.primary, WHITE, 0.94))
                if ri == 0:
                    _cell_rule(c, "bottom", b.ink, 8)
                elif is_total:
                    _cell_rule(c, "top", b.ink, 8)
                elif ri < last or not total:
                    _cell_rule(c, "bottom", b.line, 4)
                p = c.paragraphs[0]
                p.style = "Table Head" if ri == 0 else "Table Text"
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if ci in numeric else WD_ALIGN_PARAGRAPH.LEFT
                v = row[ci] if ci < len(row) else ""
                if isinstance(v, (tuple, list)):
                    self._pill(p, *v)
                elif ri == 0 and lit:
                    self._inline(p, str(v), colour=b.deep[0])
                else:
                    self._inline(p, str(v), weight="semibold" if is_total else None)
        trPr = t.rows[0]._tr.get_or_add_trPr()
        rep = OxmlElement("w:tblHeader")
        rep.set(qn("w:val"), "true")
        trPr.append(rep)
        if caption:  # keep the table on the same page as its caption
            for row in t.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        para.paragraph_format.keep_with_next = True
            self._gap(4)
            self.doc.paragraphs[-1].paragraph_format.keep_with_next = True
            self.caption(caption)
        else:
            self._gap()
        return self

    def facts(self, pairs: list[tuple[str, str]]):
        """Key facts: a muted label and the value, one per line."""
        self._open()
        t = self.doc.add_table(rows=len(pairs), cols=2)
        _borders(t, None)
        _widths(t, [Inches(1.5), self._content_width - Inches(1.5)])
        for i, (k, v) in enumerate(pairs):
            a, c = t.rows[i].cells
            for cell in (a, c):
                _cell_margins(cell, 20, 20, 0, 120)
            pa = a.paragraphs[0]
            pa.style = "Table Text"
            self._inline(pa, k, colour=self.brand.muted)
            pc = c.paragraphs[0]
            pc.style = "Table Text"
            self._inline(pc, v, weight="medium")
        self._keep(t)
        self._gap()
        return self

    def callout(self, title: str, body: str, kind: str = "note"):
        """One box that must not be missed: note, success, warning or error. One per section at most."""
        self._open()
        b = self.brand
        fill, edge, ink = b.status(kind)
        t = self.doc.add_table(rows=1, cols=1)
        _borders(t, None)
        _widths(t, [self._content_width])
        c = t.rows[0].cells[0]
        _shade(c, fill)
        for side in ("top", "left", "bottom", "right"):
            _cell_rule(c, side, edge, 4)
        _cell_margins(c, 150, 150, 200, 200)
        p = c.paragraphs[0]
        p.style = "Callout Title"
        self._inline(p, title, colour=ink)
        q = c.add_paragraph(style="Table Text")
        q.paragraph_format.line_spacing = 1.2
        self._inline(q, body)
        self._keep(t)
        self._gap()
        return self

    def stats(self, items: list[tuple[str, str]]):
        """Stat boxes: two to four big numbers, each in its own box with the label underneath.
        Never a strip divided by hairlines."""
        self._open()
        b = self.brand
        n = len(items)
        gap = Inches(0.16)
        box = int((self._content_width - gap * (n - 1)) / n)
        t = self.doc.add_table(rows=1, cols=2 * n - 1)
        _borders(t, None)
        _widths(t, [box if k % 2 == 0 else gap for k in range(2 * n - 1)])
        fill, edge = mix(b.primary, WHITE, 0.965), mix(b.line, WHITE, 0.35)
        for k, c in enumerate(t.rows[0].cells):
            if k % 2:
                _cell_margins(c, 0, 0, 0, 0)
                continue
            value, label = items[k // 2]
            _shade(c, fill)
            for side in ("top", "left", "bottom", "right"):
                _cell_rule(c, side, edge, 4)
            _cell_margins(c, 180, 180, 200, 200)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            self._run(p, value, 26, b.ink, "medium")
            q = c.add_paragraph()
            q.paragraph_format.space_after = Pt(0)
            self._run(q, label, 9.5, b.muted)
        self._gap()
        return self

    def _pill(self, p, text: str, kind: str = "note") -> None:
        """A status word on a tint of its colour, inside a line of text or a table cell."""
        fill, _, ink = self.brand.status(kind)
        r = p.add_run(f"\u00a0{text}\u00a0")
        self._font(r.font, "medium")
        r.font.size = Pt(8.5)
        r.font.color.rgb = _rgb(ink)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill.lstrip("#"))
        r._r.get_or_add_rPr().append(shd)

    def _row_of_boxes(self, n: int, gap=Inches(0.16)):
        """A one-row table of n boxes with real gaps between them (spacer columns, since Word's cell
        spacing is not shown everywhere). Returns the box cells."""
        box = int((self._content_width - gap * (n - 1)) / n)
        t = self.doc.add_table(rows=1, cols=2 * n - 1)
        _borders(t, None)
        _widths(t, [box if k % 2 == 0 else gap for k in range(2 * n - 1)])
        cells = t.rows[0].cells
        for k in range(1, 2 * n - 1, 2):
            _cell_margins(cells[k], 0, 0, 0, 0)
        return [cells[k] for k in range(0, 2 * n - 1, 2)]

    def cards(self, items: list[tuple[str, str]], eyebrows: list[str] | None = None):
        """Two or three boxes side by side: options, regions, workstreams. A Demi Bold title and a short body,
        each on a faint tint with a hairline edge."""
        self._open()
        b = self.brand
        fill, edge = mix(b.primary, WHITE, 0.965), mix(b.line, WHITE, 0.35)
        for i, (cell, (title, body)) in enumerate(zip(self._row_of_boxes(len(items)), items)):
            _shade(cell, fill)
            for side in ("top", "left", "bottom", "right"):
                _cell_rule(cell, side, edge, 4)
            _cell_margins(cell, 170, 180, 200, 200)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            p = cell.paragraphs[0]
            if eyebrows:
                p.style = "Table Text"
                p.paragraph_format.space_after = Pt(4)
                self._run(p, eyebrows[i], 8.5, b.deep[0], "semibold")
                p = cell.add_paragraph()
            p.style = "Callout Title"
            p.paragraph_format.space_after = Pt(4)
            self._inline(p, title)
            q = cell.add_paragraph(style="Table Text")
            q.paragraph_format.line_spacing = 1.2
            self._inline(q, body, colour=b.muted)
        self._gap()
        return self

    def summary(self, title: str, points: list[str]):
        """Key takeaways: the few points a reader must leave with, on a tint with a brand edge on the left.
        Once, near the top."""
        self._open()
        b = self.brand
        t = self.doc.add_table(rows=1, cols=1)
        _borders(t, None)
        _widths(t, [self._content_width])
        c = t.rows[0].cells[0]
        _shade(c, mix(b.primary, WHITE, 0.95))
        _cell_rule(c, "left", b.deep[0], 24)
        _cell_margins(c, 160, 160, 240, 240)
        p = c.paragraphs[0]
        p.style = "Table Text"
        p.paragraph_format.space_after = Pt(6)
        self._run(p, title, 9.5, b.deep[0], "semibold")
        for pt in points:
            q = c.add_paragraph(style="List Bullet")
            q.paragraph_format.space_after = Pt(3)
            self._inline(q, pt)
        self._keep(t)
        self._gap()
        return self

    def quote(self, text: str, who: str | None = None):
        """A pull quote: a customer or stakeholder in their own words. Medium 16pt with a brand rule on the left."""
        self._open()
        b = self.brand
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Inches(0.22)
        pf.space_after = Pt(4)
        pf.line_spacing = 1.25
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        left = OxmlElement("w:left")
        for k, v in (("val", "single"), ("sz", "24"), ("space", "12"), ("color", b.secondary.lstrip("#"))):
            left.set(qn(f"w:{k}"), v)
        bdr.append(left)
        pPr.append(bdr)
        self._run(p, text, 16, b.ink, "medium")
        if who:
            q = self.doc.add_paragraph()
            q.paragraph_format.left_indent = Inches(0.22)
            q.paragraph_format.space_after = Pt(0)
            self._run(q, who, 9.5, b.muted)
        self._gap()
        return self

    def steps(self, items: list[tuple[str, str]], dates: list[str] | None = None):
        """A process or timeline: a large number (or a date) beside each step's title and detail,
        hairlines between steps."""
        self._open()
        b = self.brand
        t = self.doc.add_table(rows=len(items), cols=2)
        _borders(t, None)
        lw = Inches(1.15 if dates else 0.7)
        _widths(t, [lw, self._content_width - lw])
        for i, (title, body) in enumerate(items):
            a, c = t.rows[i].cells
            for cell in (a, c):
                _cell_margins(cell, 110, 110, 0, 120)
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
                if i < len(items) - 1:
                    _cell_rule(cell, "bottom", b.line, 4)
            pa = a.paragraphs[0]
            pa.paragraph_format.space_after = Pt(0)
            pa.paragraph_format.line_spacing = 1.0
            if dates:
                self._run(pa, dates[i], 10, b.deep[0], "semibold")
            else:
                self._run(pa, f"{i + 1:02d}", 18, b.deep[0], "medium")
            pc = c.paragraphs[0]
            pc.style = "Callout Title"
            self._inline(pc, title)
            if body:
                q = c.add_paragraph(style="Table Text")
                q.paragraph_format.line_spacing = 1.2
                self._inline(q, body, colour=b.muted)
        self._keep(t)
        self._gap()
        return self

    def checklist(self, items: list[tuple[str, bool]]):
        """Things to do or confirm. Done items get a filled box with a tick; open ones an empty box."""
        self._open()
        b = self.brand
        t = self.doc.add_table(rows=len(items), cols=2)
        _borders(t, None)
        bw = Inches(0.36)
        _widths(t, [bw, self._content_width - bw])
        for i, (text, done) in enumerate(items):
            a, c = t.rows[i].cells
            _cell_margins(a, 70, 70, 0, 0)
            _cell_margins(c, 70, 70, 60, 0)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            box = a.paragraphs[0]
            box.paragraph_format.space_after = Pt(0)
            box.paragraph_format.line_spacing = 1.0
            r = self._run(box, "\u00a0\u2713\u00a0" if done else "\u00a0\u00a0\u00a0\u00a0", 9,
                          WHITE if done else b.line, "bold")
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), (b.deep[0] if done else mix(b.primary, WHITE, 0.94)).lstrip("#"))
            rpr = r._r.get_or_add_rPr()
            rpr.append(shd)
            if not done:
                bd = OxmlElement("w:bdr")
                for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", b.line.lstrip("#"))):
                    bd.set(qn(f"w:{k}"), v)
                rpr.append(bd)
            p = c.paragraphs[0]
            p.style = "Table Text"
            self._inline(p, text, colour=b.muted if done else None)
        self._keep(t)
        self._gap()
        return self

    def progress(self, items: list[tuple[str, float, str]]):
        """Progress toward targets: a label, a bar in the brand gradient and the figure. Values from 0 to 1."""
        from PIL import Image, ImageDraw
        from .brand import _gradient_strip
        self._open()
        b = self.brand
        t = self.doc.add_table(rows=len(items), cols=3)
        _borders(t, None)
        lw, vw = Inches(1.7), Inches(0.9)
        bar_w = self._content_width - lw - vw
        _widths(t, [lw, bar_w, vw])
        W, H = 1400, 36
        for i, (label, value, figure) in enumerate(items):
            value = max(0.0, min(1.0, value))
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            dr.rounded_rectangle((0, 0, W - 1, H - 1), H // 2, fill=mix(b.primary, WHITE, 0.92))
            if value > 0:
                fw = max(H, int(W * value))
                grad = _gradient_strip(b.gradient, fw, H).convert("RGBA")
                mask = Image.new("L", (fw, H), 0)
                ImageDraw.Draw(mask).rounded_rectangle((0, 0, fw - 1, H - 1), H // 2, fill=255)
                img.paste(grad, (0, 0), mask)
            path = self._tmp / f"progress-{id(self)}-{i}.png"
            img.save(path)
            cells = t.rows[i].cells
            for k, cell in enumerate(cells):
                _cell_margins(cell, 80, 80, 0 if k == 0 else 140, 0)
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cells[0].paragraphs[0]
            p.style = "Table Text"
            self._inline(p, label)
            q = cells[1].paragraphs[0]
            q.paragraph_format.space_after = Pt(0)
            q.paragraph_format.line_spacing = 1.0
            q.add_run().add_picture(str(path), width=bar_w - Inches(0.2), height=Pt(7))
            r = cells[2].paragraphs[0]
            r.style = "Table Text"
            r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            self._inline(r, figure, weight="medium")
        self._keep(t)
        self._gap()
        return self

    def signoff(self, people: list[tuple[str, str]]):
        """Approvals: a box per approver with a line to sign on, their name and role, and a date."""
        self._open()
        b = self.brand
        edge = mix(b.line, WHITE, 0.35)
        for cell, (name, role) in zip(self._row_of_boxes(len(people)), people):
            for side in ("top", "left", "bottom", "right"):
                _cell_rule(cell, side, edge, 4)
            _cell_margins(cell, 520, 200, 220, 220)
            p = cell.paragraphs[0]
            p.style = "Table Text"
            p.paragraph_format.space_after = Pt(6)
            pPr = p._p.get_or_add_pPr()
            bdr = OxmlElement("w:pBdr")
            top = OxmlElement("w:top")
            for k, v in (("val", "single"), ("sz", "6"), ("space", "6"), ("color", b.ink.lstrip("#"))):
                top.set(qn(f"w:{k}"), v)
            bdr.append(top)
            pPr.append(bdr)
            self._inline(p, name, weight="medium")
            q = cell.add_paragraph(style="Table Text")
            q.paragraph_format.space_after = Pt(8)
            self._inline(q, role, colour=b.muted)
            d = cell.add_paragraph(style="Table Text")
            self._run(d, "Date", 8.5, b.muted)
        self._gap()
        return self

    def divider(self):
        """A thin brand gradient line between parts of a document."""
        bar = gradient_bar(self.brand, self._tmp / "divider.png")
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(18)
        p.add_run().add_picture(str(bar), width=self._content_width, height=Pt(1.5))
        return self

    def image(self, path: str | Path, alt: str, caption: str | None = None, width_in: float | None = None):
        """Images always carry alt text."""
        self._open()
        run = self.doc.add_paragraph().add_run()
        run.add_picture(str(path), width=Inches(width_in) if width_in else self._content_width)
        docpr = run._r.find(".//" + qn("wp:docPr"))
        if docpr is not None:
            docpr.set("descr", alt)
        if caption:
            self.caption(caption)
        else:
            self._gap()
        return self

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        return self

    # ---------- Markdown ----------
    def markdown(self, md: str):
        """Render the Markdown agents usually write: # headings, paragraphs, - and 1. lists,
        > quotes (as a note callout), pipe tables, **bold**, *italic*, `code` and [links](https://)."""
        lines = md.replace("\r\n", "\n").split("\n")
        i, para, first_para = 0, [], True

        def flush():
            nonlocal para, first_para
            if para:
                text = " ".join(s.strip() for s in para)
                self.paragraph(text)
                para = []

        while i < len(lines):
            line = lines[i]
            s = line.strip()
            if not s:
                flush()
                i += 1
                continue
            m = re.match(r"^(#{1,6})\s+(.*)$", s)
            if m:
                flush()
                level = len(m.group(1))
                if level == 1 and i == 0 and s[2:].strip() == self.title:
                    i += 1
                    continue
                self.heading(m.group(2).strip(), min(level, 3) if level > 1 else 1)
                i += 1
                continue
            if re.match(r"^\|.*\|$", s) and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
                flush()
                head = [c.strip() for c in s.strip("|").split("|")]
                aligns = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
                rows, i = [], i + 2
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                    i += 1
                numeric = [k for k, a in enumerate(aligns) if a.endswith(":") and not a.startswith(":")]
                if not numeric and rows:
                    numeric = [k for k in range(len(head)) if all(re.match(r"^[-−+$€£¥]?[\d.,]+[%kKMBh]?$", (r[k] if k < len(r) else "")) for r in rows)]
                self.table(head, rows, numeric)
                continue
            if re.match(r"^[-*+]\s+", s) or re.match(r"^\d+[.)]\s+", s):
                flush()
                numbered = bool(re.match(r"^\d+[.)]\s+", s))
                items = []
                while i < len(lines) and (re.match(r"^\s*[-*+]\s+", lines[i]) or re.match(r"^\s*\d+[.)]\s+", lines[i])):
                    items.append(re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", lines[i]))
                    i += 1
                self.bullets(items, numbered)
                continue
            if s.startswith(">"):
                flush()
                quote = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    quote.append(lines[i].strip().lstrip(">").strip())
                    i += 1
                text = " ".join(quote)
                m2 = re.match(r"^\*\*(.+?)\*\*[:.]?\s*(.*)$", text)
                title, body = (m2.group(1), m2.group(2)) if m2 else ("Note", text)
                self.callout(title, body)
                continue
            para.append(line)
            i += 1
        flush()
        return self

    def _align_tables(self) -> None:
        """Box edges line up with the text margin. Word 2013+ layout measures the table indent to the
        border, not the cell text, so boxes stop poking out to the left."""
        settings = self.doc.settings.element
        for cs in settings.iter(qn("w:compatSetting")):
            if cs.get(qn("w:name")) == "compatibilityMode":
                cs.set(qn("w:val"), "15")
        for tbl in self.doc.element.body.iter(qn("w:tbl")):
            tblPr = tbl.tblPr
            for old in tblPr.findall(qn("w:tblInd")):
                tblPr.remove(old)
            ind = OxmlElement("w:tblInd")
            ind.set(qn("w:w"), "0")
            ind.set(qn("w:type"), "dxa")
            later = [qn(f"w:{n}") for n in ("tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription")]
            nxt = next((c for c in tblPr if c.tag in later), None)
            nxt.addprevious(ind) if nxt is not None else tblPr.append(ind)

    def save(self, path: str | Path, embed: bool = True) -> Path:
        """Save. When the brand's font files allow embedding, they go inside the file, so the document
        looks right on computers without the font."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        props = self.doc.core_properties
        props.title = self.title
        props.author = self.brand.name
        self._align_tables()
        if self.brand.tracking:
            apply_tracking(self.doc, self.brand.tracking, self.brand.mono_font)
        self.doc.save(path)
        if embed and self.brand.font_files:
            embed_fonts(path, self.brand)
        return path


# Elements that come after w:spacing inside w:rPr, in schema order. w:spacing goes before the first of these.
_AFTER_SPACING = ("w", "kern", "position", "sz", "szCs", "highlight", "u", "effect", "bdr", "shd", "fitText",
                  "vertAlign", "rtl", "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath")


def _set_spacing(rpr, twips: int) -> None:
    old = rpr.find(qn("w:spacing"))
    if old is not None:
        rpr.remove(old)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:val"), str(twips))
    for child in rpr:
        if child.tag in {qn(f"w:{t}") for t in _AFTER_SPACING}:
            child.addprevious(sp)
            return
    rpr.append(sp)


def apply_tracking(doc, em: float, mono: str = "Consolas") -> None:
    """Letter spacing for everything in the brand font: em x font size, set on every style and run that has a size.
    Word measures spacing in twentieths of a point and sizes in half points, so twips = em x half-points x 10.
    Runs without their own size inherit spacing from their style. Mono (code) text keeps normal spacing."""
    def twips(rpr):
        sz = rpr.find(qn("w:sz"))
        return None if sz is None else round(em * int(sz.get(qn("w:val"))) * 10)

    def is_mono(rpr):
        rf = rpr.find(qn("w:rFonts"))
        return rf is not None and rf.get(qn("w:ascii")) == mono

    parts = [doc.styles.element, doc.element]
    for sec in doc.sections:
        for hf in (sec.header, sec.footer, sec.first_page_header, sec.first_page_footer):
            if not hf.is_linked_to_previous:
                parts.append(hf._element)
    for part in parts:
        for rpr in part.iter(qn("w:rPr")):
            t = twips(rpr)
            if t is not None and not is_mono(rpr):
                _set_spacing(rpr, t)
