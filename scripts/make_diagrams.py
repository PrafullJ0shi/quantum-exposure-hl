"""Three diagrams, written as plain SVG following DESIGN.md and the diagram-design rules.
Output: docs/img/<slug>.svg. The site build inlines these files."""
import datetime as dt, os, sys

PAPER, PAPER2, INK, MUTED, RULE, ACCENT = "#F6F3EC", "#ECE7DB", "#1B1A17", "#5A564C", "#CFC8B8", "#0B5C73"
SERIF = "'Source Serif 4','Source Serif Pro',Georgia,serif"
MONO = "'IBM Plex Mono',ui-monospace,Menlo,Consolas,monospace"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "img")


def head(slug, w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="{slug}-title {slug}-desc" style="min-width:{w}px;max-width:none;display:block">'
            f'<title id="{slug}-title">{title}</title><desc id="{slug}-desc">{desc}</desc>'
            f'<defs>'
            f'<marker id="{slug}-a" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>'
            f'<marker id="{slug}-ac" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACCENT}"/></marker>'
            f'</defs><rect width="{w}" height="{h}" fill="{PAPER}"/>')


def node(x, y, w, h, name, sub, note=None, focal=False):
    stroke = ACCENT if focal else INK
    sw = 1.5 if focal else 1
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{PAPER2 if not focal else PAPER}" stroke="{stroke}" stroke-width="{sw}"/>')
    cx = x + w / 2
    ty = y + 28
    s += f'<text x="{cx}" y="{ty}" text-anchor="middle" font-family="{SERIF}" font-weight="600" font-size="16" fill="{ACCENT if focal else INK}">{name}</text>'
    s += f'<text x="{cx}" y="{ty+20}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">{sub}</text>'
    if note:
        s += f'<text x="{cx}" y="{ty+38}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">{note}</text>'
    return s


def label(x, y, text, anchor="middle"):
    """Arrow label on an opaque mask. x,y = text anchor point (baseline). Width from 0.62em at 10px."""
    wd = len(text) * 6.2 + 10
    rx = x - wd / 2 if anchor == "middle" else x - 5
    return (f'<rect x="{rx:.1f}" y="{y-11}" width="{wd:.1f}" height="16" rx="2" fill="{PAPER}"/>'
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="10" letter-spacing="0.04em" fill="{MUTED}">{text}</text>')


def legend(y, w, items, note):
    s = f'<line x1="24" y1="{y-12}" x2="{w-24}" y2="{y-12}" stroke="{RULE}" stroke-width="1"/>'
    x = 24
    for kind, text in items:
        if kind == "focal":
            s += f'<rect x="{x}" y="{y}" width="14" height="10" rx="2" fill="{PAPER}" stroke="{ACCENT}" stroke-width="1.5"/>'
        elif kind == "node":
            s += f'<rect x="{x}" y="{y}" width="14" height="10" rx="2" fill="{PAPER2}" stroke="{INK}" stroke-width="1"/>'
        elif kind == "dash":
            s += f'<line x1="{x}" y1="{y+5}" x2="{x+14}" y2="{y+5}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="4,3"/>'
        s += f'<text x="{x+22}" y="{y+9}" font-family="{MONO}" font-size="10" fill="{MUTED}">{text}</text>'
        x += 22 + len(text) * 6.2 + 28
    s += f'<text x="{w-24}" y="{y+9}" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="13" fill="{MUTED}">{note}</text>'
    return s


def elbow(points, r=8, color=MUTED, dash=False, marker=None):
    """Right-angle polyline with rounded corners. points = [(x,y),...] axis-aligned."""
    d = f"M{points[0][0]} {points[0][1]}"
    for i in range(1, len(points) - 1):
        (x0, y0), (x1, y1), (x2, y2) = points[i - 1], points[i], points[i + 1]
        def toward(a, b, k):
            dx, dy = b[0] - a[0], b[1] - a[1]
            n = max(abs(dx), abs(dy)); return (a[0] + dx / n * k, a[1] + dy / n * k)
        p1 = toward((x1, y1), (x0, y0), r); p2 = toward((x1, y1), (x2, y2), r)
        d += f" L{p1[0]:.1f} {p1[1]:.1f} Q{x1} {y1} {p2[0]:.1f} {p2[1]:.1f}"
    d += f" L{points[-1][0]} {points[-1][1]}"
    da = ' stroke-dasharray="5,4"' if dash else ""
    mk = f' marker-end="url(#{marker})"' if marker else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.2"{da}{mk}/>'


def write(slug, svg):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, slug + ".svg"), "w").write(svg)


# ---------------------------------------------------------------- 1. how a key becomes public
def d_key():
    W, H = 1140, 280
    s = head("key", W, H, "How a public key becomes public",
             "Five steps from a private key to an exposed public key: private key, public key, address, first signature, recoverable key; a dashed return arrow marks the future quantum attack.")
    nw, nh, y = 148, 92, 64
    xs = [24 + i * 236 for i in range(5)]
    cy = y + nh / 2
    # arrows first
    labels = ["MULTIPLY", "KECCAK-256", "SIGN", "ECRECOVER"]
    for i in range(4):
        x0, x1 = xs[i] + nw, xs[i + 1]
        col = ACCENT if i >= 2 else MUTED
        mk = f"key-ac" if i >= 2 else "key-a"
        s += f'<line x1="{x0}" y1="{cy}" x2="{x1}" y2="{cy}" stroke="{col}" stroke-width="1.2" marker-end="url(#{mk})"/>'
    # future attack, dashed, back under the row (right edge of 5 to left edge of 1, via the bottom)
    bx5, bx1, yb = xs[4] + nw / 2, xs[0] + nw / 2, y + nh + 56
    s += elbow([(bx5, y + nh), (bx5, yb), (bx1, yb), (bx1, y + nh + 2)], color=MUTED, dash=True, marker="key-a")
    # labels (above their arrows, 8px gap)
    for i, t in enumerate(labels):
        s += label((xs[i] + nw + xs[i + 1]) / 2, cy - 14, t)
    s += label((bx5 + bx1) / 2, yb - 14, "FUTURE: SHOR")
    nodes = [("Private key", "256-bit secret", "never published"), ("Public key", "a point on a curve", "derived one way"),
             ("Address", "20 bytes of a hash", "shown on-chain"), ("First signature", "any signed action", "reveals the key"),
             ("Key is public", "anyone can derive it", "from the signature")]
    for i, (a, b, c) in enumerate(nodes):
        s += node(xs[i], y, nw, nh, a, b, c, focal=(i == 3))
    s += f'<text x="{xs[0]}" y="40" font-family="{MONO}" font-size="10" letter-spacing="0.08em" fill="{MUTED}">HIDDEN</text>'
    s += f'<text x="{xs[3]}" y="40" font-family="{MONO}" font-size="10" letter-spacing="0.08em" fill="{ACCENT}">EXPOSED FROM HERE</text>'
    s += legend(H - 36, W, [("node", "Step"), ("focal", "Step that exposes the key"), ("dash", "Needs a future quantum computer")],
                "Equal spacing shows order, not time.")
    write("key", s + "</svg>")


# ---------------------------------------------------------------- 2. control paths
def d_control():
    W, H = 1140, 380
    s = head("control", W, H, "Who controls a Hyperliquid account",
             "One owner key is the root. It approves agent wallets, can convert an account to a multisig, controls sub-accounts and vaults, and signs on HyperEVM with the same address.")
    ox, oy, ow, oh = 470, 32, 200, 72
    cw, ch, cy0 = 240, 104, 216
    xs = [36 + i * 276 for i in range(4)]
    centers = [x + cw / 2 for x in xs]
    attach = [ox + ow * k / 5 for k in (1, 2, 3, 4)]
    ys = [136, 160, 160, 136]                       # outer routes sit higher than inner routes
    txt = ["APPROVES", "CONVERTS TO", "CONTROLS", "ALSO SIGNS ON"]
    for i in range(4):
        pts = [(attach[i], oy + oh), (attach[i], ys[i]), (centers[i], ys[i]), (centers[i], cy0)]
        s += elbow(pts, color=MUTED, marker="control-a")
    # labels beside the vertical drops (8px gap), right of the line
    for i in range(4):
        ly = (ys[i] + cy0) / 2 + 4
        wd = len(txt[i]) * 6.2 + 10
        s += (f'<rect x="{centers[i]+8:.1f}" y="{ly-11:.1f}" width="{wd:.1f}" height="16" rx="2" fill="{PAPER}"/>'
              f'<text x="{centers[i]+13:.1f}" y="{ly:.1f}" font-family="{MONO}" font-size="10" letter-spacing="0.04em" fill="{MUTED}">{txt[i]}</text>')
    s += node(ox, oy, ow, oh, "Owner key", "secp256k1, signs actions", focal=True)
    kids = [("Agent wallet", "trade-only key", ["can place orders,", "cannot withdraw"]),
            ("HyperCore multisig", "signers' keys act", ["the old owner key", "can no longer act"]),
            ("Sub-account or vault", "no key of its own", ["owner or leader key", "controls it"]),
            ("HyperEVM account", "same address, same key", ["the key cannot be", "changed"])]
    for i, (a, b, c) in enumerate(kids):
        s += node(xs[i], cy0, cw, ch, a, b)
        s += f'<text x="{centers[i]}" y="{cy0+68}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">{c[0]}</text>'
        s += f'<text x="{centers[i]}" y="{cy0+84}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">{c[1]}</text>'
    s += legend(H - 36, W, [("node", "Account type"), ("focal", "Root key (exposed by its first signature)")],
                "A contract address has no key; its code decides.")
    write("control", s + "</svg>")


# ---------------------------------------------------------------- 3. roadmap timeline
def d_roadmap():
    W, H = 1140, 524
    s = head("roadmap", W, H, "Post-quantum timeline, Aug 2026 to Dec 2027",
             "Three lanes on a true time axis: research and standards, Hyperliquid, and Solana. Hyperliquid has a statement dated 4 Dec 2026 and a technical proposal due in Q1 2027; Solana targets March 2027 and end of 2027.")
    t0, t1 = dt.date(2026, 8, 1), dt.date(2028, 1, 1)
    x0, x1 = 188, 1100
    def X(d):
        return x0 + (d - t0).days / (t1 - t0).days * (x1 - x0)
    lanes = [("Research and", "standards", 124), ("Hyperliquid", "", 244), ("Solana", "", 388)]
    axis_y = 436
    ticks = [(dt.date(2026, 10, 1), "Oct 2026"), (dt.date(2027, 1, 1), "Jan 2027"), (dt.date(2027, 4, 1), "Apr 2027"),
             (dt.date(2027, 7, 1), "Jul 2027"), (dt.date(2027, 10, 1), "Oct 2027"), (dt.date(2028, 1, 1), "Jan 2028")]
    s += f'<line x1="{x0}" y1="{axis_y}" x2="{x1}" y2="{axis_y}" stroke="{INK}" stroke-width="1"/>'
    for d, t in ticks:
        x = X(d)
        s += f'<line x1="{x:.1f}" y1="48" x2="{x:.1f}" y2="{axis_y}" stroke="{RULE}" stroke-width="0.8"/>'
        s += f'<line x1="{x:.1f}" y1="{axis_y}" x2="{x:.1f}" y2="{axis_y+6}" stroke="{INK}" stroke-width="1"/>'
        s += f'<text x="{x:.1f}" y="{axis_y+22}" text-anchor="{"end" if d.year == 2028 else "middle"}" font-family="{MONO}" font-size="11" fill="{MUTED}">{t}</text>'
    s += f'<line x1="{x0}" y1="{axis_y}" x2="{x0}" y2="{axis_y+6}" stroke="{INK}" stroke-width="1"/>'
    s += f'<text x="{x0}" y="{axis_y+22}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">Aug 2026</text>'
    for a, b, y in lanes:
        s += f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{INK}" stroke-width="1"/>'
        s += f'<text x="24" y="{y-2}" font-family="{SERIF}" font-weight="600" font-size="15" fill="{INK}">{a}</text>'
        if b:
            s += f'<text x="24" y="{y+15}" font-family="{SERIF}" font-weight="600" font-size="15" fill="{INK}">{b}</text>'
    xt = X(dt.date(2026, 12, 8))
    s += f'<line x1="{xt:.1f}" y1="48" x2="{xt:.1f}" y2="{axis_y}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="4,3"/>'
    notes = ""
    def dot(d, y, focal=False):
        x = X(d)
        return f'<circle cx="{x:.1f}" cy="{y}" r="{6 if focal else 4}" fill="{ACCENT if focal else INK}"/>', x
    def note(x, y, lines, anchor="start", dy=15, color=INK):
        wd = max(len(l) for l in lines) * 7.8 + 8
        x0m = x - 4 if anchor == "start" else x - wd + 4
        t = f'<rect x="{x0m:.1f}" y="{y-12}" width="{wd:.1f}" height="{dy*len(lines)+2}" fill="{PAPER}"/>'
        for i, ln in enumerate(lines):
            t += f'<text x="{x:.1f}" y="{y+i*dy}" text-anchor="{anchor}" font-family="{SERIF}" font-size="13" fill="{color}">{ln}</text>'
        return t
    def drop(x, y0, y1):
        return f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y1}" stroke="{MUTED}" stroke-width="0.8"/>'
    body = ""
    # research lane
    c, x = dot(dt.date(2026, 8, 21), 124); body += drop(x, 124, 90) + c; notes += note(x - 4, 72, ["Google: under 500,000 physical qubits", "could break secp256k1 (estimate)"])
    c, x = dot(dt.date(2026, 10, 27), 124); body += drop(x, 124, 156) + c; notes += note(x - 4, 172, ["NIST IR 8547 final: ECDSA", "deprecated after 2030,", "disallowed after 2035"])
    # hyperliquid lane
    c, x = dot(dt.date(2026, 12, 4), 244, True); body += drop(x, 244, 274) + c; notes += note(x - 4, 290, ["4 Dec 2026: post-quantum", "is a top priority"])
    xa, xb = X(dt.date(2027, 1, 1)), X(dt.date(2027, 3, 31))
    body += f'<rect x="{xa:.1f}" y="239" width="{xb-xa:.1f}" height="10" fill="{ACCENT}"/>' + drop((xa + xb) / 2, 239, 210)
    notes += note((xa + xb) / 2 - 4, 196, ["Q1 2027: technical", "proposal due"])
    body += f'<line x1="{xb:.1f}" y1="244" x2="{x1}" y2="244" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="5,4"/>'
    notes += note(X(dt.date(2027, 5, 1)), 226, ["Testnet, then mainnet: no dates, no scheme chosen"], color=MUTED)
    # solana lane
    c, x = dot(dt.date(2026, 10, 11), 388); body += drop(x, 388, 354) + c; notes += note(x - 4, 340, ["11 Oct 2026: test cluster runs", "post-quantum signatures"])
    c, x = dot(dt.date(2027, 3, 31), 388); body += drop(x, 388, 354) + c; notes += note(x - 4, 340, ["31 Mar 2027 target:", "post-quantum asset security"])
    c, x = dot(dt.date(2027, 12, 31), 388); body += drop(x, 388, 354) + c; notes += note(x + 4, 340, ["End of 2027 target:", "post-quantum consensus"], anchor="end")
    s += body + notes
    s += f'<text x="{xt+6:.1f}" y="{axis_y-8}" font-family="{MONO}" font-size="10" fill="{MUTED}">DATA AS OF 8 DEC 2026</text>'
    s += legend(H - 36, W, [("node", "Dated event"), ("focal", "Hyperliquid milestone"), ("dash", "No date given")],
                "NIST's 2030 and 2035 dates fall outside this axis.")
    write("roadmap", s + "</svg>")


if __name__ == "__main__":
    d_key(); d_control(); d_roadmap(); print("ok")
