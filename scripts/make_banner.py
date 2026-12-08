"""Banner: the project name in outlines (no font needed when GitHub renders the image), one accent rule."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT = sys.argv[1]; OUT = sys.argv[2]
NAME = "quantum-exposure-hl"
PAPER, INK, ACCENT = "#F6F3EC", "#1B1A17", "#0B5C73"
W, H, SIZE, X, BASE = 1280, 240, 96, 64, 144
f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
s = SIZE / upm
pen = SVGPathPen(gs, ntos=lambda v: ("%.2f" % v).rstrip("0").rstrip("."))
x = 0
for ch in NAME:
    g = cmap[ord(ch)]
    tp = TransformPen(pen, (s, 0, 0, -s, x, 0))
    gs[g].draw(tp)
    x += gs[g].width * s
d = pen.getCommands()
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME}">
  <title>{NAME}</title>
  <rect width="{W}" height="{H}" fill="{PAPER}"/>
  <path transform="translate({X} {BASE})" d="{d}" fill="{INK}"/>
  <rect x="{X}" y="{BASE+44}" width="64" height="4" fill="{ACCENT}"/>
  <rect x="{X}" y="{H-20}" width="{W-2*X}" height="1" fill="{INK}" fill-opacity="0.18"/>
</svg>
'''
open(OUT, "w").write(svg)
print("width of name", round(x), "ends at", round(X + x))
