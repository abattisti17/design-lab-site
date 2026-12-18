"""Builds brand image files that live outside the site pages.

- brand/linkedin/: Design Lab logo and banner for the LinkedIn company page.
- designlab_html/assets/specloop/favicon-32.png and favicon-180.png from favicon.svg.

Text is drawn from the site's own Archivo variable font and saved as outlines,
so the SVGs look the same on any machine. Nothing here is linked from a page.

Needs: pip install fonttools brotli uharfbuzz cairosvg
Usage (from the repo root):  python3 tools/build_brand_files.py
"""
import io, pathlib
import cairosvg, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = ROOT / "designlab_html/assets/fonts/archivo-variable.woff2"
OUT = ROOT / "brand/linkedin"
SPECLOOP = ROOT / "designlab_html/assets/specloop"

# Tokens from css/site.css. Grid paper colors match the existing social images.
INK, PAPER, PENCIL = "#000000", "#FFFFFF", "#5B6169"
GRID_BG, GRID_LINE = "#F3F5F6", "#E4E8EA"

MULLION = '<path d="M7 3h18v22H7zM15 3v22M15 11h10" fill="none" stroke="{c}" stroke-width="2"/><path d="M3 28h26" stroke="{c}" stroke-width="4"/>'
SPECLOOP_MARK = '<path d="M7 3h18v26H7z" fill="none" stroke="{c}" stroke-width="2"/><path d="M16 10l7 13H9z" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>'

_base = TTFont(FONT)
_base.flavor = None
_cache = {}


def face(wdth, wght):
    key = (wdth, wght)
    if key not in _cache:
        f = TTFont(FONT)
        f.flavor = None
        f = instantiateVariableFont(f, {"wdth": wdth, "wght": wght})
        buf = io.BytesIO()
        f.save(buf)
        _cache[key] = (f, buf.getvalue())
    return _cache[key]


def text(s, x, y, size, wdth=100, wght=400, track=0.0, fill=INK, anchor="start"):
    """Returns (svg path element, width in px) for one line, baseline at y."""
    font, data = face(wdth, wght)
    hbf = hb.Font(hb.Face(data))
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hbf, buf, {"kern": True, "liga": True, "tnum": True})
    upem = font["head"].unitsPerEm
    scale = size / upem
    names = font.getGlyphOrder()
    gs = font.getGlyphSet()
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    pos = buf.glyph_positions
    width = sum(p.x_advance for p in pos) * scale + track * size * (len(pos) - 1)
    cx = x - (width if anchor == "end" else width / 2 if anchor == "middle" else 0)
    for info, p in zip(buf.glyph_infos, pos):
        name = names[info.codepoint]
        t = TransformPen(pen, (scale, 0, 0, -scale, cx + p.x_offset * scale, y - p.y_offset * scale))
        gs[name].draw(t)
        cx += p.x_advance * scale + track * size
    return f'<path d="{pen.getCommands()}" fill="{fill}"/>', width


def mark(svg, x, y, size, color=INK):
    s = size / 32
    return f'<g transform="translate({x} {y}) scale({s})">{svg.format(c=color)}</g>'


def save(name, svg, w, h, scales=(1,)):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.svg").write_text(svg)
    for k in scales:
        suffix = "" if k == 1 else f"@{k}x"
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / f"{name}{suffix}.png"),
                         output_width=w * k, output_height=h * k)


def logo():
    # Same as the favicon: white "DL" on black, wordmark style (125% width, 750 weight).
    S = 400
    cap = 0.355 * S  # cap height as in assets/favicon-180.png
    size = cap / 0.70  # Archivo cap height is about 0.70 em
    _, w = text("DL", 0, 0, size, 125, 750, -0.02)
    g, _ = text("DL", S / 2, S / 2 + cap / 2, size, 125, 750, -0.02, fill=PAPER, anchor="middle")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">'
           f'<rect width="{S}" height="{S}" fill="{INK}"/>{g}</svg>')
    save("design-lab-logo-400", svg, S, S, scales=(1, 2))


def banner():
    # LinkedIn's Page cover is 4200x700 (6:1). Drawn on a 1200x200 canvas and
    # rendered at 3.5x. The cropper can trim the top, bottom and sides, so all
    # text sits in the middle half, right of LinkedIn's logo (bottom left).
    W, H, K = 1200, 200, 3.5
    parts = [f'<rect width="{W}" height="{H}" fill="{GRID_BG}"/>']
    for gx in range(0, W + 1, 24):
        parts.append(f'<path d="M{gx + .5} 0V{H}" stroke="{GRID_LINE}" stroke-width="1"/>')
    for gy in range(4, H + 1, 24):
        parts.append(f'<path d="M0 {gy + .5}H{W}" stroke="{GRID_LINE}" stroke-width="1"/>')

    # Title block, like the one at the foot of a drawing sheet.
    bx, by, bw, bh = 372, 50, 756, 100
    c1, c2 = 316, 220  # cell widths; third cell takes the rest
    x1, x2 = bx + c1, bx + c1 + c2
    parts.append(f'<rect x="{bx + .5}" y="{by + .5}" width="{bw}" height="{bh}" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>')
    parts.append(f'<path d="M{x1 + .5} {by}V{by + bh}M{x2 + .5} {by}V{by + bh}" stroke="{INK}" stroke-width="1"/>')

    pad = 20
    for args in (("Design Lab", bx + pad, by + 44, 34, 125, 750, -0.02),
                 ("Focused software for architecture firms.", bx + pad, by + 66, 13, 100, 400, 0, PENCIL),
                 ("designlab.fyi", bx + pad, by + 84, 13, 100, 500, 0, INK)):
        parts.append(text(*args)[0])

    def product(x, name, m, line1, line2):
        out = [mark(m, x + pad, by + 19, 20)]
        out.append(text(name, x + pad + 27, by + 35, 20, 125, 750, -0.02)[0])
        out.append(text(line1, x + pad, by + 66, 13, 100, 400, 0, PENCIL)[0])
        out.append(text(line2, x + pad, by + 84, 13, 100, 400, 0, PENCIL)[0])
        return out

    # Descriptors exactly as in each product page footer.
    parts += product(x1, "Specloop", SPECLOOP_MARK, "The agent that runs", "your spec reviews.")
    parts += product(x2, "Mullion", MULLION, "The Monday fee check for", "architecture firms.")

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(W * K)}" height="{int(H * K)}" viewBox="0 0 {W} {H}">'
           + "".join(parts) + "</svg>")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "design-lab-banner-4200x700.svg").write_text(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / "design-lab-banner-4200x700.png"),
                     output_width=int(W * K), output_height=int(H * K))


def specloop_favicons():
    svg = (SPECLOOP / "favicon.svg").read_bytes()
    for px in (32, 180):
        cairosvg.svg2png(bytestring=svg, write_to=str(SPECLOOP / f"favicon-{px}.png"),
                         output_width=px, output_height=px)


if __name__ == "__main__":
    logo()
    banner()
    specloop_favicons()
    print("Wrote", OUT, "and", SPECLOOP)
