"""Generates the profile SVGs (light + dark) into assets/.
Fonts = GitHub's own system stack, colors = GitHub Primer, so images blend with the page."""
import math, os

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

T = {
    "light": dict(fg="#1f2328", muted="#59636e", border="#d1d9e0", soft="#f6f8fa", ok="#1a7f37",
                  top="#eaeef2", left="#c8d1da", right="#9aa5b1",
                  rtop="#59636e", rleft="#424a53", rright="#32383f", door="#c8102e", win="#59636e", bg="#ffffff", node="#59636e", link="#c8d1da", acc="#8250df", acc2="#8250df", core="#fbefff", star="#6e7781", dust_op=0.10),
    "dark": dict(fg="#f0f6fc", muted="#9198a1", border="#3d444d", soft="#151b23", ok="#3fb950",
                 top="#59636e", left="#3d444d", right="#2a313c",
                 rtop="#d1d9e0", rleft="#9198a1", rright="#6e7781", door="#e5534b", win="#151b23", bg="#0d1117", node="#c9d1d9", link="#3d444d", acc="#8957e5", acc2="#d2a8ff", core="#fff8f0", star="#e6edf3", dust_op=0.22),
}


def svg(w, h, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>text{{font-family:{SANS}}} .m{{font-family:{MONO}}}{style}</style>{body}</svg>')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------- header: Hubble photo of M101 rotating, with an Obsidian-like graph on its star clusters ----------
# Galaxy image: M101 (Pinwheel Galaxy), ESA/Hubble heic0602a, NASA, ESA, CFHT, NOAO, K. Kuntz, F. Bresolin,
# J. Trauger, J. Mould, Y.-H. Chu, STScI (CC BY 4.0). Source crop kept in _src/m101.jpg.
BANNER_BG = (13, 17, 23)


def galaxy_image(size=560):
    import base64, io
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    im = Image.open(os.path.join(os.path.dirname(__file__), "m101.jpg")).convert("RGB").resize((size, size), Image.LANCZOS)
    im = ImageChops.subtract(im, Image.new("RGB", im.size, (9, 9, 12)))         # lift the photo's black level
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((size * .1, size * .1, size * .9, size * .9), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(size * .07))                    # soft round fade
    lit = ImageChops.multiply(im, Image.merge("RGB", (mask, mask, mask)))
    out = ImageChops.add(Image.new("RGB", im.size, BANNER_BG), lit)            # additive light over banner colour
    buf = io.BytesIO(); out.save(buf, "JPEG", quality=84, optimize=True, progressive=True)
    # star clusters for the graph: bright, blue-ish local maxima
    small = im.resize((140, 140), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    px = small.load(); cand = []
    for y in range(2, 138):
        for x in range(2, 138):
            r, g, b = px[x, y]
            rr = math.hypot(x - 70, y - 70) / 70
            if not .18 < rr < .78:
                continue
            v = r + g + b + 2 * (b - r)
            if all(v >= sum(px[x + i, y + j]) + 2 * (px[x + i, y + j][2] - px[x + i, y + j][0])
                   for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)):
                cand.append((v, x / 140 - .5, y / 140 - .5))
    cand.sort(reverse=True); pts = []
    for v, x, y in cand:
        if all(math.dist((x, y), q) > .07 for q in pts):
            pts.append((x, y))
        if len(pts) >= 40:
            break
    return base64.b64encode(buf.getvalue()).decode(), pts


def header(theme):
    import random
    c = T[theme]; rnd = random.Random(3)
    W, H, D, gx, gy, tilt = 880, 250, 400, 650, 125, 0.6
    b64, pts = galaxy_image()
    style = (".spin{animation:spin 150s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
             ".tw{animation:tw 3.5s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}"
             "@keyframes pulse{0%{r:4;opacity:.55}70%,100%{r:11;opacity:0}}"
             ".p{animation:pulse 2.2s ease-out infinite}"
             "@media (prefers-reduced-motion:reduce){.spin,.tw,.p{animation:none}}")
    fg, muted, ok = "#f0f6fc", "#9198a1", "#3fb950"
    o = [f'<defs><clipPath id="cl"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
         f'<filter id="gl" x="-3" y="-3" width="7" height="7"><feGaussianBlur stdDeviation="1.6"/></filter></defs>',
         f'<g clip-path="url(#cl)"><rect width="{W}" height="{H}" fill="rgb{BANNER_BG}"/>']
    for _ in range(110):  # static background stars
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        tw = f' class="tw" style="animation-delay:-{rnd.uniform(0, 3.5):.1f}s"' if rnd.random() < .25 else ""
        col = rnd.choice(("#ffffff", "#ffffff", "#cfe0ff", "#ffe8c4"))
        o.append(f'<circle{tw} cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice((.5, .6, .8, 1.1))}" fill="{col}" opacity="{rnd.uniform(.25, .8):.2f}"/>')
    o.append(f'<g transform="translate({gx} {gy}) scale(1 {tilt})"><g class="spin">'
             f'<image href="data:image/jpeg;base64,{b64}" x="{-D/2}" y="{-D/2}" width="{D}" height="{D}"/>')
    P = [(x * D, y * D) for x, y in pts]
    edges = set()
    for i in range(len(P)):
        for j in sorted((j for j in range(len(P)) if j != i), key=lambda j: math.dist(P[i], P[j]))[:2]:
            if math.dist(P[i], P[j]) < D * .2:
                edges.add((min(i, j), max(i, j)))
    for i, j in edges:
        o.append(f'<line x1="{P[i][0]:.1f}" y1="{P[i][1]:.1f}" x2="{P[j][0]:.1f}" y2="{P[j][1]:.1f}" '
                 f'stroke="#cfe0ff" stroke-opacity=".28" stroke-width="1"/>')
    for k, (x, y) in enumerate(P):
        if k < 5:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#d2a8ff" opacity=".8" filter="url(#gl)"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2 if k < 5 else 1.4}" fill="{"#e9d8ff" if k < 5 else "#ffffff"}" opacity=".9"/>')
    # public projects appear one at a time on a star; counter-rotation + inverse tilt keep the label upright
    STEP, SHOW = 4.0, 3.4
    cyc = STEP * len(PROJECTS)
    order = sorted(range(len(P)), key=lambda k: math.hypot(*P[k]))[:len(PROJECTS)]
    rnd.shuffle(order)
    for n, ((name, lang), k) in enumerate(zip(PROJECTS, order)):
        x, y = P[k]
        label = f"{name} · {lang}"
        w = len(label) * 6.7 + 18
        o.append(f'<g transform="translate({x:.1f} {y:.1f})"><g class="cr"><g transform="scale(1 {1/tilt:.4f})">'
                 f'<g class="pj" style="animation-delay:{n*STEP:.1f}s">'
                 f'<circle r="7" fill="none" stroke="#d2a8ff" stroke-width="1.4"/><circle r="2.6" fill="#ffffff"/>'
                 f'<line x1="0" y1="-8" x2="0" y2="-16" stroke="#d2a8ff" stroke-opacity=".7"/>'
                 f'<rect x="{-w/2:.1f}" y="-38" width="{w:.1f}" height="22" rx="11" fill="#0d1117" fill-opacity=".82" stroke="#d2a8ff" stroke-opacity=".55"/>'
                 f'<text class="m" x="0" y="-23" font-size="11" text-anchor="middle" fill="#f0f6fc">{esc(label)}</text>'
                 f'</g></g></g></g>')
    vis = SHOW / cyc * 100
    style += (f".cr{{animation:cr 150s linear infinite}}@keyframes cr{{to{{transform:rotate(-360deg)}}}}"
              f".pj{{opacity:0;animation:pj {cyc:.0f}s ease-in-out infinite}}"
              f"@keyframes pj{{0%{{opacity:0;transform:translateY(4px)}}{vis*.12:.2f}%{{opacity:1;transform:none}}"
              f"{vis*.88:.2f}%{{opacity:1;transform:none}}{vis:.2f}%,100%{{opacity:0}}}}"
              ".cr,.pj{transform-box:view-box}")
    o.append('</g></g>')
    o.append(f'<text x="40" y="84" font-size="38" font-weight="600" fill="{fg}" letter-spacing="-0.6">Tom Galvan</text>'
             f'<text x="41" y="122" font-size="17" fill="{muted}">AI &amp; data student at ECE Paris. I build ML models,</text>'
             f'<text x="41" y="146" font-size="17" fill="{muted}">LLM-powered tools and the apps around them.</text>'
             f'<circle class="p" cx="47" cy="190" r="4" fill="{ok}"/><circle cx="47" cy="190" r="4" fill="{ok}"/>'
             f'<text class="m" x="62" y="195" font-size="13.5" fill="{fg}">open to a 6-month AI / ML internship · April 2027</text>'
             f'<text class="m" x="{W-16}" y="{H-12}" font-size="9" text-anchor="end" fill="{muted}" opacity=".7">M101 · NASA, ESA / Hubble</text>')
    o.append(f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{c["border"] if theme == "dark" else "#0d1117"}"/>')
    return svg(W, H, "".join(o), style)


PROJECTS = [("minecraft-house-ai", "Python"), ("ai-pdf-sorter", "Python"), ("voltaire-ocr-llm", "C++"),
    ("retardscope-tgv", "Python"), ("cinedeck", "TypeScript"), ("ai-lore-video-generator", "Python"),
    ("archidia-web", "Astro"), ("portfolio", "JavaScript"), ("ml-scikit-learn-basics", "Python"),
    ("lol-match-notifier", "Python"), ("tesseract-ocr-test", "C++"), ("numerical-simulation", "Python"),
    ("quoridor", "C"), ("deezer-discord-rpc", "Python"), ("mysql-advanced-sql", "Python"), ("ece-cooked", "C"),
    ("computer-inventory-java", "Java"), ("WorldCupStats", "C#"), ("ece-type-shooter", "C"),
    ("lol-tracker-peufra", "Python"), ("c-data-structures", "C"), ("TaskFlow", "HTML"), ("allegro-platformer", "C"),
    ("tournament-manager", "Python"), ("SoWeSign", "Java"), ("minesweeper-c", "C"), ("csharp-winforms-labs", "C#"),
    ("lol-tracker-lagrinta", "Python"), ("lol-match-notifier-v2", "Python"), ("ece-coursework", "C")]


# ---------- link pills ----------
def pill(theme, label, w):
    c = T[theme]
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="33" rx="17" fill="none" stroke="{c["border"]}"/>'
            f'<text x="{w/2:.1f}" y="22" font-size="14" font-weight="500" text-anchor="middle" fill="{c["fg"]}">{esc(label)}</text>')
    return svg(w, 34, body)


# ---------- project cards ----------
ICONS = {
    "cube": "M12 2.8 20 7.4v9.2L12 21.2 4 16.6V7.4zM4 7.4l8 4.6 8-4.6M12 12v9.2",
    "doc": "M6 2.8h8l4 4v14.4H6zM14 2.8v4h4M9 12h6M9 15.5h6M9 9h2.5",
    "spell": "M4 17 8.5 5h1L14 17M5.8 13h6.4M15 7h5M15 11h5M3 21c1.2-1.3 2.3-1.3 3.5 0s2.3 1.3 3.5 0 2.3-1.3 3.5 0 2.3 1.3 3.5 0 2.3-1.3 3.5 0",
    "chart": "M3.5 3.5v17h17M7 15l3.5-4.5 3 2.5L19 6.5",
    "play": "M3.5 5.5h17v13h-17zM10 9v6l5-3z",
    "site": "M3 4.5h18v15H3zM3 8.5h18M6 6.5h.01M8.5 6.5h.01M7 12h5v4.5H7zM14.5 12H18M14.5 14.5H18",
}


def card(theme, name, icon, lines, meta):
    c = T[theme]
    w, h = 440, 170
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="none" stroke="{c["border"]}"/>'
            f'<g transform="translate(24 24)"><path d="{ICONS[icon]}" fill="none" stroke="{c["fg"]}" '
            f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></g>'
            f'<text x="60" y="42" font-size="17" font-weight="600" fill="{c["fg"]}">{esc(name)}</text>'
            f'<path d="M404 30l8-8M405.5 22H412v6.5" fill="none" stroke="{c["muted"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    for i, l in enumerate(lines):
        body += f'<text x="24" y="{84 + i*23}" font-size="15" fill="{c["muted"]}">{esc(l)}</text>'
    body += (f'<line x1="24" y1="{h-46}" x2="{w-24}" y2="{h-46}" stroke="{c["border"]}" stroke-dasharray="2 4"/>'
             f'<text class="m" x="24" y="{h-20}" font-size="12.5" fill="{c["muted"]}">{esc(meta)}</text>')
    return svg(w, h, body)


CARDS = [
    ("buildscan", "BuildScan", "cube",
     ["3D CNN that tells houses apart from other", "Minecraft builds: 94.4 % accuracy."],
     "PyTorch · FastAPI · Three.js · team of 4"),
    ("pdf-sorter", "ai-pdf-sorter", "doc",
     ["A vision LLM reads handwritten scans and", "files them, with a human-review queue."],
     "Claude API · Pydantic · Python"),
    ("voltaire", "voltaire-ocr-llm", "spell",
     ["Screen OCR checked by two LLMs in parallel", "to catch French grammar mistakes."],
     "C++ · Tesseract · Groq · Gemini"),
    ("retardscope", "retardscope-tgv", "chart",
     ["Predicting TGV delays from SNCF data", "since 2018, weather and calendar."],
     "Python · pandas · SNCF API · in progress"),
    ("lore-video", "ai-lore-video-generator", "play",
     ["Short videos generated end to end: LLM", "script, images, voice-over and edit."],
     "Groq · Llama 3.3 · OpenCV"),
    ("archidia", "ArchidiA", "site",
     ["Website for an architecture studio:", "55 pages, Lighthouse 99 / 100."],
     "Astro · Sanity · Netlify"),
]

PILLS = [("site", "tomglv.dev ↗", 118), ("linkedin", "LinkedIn", 96), ("email", "Email", 76)]

for th in T:
    open(f"{OUT}/header-m101p-{th}.svg", "w", encoding="utf-8").write(header(th))
    for key, label, w in PILLS:
        open(f"{OUT}/link-{key}-{th}.svg", "w", encoding="utf-8").write(pill(th, label, w))
    for key, *args in CARDS:
        open(f"{OUT}/card-{key}-{th}.svg", "w", encoding="utf-8").write(card(th, *args))
print("ok")
