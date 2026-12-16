"""Brand loading and colour helpers shared by BrandOS docs and slides.

This file is identical in docs/brandos_docs/brand.py and slides/brandos_slides/brand.py.
The Check workflow fails if the two copies differ, so change both together.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WHITE = "#FFFFFF"
BLACK = "#000000"


# ---------- colour maths ----------
def rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def hexc(c) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v))):02X}" for v in c)


def mix(a: str, b: str, t: float) -> str:
    ra, rb = rgb(a), rgb(b)
    return hexc([x + (y - x) * t for x, y in zip(ra, rb)])


def luminance(h: str) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def deepen(h: str, target: float = 4.7, on: str = WHITE) -> str:
    """Darken toward black until `on` text reaches the target contrast."""
    c, t = h, 0.0
    while contrast(c, on) < target and t <= 1:
        t += 0.02
        c = mix(h, BLACK, t)
    return c


# ---------- brand ----------
@dataclass
class Brand:
    name: str
    slug: str
    primary: str
    secondary: str
    accent: str
    font: str
    heading_font: str
    mono_font: str = "Consolas"
    gradient: list[str] = field(default_factory=list)
    logo: Path | None = None
    logo_on_dark: Path | None = None
    voice: dict = field(default_factory=dict)
    # Separate font families per weight, when the brand's fonts ship that way (for example "Family Demi Bold").
    faces: dict = field(default_factory=dict)
    # Font files per weight, used to embed the fonts in documents when the licence allows it.
    font_files: dict = field(default_factory=dict)
    # Status colours from brand.json (success, warning, danger). Missing ones come from the brand's own roles.
    states: dict = field(default_factory=dict)
    # Letter spacing for everything in the brand font, as a fraction of the font size (-0.04 = -4%).
    tracking: float = 0.0

    def face(self, weight: str = "regular") -> tuple[str, bool]:
        """(font name, bold flag) for regular, medium, semibold or bold. Uses the real weight when the
        brand's fonts have one; otherwise the base family with Office's bold."""
        if weight in self.faces:
            return self.faces[weight], False
        if weight == "semibold" and "bold" in self.faces:
            return self.faces["bold"], False
        if weight == "medium" and "regular" in self.faces:
            return self.faces["regular"], False
        return self.font, weight in ("semibold", "bold")

    # Text-safe and surface colours, all derived from the brand
    @property
    def ink(self) -> str:  # body text: near black with a trace of the primary
        return mix(self.primary, BLACK, 0.86)

    @property
    def muted(self) -> str:  # metadata, captions
        return deepen(mix(self.ink, WHITE, 0.42), 4.6)

    @property
    def deep(self) -> list[str]:  # primary, secondary, accent, each safe for white text
        return [deepen(self.primary), deepen(self.secondary), deepen(self.accent)]

    @property
    def heading(self) -> str:  # heading colour on white
        return deepen(self.primary, 7.0)

    @property
    def tint(self) -> str:  # quiet surface
        return mix(self.primary, WHITE, 0.93)

    @property
    def line(self) -> str:  # borders
        return mix(self.primary, WHITE, 0.80)

    def status(self, kind: str = "note") -> tuple[str, str, str]:
        """(fill, edge, ink) for a note, success, warning or error surface. Brand colours only:
        brand.json success, warning and danger when set, otherwise primary, accent, secondary."""
        base = {
            "note": self.primary,
            "success": self.states.get("success", self.accent),
            "warning": self.states.get("warning", self.secondary),
            "error": self.states.get("danger", deepen(self.secondary, 6.0)),
        }.get(kind, self.primary)
        return mix(base, WHITE, 0.93), mix(base, WHITE, 0.75), deepen(base)

    @property
    def night(self) -> str:
        return mix(self.gradient[0], BLACK, 0.85)


WEIGHTS = {400: "regular", 500: "medium", 600: "semibold", 700: "bold"}


def scan_fonts(folder: str | Path) -> tuple[dict, dict]:
    """Read upright font files in a folder: {weight: family name}, {weight: path}. Embedding-restricted fonts are skipped for embedding."""
    from fontTools.ttLib import TTFont
    faces, files = {}, {}
    for f in sorted(Path(folder).glob("*")):
        if f.suffix.lower() not in (".otf", ".ttf"):
            continue
        t = TTFont(f, lazy=True)
        os2 = t["OS/2"]
        if os2.fsSelection & 1 or "oblique" in f.name.lower() or "italic" in f.name.lower():
            continue
        w = WEIGHTS.get(os2.usWeightClass)
        if not w:
            continue
        faces[w] = t["name"].getDebugName(1)
        if not (os2.fsType & 0x0002):  # 0x2 = restricted licence embedding: never embed
            files[w] = f
    return faces, files


def parse_tracking(v) -> float:
    """"-0.04em" or "-4%" -> -0.04. Anything else -> 0."""
    m = re.fullmatch(r"\s*(-?\d*\.?\d+)(em|%)\s*", str(v or ""))
    if not m:
        return 0.0
    return float(m.group(1)) / (100 if m.group(2) == "%" else 1)


def load_brand(path: str | Path, gradient: list[str] | None = None, fonts_dir: str | Path | None = None) -> Brand:
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    colors = data.get("colors", {})
    primary = colors["primary"]
    secondary = colors.get("secondary", primary)
    accents = colors.get("accents") or [secondary]
    accent = accents[0]
    fonts = data.get("fonts", {})
    sans = fonts.get("sans", {}).get("family", "Calibri")
    display = fonts.get("display", {}).get("family")
    uses_display = data.get("typography", {}).get("headings") == "display" and display
    stops = gradient or [primary, mix(primary, accent, 0.5), accent, secondary]
    logo = data.get("logo", {})
    base = path.parent

    def raster(p):  # Office files need PNG or JPG; SVG logos fall back to a letter mark
        if not p:
            return None
        q = (base / p).resolve()
        return q if q.suffix.lower() in (".png", ".jpg", ".jpeg") and q.exists() else None

    return Brand(
        name=data["name"],
        slug=data.get("slug") or data["name"].lower().replace(" ", "-"),
        primary=primary, secondary=secondary, accent=accent,
        font=sans, heading_font=display if uses_display else sans,
        mono_font=fonts.get("mono", {}).get("family", "Consolas"),
        gradient=[deepen(s) for s in stops],
        logo=raster(logo.get("mark") or logo.get("primary")),
        logo_on_dark=raster(logo.get("onDark")),
        voice=data.get("voice", {}),
        states={k: colors[k] for k in ("success", "warning", "danger") if isinstance(colors.get(k), str)},
        tracking=parse_tracking(fonts.get("sans", {}).get("letterSpacing")),
        **(dict(zip(("faces", "font_files"), scan_fonts(fonts_dir))) if fonts_dir else {}),
    )


# ---------- generated images ----------
def _gradient_strip(stops: list[str], w: int, h: int, angle: float = 0.0) -> Image.Image:
    """Linear gradient through the stops, left to right, tilted by `angle` (0 to 1 of the height)."""
    img = Image.new("RGB", (w, h))
    px = img.load()
    cols = [rgb(s) for s in stops]
    n = len(cols) - 1
    for x in range(w):
        for y in range(0, h, 1 if h < 64 else 2):
            t = (x / max(1, w - 1)) * (1 - angle) + (y / max(1, h - 1)) * angle
            t = min(max(t, 0), 1) * n
            i = min(int(t), n - 1)
            f = t - i
            c = tuple(round(cols[i][k] + (cols[i + 1][k] - cols[i][k]) * f) for k in range(3))
            px[x, y] = c
            if h >= 64 and y + 1 < h:
                px[x, y + 1] = c
    return img


def gradient_bar(brand: Brand, path: Path, w: int = 2400, h: int = 12) -> Path:
    _gradient_strip(brand.gradient, w, h).save(path)
    return path


def _glow(img: Image.Image, cx: float, cy: float, r: float, colour: str, strength: float) -> Image.Image:
    w, h = img.size
    layer = Image.new("RGB", (w, h), colour)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    rr = r * max(w, h)
    d.ellipse([cx * w - rr, cy * h - rr, cx * w + rr, cy * h + rr], fill=round(255 * strength))
    mask = mask.filter(ImageFilter.GaussianBlur(rr / 2.2))
    return Image.composite(layer, img, mask)


def _arcs(img: Image.Image, opacity: float = 0.16) -> Image.Image:
    w, h = img.size
    over = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    a = round(255 * opacity)
    cx, cy = w * 0.86, h * 1.05
    for r, k in ((h * 0.8, 1.0), (h * 0.55, 0.8)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, round(a * k)), width=max(2, h // 120))
    return Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")


def surface(brand: Brand, kind: str, path: Path, w: int = 1920, h: int = 1080) -> Path:
    """Brand surfaces, every one dark enough for white text.
    kind: gradient, primary, secondary, accent, blend, night."""
    p, s, a = brand.deep
    if kind == "gradient":
        img = _gradient_strip(brand.gradient, w, h, 0.3)
        img = _arcs(img)
    elif kind == "primary":
        img = Image.new("RGB", (w, h), p)
        img = _glow(img, 0.9, 0.05, 0.45, s, 0.35)
        img = _arcs(img, 0.12)
    elif kind == "secondary":
        img = _gradient_strip([mix(s, BLACK, 0.15), s], w, h, 0.3)
        img = _glow(img, 0.85, 0.0, 0.4, p, 0.4)
        img = _arcs(img, 0.18)
    elif kind == "accent":
        img = _gradient_strip([mix(a, BLACK, 0.3), a], w, h, 0.4)
        img = _glow(img, 0.9, 0.05, 0.4, p, 0.45)
        img = _arcs(img, 0.16)
    elif kind == "blend":
        img = _gradient_strip([p, a], w, h, 0.3)
        img = _arcs(img, 0.14)
    elif kind == "night":
        img = Image.new("RGB", (w, h), brand.night)
        img = _glow(img, 0.9, 1.0, 0.45, s, 0.45)
        img = _glow(img, 1.0, 0.0, 0.35, a, 0.4)
        img = _arcs(img, 0.1)
    else:
        raise ValueError(f"Unknown surface {kind!r}")
    img.save(path, quality=92)
    return path


def letter_mark(brand: Brand, path: Path, on_dark: bool = False, size: int = 256) -> Path:
    """A rounded square with the brand's first letter, used when brand.json has no PNG logo."""
    if (brand.logo_on_dark if on_dark else brand.logo):
        return brand.logo_on_dark if on_dark else brand.logo  # type: ignore[return-value]
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=size // 4.5, fill=255)
    bg = Image.new("RGBA", (size, size), WHITE) if on_dark else _gradient_strip([brand.deep[0], brand.deep[2]], size, size, 0.5).convert("RGBA")
    img.paste(bg, (0, 0), mask)
    d = ImageDraw.Draw(img)
    letter = brand.name.strip()[0].upper()
    font = None
    for cand in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
        try:
            font = ImageFont.truetype(cand, size // 2)
            break
        except OSError:
            continue
    font = font or ImageFont.load_default()
    box = d.textbbox((0, 0), letter, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text(((size - tw) / 2 - box[0], (size - th) / 2 - box[1]), letter, font=font,
           fill=brand.deep[0] if on_dark else WHITE)
    img.save(path)
    return path


AURAS = (
    # (x, y, radius, colour role, strength): x and y as shares of the width and height, radius of the long side
    ((1.0, -0.08, 0.36, "s", 0.20), (0.74, -0.14, 0.30, "a", 0.22), (0.92, 0.4, 0.18, "p", 0.05)),     # top right
    ((-0.05, 1.05, 0.55, "p", 0.16), (0.3, 1.15, 0.38, "s", 0.12), (1.05, 0.0, 0.22, "a", 0.10)),      # wide, from the bottom left
    ((0.02, -0.1, 0.24, "s", 0.24), (0.98, 1.05, 0.30, "a", 0.18)),                                      # small and bright, opposite corners
)
GLOWS = (
    ((0.05, 1.05, 0.62, "p", 0.85), (0.38, 1.0, 0.42, "s", 0.45), (1.0, -0.1, 0.4, "a", 0.35)),        # bottom left, broad
    ((1.0, 1.0, 0.45, "p", 0.9), (0.78, 1.1, 0.26, "s", 0.55)),                                         # bottom right, tighter
    ((0.5, -0.2, 0.75, "p", 0.7), (0.12, 0.0, 0.3, "a", 0.3), (0.9, -0.05, 0.28, "s", 0.4)),           # from the top, wide and soft
)


def aura(brand: Brand, path: Path, w: int = 1920, h: int = 1080, fade: bool = False, strength: float = 1.0, variant: int = 0) -> Path:
    """The BrandOS app's light background: an off-white wash with soft brand-colour glows. Three variants
    move the light and change its size and strength. fade=True fades the bottom to white, for the top of a
    document page."""
    roles = {"p": brand.primary, "s": brand.secondary, "a": brand.accent}
    base = mix(brand.primary, WHITE, 0.985)
    img = Image.new("RGB", (w, h), base)
    for cx, cy, r, role, k in AURAS[variant % len(AURAS)]:
        img = _glow(img, cx, cy, r, mix(roles[role], WHITE, 0.45), k * strength)
    if fade:
        mask = Image.linear_gradient("L").resize((w, h))
        img = Image.composite(Image.new("RGB", (w, h), WHITE), img, mask.point(lambda v: min(255, int(v * 1.15))))
    img.save(path, quality=92)
    return path


def glow(brand: Brand, path: Path, w: int = 1920, h: int = 1080, variant: int = 0) -> Path:
    """The dark counterpart of the aura: near-black with a trace of the primary, lit by soft brand-colour
    glows. Three variants move the light and change its size and strength."""
    roles = {"p": brand.primary, "s": brand.secondary, "a": brand.accent}
    img = Image.new("RGB", (w, h), mix(brand.primary, BLACK, 0.9))
    for cx, cy, r, role, k in GLOWS[variant % len(GLOWS)]:
        img = _glow(img, cx, cy, r, roles[role], k)
    img.save(path, quality=92)
    return path


def scrim(path: Path, w: int = 1920, h: int = 1080, start: float = 0.35, colour: str = BLACK, alpha: float = 0.78) -> Path:
    """A transparent-to-dark gradient from `start` (0 to 1 of the height) to the bottom, so white text
    on a photo always reads."""
    r, g, b = rgb(colour)
    mask = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - start) / (1 - start))
        mask.putpixel((0, y), int(255 * alpha * (t ** 1.4)))
    img = Image.new("RGBA", (w, h), (r, g, b, 255))
    img.putalpha(mask.resize((w, h)))
    img.save(path)
    return path
