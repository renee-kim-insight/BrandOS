"""Embed the brand's fonts in a .docx, so it renders in the brand font on computers that don't have it.

Only fonts whose licence flag (OS/2 fsType) allows embedding are passed in; see brand.scan_fonts.
Word embeds TrueType outlines, so CFF-based .otf files are converted first.
"""
from __future__ import annotations

import io
import re
import uuid
import zipfile
from pathlib import Path

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
FONT_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font"
ODTTF = "application/vnd.openxmlformats-officedocument.obfuscatedFont"


def to_truetype(path: Path) -> bytes:
    font = TTFont(path)
    if "glyf" not in font:
        order = font.getGlyphOrder()
        gs = font.getGlyphSet()
        glyf = newTable("glyf")
        glyf.glyphOrder = order
        glyf.glyphs = {}
        for name in order:
            pen = TTGlyphPen(gs)
            try:
                gs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
            except Exception:
                pen = TTGlyphPen(gs)
            glyf.glyphs[name] = pen.glyph()
        font["glyf"] = glyf
        font["loca"] = newTable("loca")
        maxp = font["maxp"]
        maxp.tableVersion = 0x00010000
        for k in ("maxZones", "maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs",
                  "maxStackElements", "maxSizeOfInstructions", "maxComponentElements"):
            setattr(maxp, k, 0)
        maxp.maxZones = 1
        for k in ("maxPoints", "maxContours", "maxCompositePoints", "maxCompositeContours", "maxComponentDepth"):
            setattr(maxp, k, 0)
        font["head"].glyphDataFormat = 0
        post = font["post"]
        post.formatType = 2.0
        post.extraNames = []
        post.mapping = {}
        del font["CFF "]
        if "VORG" in font:
            del font["VORG"]
        font.sfntVersion = "\x00\x01\x00\x00"
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


def _obfuscate(data: bytes, guid: str) -> bytes:
    hexs = re.sub(r"[^0-9A-Fa-f]", "", guid)
    key = bytes(int(hexs[i:i + 2], 16) for i in range(30, -1, -2))
    head = bytes(b ^ key[i % 16] for i, b in enumerate(data[:32]))
    return head + data[32:]


def embed_fonts(docx: Path, brand) -> None:
    files = {}
    for weight, path in brand.font_files.items():
        name = brand.faces.get(weight)
        if name and name not in files:
            files[name] = path
    if not files:
        return
    src = zipfile.ZipFile(docx)
    parts = {n: src.read(n) for n in src.namelist()}
    src.close()

    table = parts["word/fontTable.xml"].decode("utf-8")
    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i, (name, path) in enumerate(files.items(), start=1):
        guid = "{" + str(uuid.uuid4()).upper() + "}"
        parts[f"word/fonts/font{i}.odttf"] = _obfuscate(to_truetype(path), guid)
        rels.append(f'<Relationship Id="rIdF{i}" Type="{FONT_REL}" Target="fonts/font{i}.odttf"/>')
        embed = f'<w:embedRegular r:id="rIdF{i}" w:fontKey="{guid}"/>'
        entry = re.search(rf'<w:font w:name="{re.escape(name)}">(.*?)</w:font>', table, re.S)
        if entry:
            table = table.replace(entry.group(0), entry.group(0).replace("</w:font>", embed + "</w:font>"))
        else:
            table = table.replace("</w:fonts>", f'<w:font w:name="{name}"><w:family w:val="swiss"/><w:pitch w:val="variable"/>{embed}</w:font></w:fonts>')
    rels.append("</Relationships>")
    if 'xmlns:r="' not in table[:600]:
        table = table.replace("<w:fonts ", f'<w:fonts xmlns:r="{R}" ', 1)
    parts["word/fontTable.xml"] = table.encode("utf-8")
    parts["word/_rels/fontTable.xml.rels"] = "".join(rels).encode("utf-8")

    ct = parts["[Content_Types].xml"].decode("utf-8")
    if 'Extension="odttf"' not in ct:
        ct = ct.replace("<Default ", f'<Default Extension="odttf" ContentType="{ODTTF}"/><Default ', 1)
    parts["[Content_Types].xml"] = ct.encode("utf-8")

    settings = parts["word/settings.xml"].decode("utf-8")
    if "embedTrueTypeFonts" not in settings:
        m = re.search(r"<w:zoom[^>]*/>", settings)
        if m:
            settings = settings.replace(m.group(0), m.group(0) + "<w:embedTrueTypeFonts/>", 1)
        else:
            settings = re.sub(r"(<w:settings[^>]*>)", r"\1<w:embedTrueTypeFonts/>", settings, count=1)
    parts["word/settings.xml"] = settings.encode("utf-8")

    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", parts.pop("[Content_Types].xml"))
        for n, data in parts.items():
            z.writestr(n, data)
