"""Generates the profile README's SVG assets with subset, embedded fonts.
Usage: python3 tools/build_assets.py <fonts_dir>"""
import base64, io, sys, pathlib
from fontTools import subset
from fontTools.ttLib import TTFont
from xml.sax.saxutils import escape as esc

FONTS = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)
for f in OUT.glob("*.svg"): f.unlink()

def woff2(name, text):
    f = TTFont(FONTS / name)
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["*"]
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = "woff2"; f.save(b); return base64.b64encode(b.getvalue()).decode()

CHARS = "".join(chr(c) for c in range(32, 127)) + "·→•°–"
FACES = (f"@font-face{{font-family:P;font-weight:700;src:url(data:font/woff2;base64,{woff2('pix7.ttf', CHARS)})}}"
         f"@font-face{{font-family:P;font-weight:500;src:url(data:font/woff2;base64,{woff2('pix5.ttf', CHARS)})}}"
         f"@font-face{{font-family:M;src:url(data:font/woff2;base64,{woff2('mono.ttf', CHARS)})}}")

# palette pulled from the avatar: plum hair, rose glasses, blush cheeks, peach skin, cream
BG, BG2, CARD, LINE = "#160d18", "#21142a", "#1d1222", "#3a2742"
ROSE, BLUSH, PEACH, LILAC, CREAM, MUTED = "#f0a6bc", "#ffd3dd", "#f7cdb5", "#c6a4d6", "#fbeff2", "#a88ea6"

def svg(w, h, body, extra_css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><style>{FACES}.p{{font-family:P,monospace}}.m{{font-family:M,monospace}}{extra_css}</style>'
            f'<linearGradient id="rg" x1="0" x2="1"><stop offset="0" stop-color="{ROSE}"/><stop offset=".55" stop-color="{BLUSH}"/><stop offset="1" stop-color="{PEACH}"/></linearGradient>'
            f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
            f'</defs>{body}</svg>')

def window(x, y, w, h, title, r=14):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>'
            f'<path d="M{x} {y+r}a{r} {r} 0 0 1 {r}-{r}h{w-2*r}a{r} {r} 0 0 1 {r} {r}v22H{x}z" fill="{BG2}"/>'
            f'<line x1="{x}" y1="{y+36}" x2="{x+w}" y2="{y+36}" stroke="{LINE}" stroke-width="2"/>'
            f'<circle cx="{x+22}" cy="{y+18}" r="6" fill="{ROSE}"/><circle cx="{x+42}" cy="{y+18}" r="6" fill="{PEACH}"/><circle cx="{x+62}" cy="{y+18}" r="6" fill="{LILAC}"/>'
            f'<text x="{x+w/2}" y="{y+24}" text-anchor="middle" class="m" font-size="13" fill="{MUTED}">{esc(title)}</text>')

def sparkle(x, y, s, c, d):
    p = s
    return (f'<g class="tw" style="animation-delay:{d}s" fill="{c}"><rect x="{x}" y="{y-p}" width="{p}" height="{3*p}"/>'
            f'<rect x="{x-p}" y="{y}" width="{3*p}" height="{p}"/></g>')

TW = ".tw{animation:tw 2.6s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}.cur{animation:c 1.1s steps(1) infinite}@keyframes c{50%{opacity:0}}.fl{animation:fl 5s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-6px)}}"

# ---------- banner ----------
W, H = 1200, 360
stars = "".join(sparkle(x, y, s, c, d) for x, y, s, c, d in [
    (90, 90, 4, BLUSH, 0), (210, 300, 3, LILAC, .8), (1080, 110, 4, PEACH, 1.2), (1130, 280, 3, ROSE, .3),
    (980, 70, 3, LILAC, 1.9), (150, 200, 2, PEACH, 2.2), (1040, 210, 2, BLUSH, .6), (320, 80, 2, ROSE, 1.5),
    (880, 300, 2, BLUSH, 2.0), (60, 310, 3, ROSE, 1.0)])
dots = "".join(f'<rect x="{x}" y="{y}" width="2" height="2" fill="{LINE}"/>' for x in range(30, W, 30) for y in range(60, H, 30))
body = (f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>{dots}'
        + window(40, 30, W - 80, H - 60, "~/lakshya/hello_world.exe", 16) +
        f'<g class="fl">{stars}</g>'
        f'<text x="600" y="150" text-anchor="middle" class="m" font-size="18" fill="{MUTED}" letter-spacing="2">hi, i\'m</text>'
        f'<text x="600" y="218" text-anchor="middle" class="p" font-weight="700" font-size="76" fill="url(#rg)">Lakshya Sasikumar</text>'
        f'<text x="600" y="262" text-anchor="middle" class="p" font-weight="500" font-size="24" fill="{LILAC}">cybersecurity · systems · ai builder</text>'
        f'<text x="600" y="300" text-anchor="middle" class="m" font-size="15" fill="{MUTED}">&gt; building things that stay correct under pressure<tspan class="cur" fill="{ROSE}">_</tspan></text>')
(OUT / "banner.svg").write_text(svg(W, H, body, TW))

# ---------- section headers ----------
def header(name, title, sub):
    b = (f'<rect x="0" y="10" width="10" height="10" fill="{ROSE}"/><rect x="10" y="20" width="10" height="10" fill="{BLUSH}"/>'
         f'<rect x="0" y="30" width="10" height="10" fill="{PEACH}"/>'
         f'<text x="38" y="38" class="p" font-weight="700" font-size="30" fill="url(#rg)">{esc(title)}</text>'
         f'<text x="1200" y="38" text-anchor="end" class="m" font-size="13" fill="{MUTED}">{esc(sub)}</text>'
         f'<rect x="38" y="52" width="1162" height="2" fill="{LINE}"/>'
         f'<rect x="38" y="52" width="120" height="2" fill="{ROSE}"/>')
    (OUT / f"h_{name}.svg").write_text(svg(1200, 62, b))
for n, t, s in [("about", "about me", "01 · whoami"), ("projects", "things i've built", "02 · ls ~/projects"),
                ("wins", "hall of fame", "03 · cat wins.log"), ("stack", "toolkit", "04 · which --all"),
                ("stats", "by the numbers", "05 · wc -l ~/impact"), ("connect", "say hi", "06 · ping lakshya")]:
    header(n, t, s)

# ---------- project cards ----------
CARDS = [
 ("seatrelay", "SeatRelay", "bus seat resale at face value",
  ["Operator-authorized resale, so travellers stop", "losing 100% of the fare. Race-free single-buyer", "claims, a transfer state machine and escrow."],
  ["TypeScript", "React", "Node", "AWS"]),
 ("neeruai", "NeeruAI", "water + heat OS for data centres",
  ["Recovers water from server waste heat, verifies", "every litre on a hash-chained ledger, simulated", "in a physics-driven 3D digital twin."],
  ["Three.js", "Simulation", "Research"]),
 ("voidnav", "VOID-NAV", "off-grid emergency messaging",
  ["Delay-tolerant multi-hop mesh with priority", "routing and receipts, benchmarked vs epidemic", "and spray-and-wait at up to 50% node failure."],
  ["Python", "DTN", "Mesh"]),
 ("auralis", "Auralis", "a smart cane that remembers",
  ["Raspberry Pi + YOLO obstacle detection for", "visually impaired users, spoken in English,", "Hindi, Telugu and Tamil."],
  ["Python", "YOLO", "Raspberry Pi"]),
 ("rescueroute", "RescueRoute", "live emergency dispatch",
  ["Ambulances routed by real travel time on a", "16,825-intersection Bengaluru road graph,", "re-planning live as roads close."],
  ["Node", "Graphs", "OSM"]),
 ("relay", "Relay", "diagnose before you retry",
  ["AI revenue recovery for UPI Autopay: classifies", "why a payment failed before acting, and proves", "the money recovered. Razorpay Buildathon."],
  ["React", "Vite", "FinTech"]),
 ("witness", "Witness", "checkpoint-native release auditor",
  ["Every release verdict traces back to a real", "command, and it flags when its own past claims", "go stale. Bengaluru Tech Week Buildathon."],
  ["Python", "Databricks", "DevTools"]),
 ("quantique", "Quantique", "quantum nav when GPS goes dark",
  ["Quantum-assisted drone navigation for", "GPS-denied zones, simulated end to end", "in Qiskit Aer."],
  ["Qiskit", "Quantum", "Drones"]),
]
for slug, name, tag, lines, tags in CARDS:
    w, h = 580, 250
    b = window(2, 2, w - 4, h - 4, f"{slug}.repo")
    b += f'<text x="28" y="84" class="p" font-weight="700" font-size="30" fill="url(#rg)">{esc(name)}</text>'
    b += f'<text x="28" y="110" class="m" font-size="14" fill="{LILAC}">{esc(tag)}</text>'
    for i, l in enumerate(lines):
        b += f'<text x="28" y="{142+i*22}" class="m" font-size="13.5" fill="{CREAM}" opacity=".88">{esc(l)}</text>'
    x = 28
    for t in tags:
        tw = len(t) * 8.6 + 22
        b += (f'<rect x="{x}" y="{h-48}" width="{tw}" height="26" rx="13" fill="none" stroke="{ROSE}" stroke-opacity=".6"/>'
              f'<text x="{x+tw/2}" y="{h-30}" text-anchor="middle" class="m" font-size="12.5" fill="{BLUSH}">{esc(t)}</text>')
        x += tw + 8
    b += f'<text x="{w-26}" y="{h-30}" text-anchor="end" class="p" font-weight="500" font-size="16" fill="{ROSE}">open →</text>'
    (OUT / f"p_{slug}.svg").write_text(svg(w, h, b))

# ---------- wins ----------
WINS = [("1st", "Terminal Verse Ideathon", "DELTA Techfest, Amrita"),
        ("2nd", "System Siege 24h Hackathon", "GeeksforGeeks × Amrita · 300+ people"),
        ("2nd", "Amrita Cyber Nation Ideathon", "ACN 2025"),
        ("3rd", "MSTC Blockchain × Newrro", "BMSCE · 103 teams · internship offer"),
        ("top 8", "CMR National Project Competition", "160 teams nationwide"),
        ("SIH", "Smart India Hackathon 2026", "official nominee · top 50 college-wide")]
CHARS2 = CHARS
w, rowh = 1200, 64
h = 52 + rowh * 3 + 20
b = window(2, 2, w - 4, h - 4, "wins.log")
for i, (rank, ev, sub) in enumerate(WINS):
    cx = 28 + (i % 2) * 590; cy = 56 + (i // 2) * rowh
    col = [ROSE, BLUSH, PEACH][i % 3]
    b += (f'<rect x="{cx}" y="{cy}" width="86" height="46" rx="10" fill="{BG2}" stroke="{col}" stroke-opacity=".7"/>'
          f'<text x="{cx+43}" y="{cy+31}" text-anchor="middle" class="p" font-weight="700" font-size="20" fill="{col}">{esc(rank)}</text>'
          f'<text x="{cx+104}" y="{cy+20}" class="p" font-weight="500" font-size="19" fill="{CREAM}">{esc(ev)}</text>'
          f'<text x="{cx+104}" y="{cy+40}" class="m" font-size="12.5" fill="{MUTED}">{esc(sub)}</text>')
(OUT / "wins.svg").write_text(svg(w, h, b))

# ---------- impact numbers ----------
NUMS = [("6", "hackathon honours", "1st, 2nd ×2, 3rd, top 8, SIH nominee"),
        ("10+", "hackathons led", "as Team VOID lead + pitcher"),
        ("2", "industry internships", "Titan Company · Carapace Inc."),
        ("15", "public projects", "web, ML, quantum, hardware"),
        ("16,825", "node road graph", "RescueRoute live routing"),
        ("4", "Indian languages", "spoken by the Auralis cane")]
w, h = 1200, 52 + 2 * 118 + 16
b = window(2, 2, w - 4, h - 4, "impact.json")
for i, (n, label, sub) in enumerate(NUMS):
    cx = 28 + (i % 3) * 386; cy = 56 + (i // 3) * 118
    col = [ROSE, PEACH, LILAC][i % 3]
    b += (f'<rect x="{cx}" y="{cy}" width="370" height="104" rx="12" fill="{BG2}" stroke="{LINE}" stroke-width="2"/>'
          f'<rect x="{cx}" y="{cy+18}" width="4" height="68" fill="{col}"/>'
          f'<text x="{cx+24}" y="{cy+50}" class="p" font-weight="700" font-size="38" fill="{col}">{esc(n)}</text>'
          f'<text x="{cx+24}" y="{cy+74}" class="p" font-weight="500" font-size="18" fill="{CREAM}">{esc(label)}</text>'
          f'<text x="{cx+24}" y="{cy+93}" class="m" font-size="12" fill="{MUTED}">{esc(sub)}</text>')
(OUT / "impact.svg").write_text(svg(w, h, b))

# ---------- footer ----------
fb = (f'<rect width="1200" height="70" rx="14" fill="url(#bg)"/>' + sparkle(470, 34, 3, ROSE, 0) + sparkle(726, 34, 3, PEACH, 1) +
      f'<text x="600" y="42" text-anchor="middle" class="p" font-weight="500" font-size="18" fill="{LILAC}">thanks for stopping by</text>')
(OUT / "footer.svg").write_text(svg(1200, 70, fb, TW))
print("\n".join(sorted(f"{p.name} {p.stat().st_size//1024}KB" for p in OUT.glob('*.svg'))))
