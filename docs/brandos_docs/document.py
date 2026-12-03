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

from .brand import Brand, WHITE, gradient_bar, letter_mark, mix, surface

PAGE = {"letter": (Inches(8.5), Inches(11)), "a4": (Inches(8.27), Inches(11.69))}
MARGIN = Inches(1)

# Semantic callout tints. Colour is never the only signal: every callout has a title.
CALLOUTS = {"note": None, "success": ("#E7F2E9", "#1E6B3A"), "warning": ("#FBF3DC", "#7A5600"), "error": ("#FBEAEC", "#A3242F")}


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


def _set_font(style_or_run_font, family: str) -> None:
    """Set a font on every script slot and drop theme-font links, which would override it."""
    f = style_or_run_font
    f.name = family
    rpr = f.element if hasattr(f, "element") else f._element
    rFonts = rpr.find(qn("w:rFonts")) if rpr is not None else None
    if rFonts is None:
        return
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


class BrandDocument:
    """A Word document in the brand. Every block method returns self, so calls can be chained."""

    def __init__(self, brand: Brand, title: str, subtitle: str = "", meta: str | None = None,
                 page: str = "letter", cover: str = "gradient"):
        self.brand = brand
        self.title = title
        self._tmp = Path(tempfile.mkdtemp(prefix="brandos-docs-"))
        self.doc = Document()
        self._styles()
        self._page(page)
        self._header_footer(cover)
        self._title_block(title, subtitle, meta)

    # ---------- setup ----------
    def _styles(self) -> None:
        b, st = self.brand, self.doc.styles
        normal = st["Normal"]
        _set_font(normal.font, b.font)
        normal.font.size = Pt(11)
        normal.font.color.rgb = _rgb(b.ink)
        pf = normal.paragraph_format
        pf.space_after = Pt(8)
        pf.line_spacing = 1.2

        def head(name, size, colour, before, after, font=None):
            s = st[name]
            _set_font(s.font, font or b.heading_font)
            s.font.size = Pt(size)
            s.font.bold = True
            s.font.italic = False
            s.font.color.rgb = _rgb(colour)
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(after)
            s.paragraph_format.keep_with_next = True
            return s

        head("Title", 30, b.ink, 0, 4)
        st["Title"].paragraph_format.line_spacing = 1.05
        # The default Title style draws a rule under it; remove it.
        pPr = st["Title"].element.pPr
        if pPr is not None:
            for bdr in pPr.findall(qn("w:pBdr")):
                pPr.remove(bdr)
        sub = head("Subtitle", 14, b.muted, 0, 4, b.font)
        sub.font.bold = False
        head("Heading 1", 20, b.heading, 22, 8)
        head("Heading 2", 15, b.ink, 16, 6)
        head("Heading 3", 12, b.ink, 12, 4)
        for name in ("List Bullet", "List Number"):
            _set_font(st[name].font, b.font)
            st[name].paragraph_format.space_after = Pt(4)

        def para(name, size, colour, bold=False, after=8):
            s = st.add_style(name, 1)
            s.base_style = normal
            s.font.size = Pt(size)
            s.font.bold = bold
            s.font.color.rgb = _rgb(colour)
            s.paragraph_format.space_after = Pt(after)
            return s

        para("Lead", 13, b.ink, after=12)
        para("Meta", 9.5, b.muted, after=2)
        cap = para("Caption Text", 9.5, b.muted, after=10)
        cap.font.italic = False
        para("Table Text", 10, b.ink, after=0).paragraph_format.line_spacing = 1.1
        para("Callout Title", 11, b.ink, bold=True, after=2)

    def _page(self, page: str) -> None:
        s = self.doc.sections[0]
        s.page_width, s.page_height = PAGE[page]
        s.left_margin = s.right_margin = MARGIN
        s.top_margin = Inches(1.1)
        s.bottom_margin = Inches(0.9)
        s.header_distance = Inches(0.4)
        s.footer_distance = Inches(0.4)
        s.different_first_page_header_footer = True
        self._content_width = s.page_width - s.left_margin - s.right_margin

    def _header_footer(self, cover: str) -> None:
        b, s = self.brand, self.doc.sections[0]
        page_w = s.page_width
        # First page: a full-bleed brand band at the top. The header sits 0.4in down, so pull it up and out.
        band = surface(b, cover, self._tmp / "band.png", 2550, 420)
        hp = s.first_page_header.paragraphs[0]
        hp.paragraph_format.left_indent = -s.left_margin
        hp.paragraph_format.right_indent = -s.right_margin
        hp.paragraph_format.space_before = Pt(0)
        hp.paragraph_format.space_after = Pt(0)
        s.first_page_header.is_linked_to_previous = False
        run = hp.add_run()
        pic = run.add_picture(str(band), width=page_w, height=Emu(int(page_w * 420 / 2550)))
        self._anchor_top(run, page_w)
        # Pages after the first: thin gradient bar and the brand name.
        bar = gradient_bar(b, self._tmp / "bar.png")
        h = s.header
        p = h.paragraphs[0]
        p.add_run().add_picture(str(bar), width=self._content_width, height=Pt(2.5))
        p.paragraph_format.space_after = Pt(4)
        p2 = h.add_paragraph()
        r = p2.add_run(b.name)
        r.font.size = Pt(9)
        r.font.bold = True
        r.font.color.rgb = _rgb(b.muted)
        # Footers: document title left, page numbers right, on every page.
        for footer in (s.footer, s.first_page_footer):
            fp = footer.paragraphs[0]
            fp.style = self.doc.styles["Normal"]
            fp.paragraph_format.space_after = Pt(0)
            fp.paragraph_format.tab_stops.add_tab_stop(self._content_width, WD_TAB_ALIGNMENT.RIGHT)
            t = fp.add_run(self.title)
            t.font.size = Pt(9)
            t.font.color.rgb = _rgb(b.muted)
            fp.add_run("\t")
            r = fp.add_run("Page ")
            r.font.size = Pt(9)
            r.font.color.rgb = _rgb(b.muted)
            _field(fp, "PAGE", b.font, 9, b.muted)
            r = fp.add_run(" of ")
            r.font.size = Pt(9)
            r.font.color.rgb = _rgb(b.muted)
            _field(fp, "NUMPAGES", b.font, 9, b.muted)

    @staticmethod
    def _anchor_top(run, width) -> None:
        """Turn the inline band into a picture anchored to the top-left page corner, behind text."""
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
        for axis, rel in (("positionH", "page"), ("positionV", "page")):
            pos = OxmlElement(f"wp:{axis}")
            pos.set("relativeFrom", rel)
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
        # Space below the first-page band
        spacer = d.paragraphs[0] if d.paragraphs else d.add_paragraph()
        spacer.paragraph_format.space_before = Pt(64)
        spacer.paragraph_format.space_after = Pt(0)
        mark = letter_mark(b, self._tmp / "mark.png")
        spacer.add_run().add_picture(str(mark), width=Inches(0.42))
        d.add_paragraph(title, style="Title").paragraph_format.space_before = Pt(14)
        if subtitle:
            d.add_paragraph(subtitle, style="Subtitle")
        meta = meta if meta is not None else f"{b.name} · {_dt.date.today():%B %-d, %Y}"
        if meta:
            d.add_paragraph(meta, style="Meta").paragraph_format.space_after = Pt(18)

    # ---------- inline text ----------
    _INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|_[^_\s][^_]*_|`[^`]+`|\[[^\]]+\]\([^)]+\))")

    def _inline(self, p, text: str, bold: bool = False, colour: str | None = None) -> None:
        for part in self._INLINE.split(text):
            if not part:
                continue
            if part.startswith("**"):
                r = p.add_run(part[2:-2])
                r.bold = True
            elif part.startswith("`"):
                r = p.add_run(part[1:-1])
                r.font.name = self.brand.mono_font
            elif part.startswith("[") and "](" in part:
                label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
                self._link(p, label, url)
                continue
            elif (part.startswith("*") and part.endswith("*")) or (part.startswith("_") and part.endswith("_")):
                r = p.add_run(part[1:-1])
                r.italic = True
            else:
                r = p.add_run(part)
            if bold:
                r.bold = True
            if colour:
                r.font.color.rgb = _rgb(colour)

    def _link(self, p, label: str, url: str) -> None:
        rid = p.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        h = OxmlElement("w:hyperlink")
        h.set(qn("r:id"), rid)
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        c = OxmlElement("w:color")
        c.set(qn("w:val"), self.brand.heading.lstrip("#"))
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

    def table(self, headers: list[str], rows: list[list], numeric: list[int] | None = None, caption: str | None = None):
        """Header row in the deep primary with white text, quiet zebra rows, numbers right aligned.
        The header row repeats on every page."""
        b, numeric = self.brand, numeric or []
        t = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _borders(t, b.line)
        _widths(t, [int(self._content_width / len(headers))] * len(headers))
        for ci, h in enumerate(headers):
            c = t.rows[0].cells[ci]
            _shade(c, b.deep[0])
            _cell_margins(c)
            p = c.paragraphs[0]
            p.style = "Table Text"
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if ci in numeric else WD_ALIGN_PARAGRAPH.LEFT
            self._inline(p, str(h), bold=True, colour=WHITE)
        trPr = t.rows[0]._tr.get_or_add_trPr()
        rep = OxmlElement("w:tblHeader")
        rep.set(qn("w:val"), "true")
        trPr.append(rep)
        for ri, row in enumerate(rows, start=1):
            for ci, val in enumerate(row):
                c = t.rows[ri].cells[ci]
                _cell_margins(c)
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                if ri % 2 == 0:
                    _shade(c, b.tint)
                p = c.paragraphs[0]
                p.style = "Table Text"
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if ci in numeric else WD_ALIGN_PARAGRAPH.LEFT
                self._inline(p, str(val))
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        if caption:
            self.caption(caption)
        return self

    def facts(self, pairs: list[tuple[str, str]]):
        """Key facts: label in muted text, value in body text. No borders."""
        t = self.doc.add_table(rows=len(pairs), cols=2)
        _borders(t, None)
        _widths(t, [Inches(1.9), self._content_width - Inches(1.9)])
        for i, (k, v) in enumerate(pairs):
            a, c = t.rows[i].cells
            for cell in (a, c):
                _cell_margins(cell, 30, 30, 0, 120)
            pa = a.paragraphs[0]
            pa.style = "Table Text"
            self._inline(pa, k, colour=self.brand.muted)
            pc = c.paragraphs[0]
            pc.style = "Table Text"
            self._inline(pc, v, bold=True)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return self

    def callout(self, title: str, body: str, kind: str = "note"):
        """One box that must not be missed. note, success, warning or error. One per section at most."""
        b = self.brand
        fill, ink = CALLOUTS.get(kind) or (b.tint, b.heading)
        t = self.doc.add_table(rows=1, cols=1)
        _borders(t, None)
        _widths(t, [self._content_width])
        c = t.rows[0].cells[0]
        _shade(c, fill)
        _cell_margins(c, 160, 160, 220, 220)
        p = c.paragraphs[0]
        p.style = "Callout Title"
        self._inline(p, title, colour=ink)
        q = c.add_paragraph(style="Table Text")
        self._inline(q, body)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return self

    def stats(self, items: list[tuple[str, str]]):
        """Two to four headline numbers, each on a deep brand colour with white text.
        Colours go primary, secondary, accent, in that order."""
        b = self.brand
        t = self.doc.add_table(rows=1, cols=len(items))
        _borders(t, None)
        tblPr = t._tbl.tblPr
        sp = OxmlElement("w:tblCellSpacing")
        sp.set(qn("w:w"), "90")
        sp.set(qn("w:type"), "dxa")
        tblPr.append(sp)
        _widths(t, [int(self._content_width / len(items))] * len(items))
        for i, (value, label) in enumerate(items):
            c = t.rows[0].cells[i]
            _shade(c, b.deep[i % 3])
            _cell_margins(c, 200, 200, 220, 220)
            p = c.paragraphs[0]
            r = p.add_run(value)
            r.bold = True
            r.font.size = Pt(24)
            r.font.color.rgb = _rgb(WHITE)
            _set_font(r.font, b.heading_font)
            p.paragraph_format.space_after = Pt(0)
            q = c.add_paragraph()
            rr = q.add_run(label)
            rr.font.size = Pt(10)
            rr.font.color.rgb = _rgb(WHITE)
            q.paragraph_format.space_after = Pt(0)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return self

    def image(self, path: str | Path, alt: str, caption: str | None = None, width_in: float | None = None):
        """Images always carry alt text."""
        run = self.doc.add_paragraph().add_run()
        pic = run.add_picture(str(path), width=Inches(width_in) if width_in else self._content_width)
        docpr = run._r.find(".//" + qn("wp:docPr"))
        if docpr is not None:
            docpr.set("descr", alt)
        if caption:
            self.caption(caption)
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

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        props = self.doc.core_properties
        props.title = self.title
        props.author = self.brand.name
        self.doc.save(path)
        return path
