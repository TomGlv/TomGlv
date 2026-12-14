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
                  rtop="#59636e", rleft="#424a53", rright="#32383f", door="#c8102e", win="#59636e", bg="#ffffff"),
    "dark": dict(fg="#f0f6fc", muted="#9198a1", border="#3d444d", soft="#151b23", ok="#3fb950",
                 top="#59636e", left="#3d444d", right="#2a313c",
                 rtop="#d1d9e0", rleft="#9198a1", rright="#6e7781", door="#e5534b", win="#151b23", bg="#0d1117"),
}


def svg(w, h, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>text{{font-family:{SANS}}} .m{{font-family:{MONO}}}{style}</style>{body}</svg>')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------- header: name + status + voxel house building itself ----------
def neural_net(c, ox, oy):
    sizes, dx, dy, step = [3, 5, 5, 2], 78, 32, 0.9
    cols = [[(ox + i * dx, oy + (k - (n - 1) / 2) * dy) for k in range(n)] for i, n in enumerate(sizes)]
    out = []
    for i in range(len(cols) - 1):
        for (x1, y1) in cols[i]:
            for (x2, y2) in cols[i + 1]:
                out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["border"]}" stroke-width="1"/>')
    for i in range(len(cols) - 1):
        for (x1, y1) in cols[i]:
            for (x2, y2) in cols[i + 1]:
                out.append(f'<path class="sig" style="animation-delay:{i*step:.1f}s" d="M{x1} {y1}L{x2} {y2}" pathLength="100" '
                           f'stroke="{c["fg"]}" stroke-width="1.6" stroke-linecap="round" fill="none"/>')
    for i, col in enumerate(cols):
        for k, (x, y) in enumerate(col):
            win = i == len(cols) - 1 and k == 0
            cls = "nw" if win else "nd"
            out.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c["bg"]}" stroke="{c["muted"]}" stroke-width="1.5"/>'
                       f'<circle class="{cls}" style="animation-delay:{i*step:.1f}s" cx="{x}" cy="{y}" r="4.5" fill="{c["ok"] if win else c["fg"]}"/>')
    lx = cols[-1][0][0] + 16
    out.append(f'<text class="m" x="{lx}" y="{cols[-1][0][1]+4}" font-size="11.5" fill="{c["muted"]}">0.94</text>')
    out.append(f'<text class="m" x="{lx}" y="{cols[-1][1][1]+4}" font-size="11.5" fill="{c["muted"]}">0.06</text>')
    return "".join(out)


def header(theme):
    c = T[theme]
    style = (".sig{stroke-dasharray:16 100;stroke-dashoffset:16;opacity:0;animation:sig 3.6s linear infinite}"
             "@keyframes sig{0%{stroke-dashoffset:16;opacity:1}25%{stroke-dashoffset:-100;opacity:1}26%,100%{opacity:0;stroke-dashoffset:-100}}"
             ".nd,.nw{opacity:0;animation:node 3.6s ease-out infinite}"
             "@keyframes node{0%{opacity:1}18%{opacity:1}30%,100%{opacity:0}}"
             ".nw{animation-name:win}@keyframes win{0%{opacity:1}55%{opacity:1}70%,100%{opacity:0}}"
             "@keyframes pulse{0%{r:4;opacity:.55}70%,100%{r:11;opacity:0}}"
             ".p{animation:pulse 2.2s ease-out infinite}"
             "@media (prefers-reduced-motion:reduce){.sig{display:none}.nd,.nw{animation:none;opacity:1}.p{animation:none}}")
    body = (
        f'<text x="0" y="62" font-size="38" font-weight="600" fill="{c["fg"]}" letter-spacing="-0.6">Tom Galvan</text>'
        f'<text x="1" y="100" font-size="17" fill="{c["muted"]}">AI &amp; data student at ECE Paris. I build ML models,</text>'
        f'<text x="1" y="124" font-size="17" fill="{c["muted"]}">LLM-powered tools and the apps around them.</text>'
        f'<circle class="p" cx="7" cy="166" r="4" fill="{c["ok"]}"/>'
        f'<circle cx="7" cy="166" r="4" fill="{c["ok"]}"/>'
        f'<text class="m" x="22" y="171" font-size="13.5" fill="{c["fg"]}">open to a 6-month AI / ML internship · April 2027</text>'
        + neural_net(c, 600, 100)
    )
    return svg(880, 210, body, style)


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
    open(f"{OUT}/header-nn-{th}.svg", "w", encoding="utf-8").write(header(th))
    for key, label, w in PILLS:
        open(f"{OUT}/link-{key}-{th}.svg", "w", encoding="utf-8").write(pill(th, label, w))
    for key, *args in CARDS:
        open(f"{OUT}/card-{key}-{th}.svg", "w", encoding="utf-8").write(card(th, *args))
print("ok")
