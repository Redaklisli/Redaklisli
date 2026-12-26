"""Builds ../banner.svg. Needs: pip install fonttools brotli uharfbuzz
Text is drawn as outlines so it looks the same on every device."""
import io, os, random
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
D = os.path.dirname(os.path.abspath(__file__))
W, H, LOOP = 1280, 320, 12.0
ROLES = ["AI & Full-Stack Developer", "RAG & Multi-Agent Systems", "FastAPI & React Apps"]

def load(name):
    f = TTFont(os.path.join(D, name)); f.flavor = None
    b = io.BytesIO(); f.save(b)
    return hb.Font(hb.Face(b.getvalue()))

def glyphs(font, text, size, x, y, spacing=0):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(font, buf)
    s = size / font.face.upem
    out = []
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        font.draw_glyph_with_pen(i.codepoint, TransformPen(pen, (s, 0, 0, -s, x + p.x_offset * s, y - p.y_offset * s)))
        x += p.x_advance * s + spacing
        out.append((pen.getCommands(), x))
    return out

bold, reg = (load(n) for n in ("ibm-plex-sans-latin-600-normal.woff2", "ibm-plex-sans-latin-400-normal.woff2"))
css, body = [], []
pc = lambda t: f"{t / LOOP * 100:.2f}%"

# Background network
random.seed(11)
# Staggered grid with a little jitter keeps the spacing even
pts = [(632 + c * 100 + (r % 2) * 46 + random.uniform(-13, 13), 36 + r * 62 + random.uniform(-10, 10)) for c in range(6) for r in range(5)]
edges = [(i, j) for i, a in enumerate(pts) for j, b in enumerate(pts) if i < j and (a[0]-b[0])**2 + (a[1]-b[1])**2 < 106**2]
body.append('<g class="net"><path d="' + "".join(f"M{pts[i][0]:.0f} {pts[i][1]:.0f}L{pts[j][0]:.0f} {pts[j][1]:.0f}" for i, j in edges) + '" stroke="#1D4470" stroke-width="1.5"/>')
for k, (x, y) in enumerate(pts):
    body.append(f'<circle class="n" style="animation-delay:-{k*0.37%4:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="4"/>')
for k, (i, j) in enumerate(random.sample(edges, 12)):
    a, b = pts[i], pts[j]
    css.append(f"@keyframes p{k}{{0%{{transform:translate({a[0]:.0f}px,{a[1]:.0f}px);opacity:0}}15%,85%{{opacity:1}}to{{transform:translate({b[0]:.0f}px,{b[1]:.0f}px);opacity:0}}}}")
    body.append(f'<circle class="p" style="animation:p{k} {2.6+k%3*.7:.1f}s {-k*.6:.1f}s linear infinite" r="3.5"/>')
body.append("</g>")

body.append('<path fill="#fff" d="' + "".join(g for g, _ in glyphs(bold, "Reda Klisli", 104, 72, 160, -3)) + '"/>')

# Typed roles: each letter switches on and off on its own schedule
caret = []
for r, role in enumerate(ROLES):
    t0, slot = r * LOOP / len(ROLES), LOOP / len(ROLES)
    gs = glyphs(reg, role, 38, 72, 232); n = len(gs)
    caret.append((t0, 72))
    for k, (d, x) in enumerate(gs):
        on, off = t0 + .2 + k * 1.2 / n, t0 + slot - .1 - (k + 1) * .5 / n
        css.append(f"@keyframes r{r}g{k}{{0%{{opacity:0}}{pc(on)}{{opacity:1}}{pc(off)}{{opacity:0}}to{{opacity:0}}}}")
        body.append(f'<path class="g" style="animation-name:r{r}g{k}" fill="#5DCAA5" opacity="{0 if r else 1}" d="{d}"/>')
        caret += [(on, x), (off, gs[k-1][1] if k else 72)]
caret.sort()
css.append("@keyframes c{" + "".join(f"{pc(t)}{{transform:translateX({x+5:.1f}px)}}" for t, x in caret) + "}")
body.append('<rect class="c" x="0" y="200" width="3" height="40" fill="#5DCAA5"/>')
css.append(f""".g{{animation:{LOOP}s step-end infinite}}.c{{animation:c {LOOP}s step-end infinite}}
.n{{fill:#2F6A9F;animation:n 4s ease-in-out infinite}}.p{{fill:#5DCAA5}}
@keyframes n{{50%{{fill:#5DCAA5}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.p,.c{{display:none}}}}""")
open(os.path.join(D, "..", "banner.svg"), "w").write(
 f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Reda Klisli, AI and Full-Stack Developer"><style>{"".join(css)}</style><rect width="{W}" height="{H}" rx="12" fill="#0B1F3A"/>{"".join(body)}</svg>')
