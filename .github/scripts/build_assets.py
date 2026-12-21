"""Build the profile's static SVG artwork.

Usage: python .github/scripts/build_assets.py
Every graphic is drawn on an 880px-wide canvas (about GitHub's README width on
desktop) so text renders near actual size. Smallest text: 12px.
The contribution graph is built separately by contributions.py.
"""
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(ROOT, "assets")
W = 880

# palette
BG, PANEL, LINE = "#15110f", "#1a1613", "#2f2721"
CREAM, MUTED, DIM, TEXT2 = "#f2e8da", "#a39382", "#8c7b6b", "#bcae9e"
CARAMEL, GOLD, SHADOW = "#d9a066", "#e8b77d", "#4a3c32"

STYLE = """
    .serif { font-family: 'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif; }
    .sans { font-family: Inter, 'Segoe UI', Helvetica, Arial, sans-serif; }
    .mono { font-family: 'SF Mono', 'JetBrains Mono', Consolas, Menlo, monospace; }"""

GLOW = """<filter id="glow" x="-300%" y="-300%" width="700%" height="700%">
      <feGaussianBlur stdDeviation="3.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>"""


def frame(h, extra=""):
    return (f'<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>{extra}'
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE}"/>')


def write(name, s):
    path = os.path.join(A, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s)
    print("wrote", name)


# ------------------------------------------------------------------ hero
def hero():
    H, CX, CY = 420, 680, 196

    def contour(cx, cy, r, phase, amp):
        pts = []
        for i in range(120):
            t = 2 * math.pi * i / 120
            rr = r * (1 + amp * (0.55 * math.sin(3 * t + phase) + 0.3 * math.sin(5 * t + 1.7 * phase) + 0.15 * math.sin(2 * t - phase)))
            pts.append((cx + rr * math.cos(t), cy + rr * 0.82 * math.sin(t)))
        return f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f"L{x:.1f} {y:.1f}" for x, y in pts[1:]) + "Z"

    topo = []
    for i, r in enumerate(range(140, 640, 30)):
        idx = i % 5 == 4
        topo.append(f'<path d="{contour(CX + 30, CY + 24, r, 0.4 + i * 0.22, 0.05 + i * 0.006)}" '
                    f'stroke="{CARAMEL if idx else CREAM}" stroke-opacity="{0.16 if idx else 0.055}"/>')
    for i, r in enumerate(range(40, 260, 28)):
        topo.append(f'<path d="{contour(60, 440, r, 2.1 + i * 0.3, 0.08)}" stroke="{CREAM}" stroke-opacity="0.045"/>')

    ticks = []
    for deg in range(0, 360, 5):
        a = math.radians(deg - 90)
        major = deg % 30 == 0
        r1, r2 = (94, 106) if major else (100, 106)
        ticks.append(f'<line x1="{CX + r1 * math.cos(a):.1f}" y1="{CY + r1 * math.sin(a):.1f}" '
                     f'x2="{CX + r2 * math.cos(a):.1f}" y2="{CY + r2 * math.sin(a):.1f}" '
                     f'stroke="{CREAM}" stroke-opacity="{0.55 if major else 0.2}" stroke-width="{1.5 if major else 1}"/>')
    letters = []
    for lab, deg in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
        a = math.radians(deg - 90)
        letters.append(f'<text class="serif" x="{CX + 77 * math.cos(a):.1f}" y="{CY + 77 * math.sin(a) + 6:.1f}" '
                       f'font-size="18" fill="{CARAMEL if lab == "N" else MUTED}" text-anchor="middle">{lab}</text>')

    B = -46  # initial great-circle bearing Lahore → London ≈ 314°
    write("hero-compass.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">Muneeb ul Hassan — Staff Software Engineer, AI-native full-stack</title>
  <desc id="d">A compass over topographic lines points from Lahore towards London. My battlefield is complexity, but my compass is empathy.</desc>
  <style>{STYLE}
    .topo {{ animation: drift 28s ease-in-out infinite alternate; }}
    @keyframes drift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-22px, 8px); }} }}
    .in {{ opacity: 0; animation: up 1s ease-out forwards; }}
    .i2 {{ animation-delay: .15s; }} .i3 {{ animation-delay: .3s; }} .i4 {{ animation-delay: .45s; }} .i5 {{ animation-delay: .6s; }}
    @keyframes up {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
  </style>
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <radialGradient id="warm" cx="0.77" cy="0.47" r="0.55">
      <stop offset="0" stop-color="{CARAMEL}" stop-opacity="0.14"/>
      <stop offset="1" stop-color="{CARAMEL}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#warm)"/>
    <g class="topo" fill="none" stroke-width="1">{''.join(topo)}</g>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{LINE}"/>

  <g class="in">
    <circle cx="48" cy="56" r="4.5" fill="{CARAMEL}"><animate attributeName="opacity" values="1;.3;1" dur="2.6s" repeatCount="indefinite"/></circle>
    <text class="mono" x="62" y="61" font-size="13.5" fill="{CARAMEL}" letter-spacing="1.4">31.52°N 74.36°E · LAHORE</text>
  </g>
  <text class="serif in i2" x="40" y="148" font-size="76" fill="{CREAM}" letter-spacing="-1">Muneeb</text>
  <text class="serif in i3" x="40" y="224" font-size="76" font-style="italic" fill="{GOLD}" letter-spacing="-1">ul Hassan</text>
  <text class="sans in i4" x="44" y="274" font-size="19" fill="{CREAM}">Staff Software Engineer <tspan fill="#6f6256">·</tspan> Alfred®</text>
  <text class="sans in i4" x="44" y="302" font-size="16" fill="{MUTED}">AI-native full-stack · Python · TypeScript · AWS</text>
  <text class="serif in i5" x="44" y="364" font-size="17" font-style="italic" fill="{DIM}">“My battlefield is complexity, but my compass is empathy.”</text>

  <circle cx="{CX}" cy="{CY}" r="118" fill="{BG}" fill-opacity="0.75"/>
  <circle cx="{CX}" cy="{CY}" r="118" fill="none" stroke="{CARAMEL}" stroke-opacity="0.35"/>
  <circle cx="{CX}" cy="{CY}" r="106" fill="none" stroke="{CREAM}" stroke-opacity="0.25"/>
  {''.join(ticks)}
  {''.join(letters)}
  <circle cx="{CX}" cy="{CY}" r="56" fill="none" stroke="{CREAM}" stroke-opacity="0.12" stroke-dasharray="2 5">
    <animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="60s" repeatCount="indefinite"/>
  </circle>
  <g>
    <animateTransform attributeName="transform" type="rotate" dur="7s" repeatCount="indefinite"
      values="{B - 9} {CX} {CY};{B + 5} {CX} {CY};{B - 2} {CX} {CY};{B + 1} {CX} {CY};{B - 9} {CX} {CY}"
      keyTimes="0;0.3;0.55;0.8;1" calcMode="spline" keySplines=".4 0 .2 1;.4 0 .2 1;.4 0 .2 1;.4 0 .2 1"/>
    <path d="M{CX} {CY - 86} L{CX + 10} {CY} L{CX - 10} {CY} Z" fill="{GOLD}"/>
    <path d="M{CX} {CY + 86} L{CX + 10} {CY} L{CX - 10} {CY} Z" fill="{SHADOW}"/>
    <path d="M{CX} {CY - 86} L{CX + 10} {CY} L{CX} {CY} Z" fill="#b5783f"/>
  </g>
  <circle cx="{CX}" cy="{CY}" r="6.5" fill="{BG}" stroke="{GOLD}" stroke-width="2"/>
  <text class="mono" x="{CX}" y="{CY + 154}" font-size="12.5" fill="{DIM}" text-anchor="middle" letter-spacing="1.4">BEARING 314° → LONDON</text>
</svg>
""")


# ------------------------------------------------------------------ flow
FLOWS = {
    "ship": ("HOW I SHIP", "spec-driven, agent-built, human-reviewed",
             ["BRIEF", "SPEC", "AGENTS BUILD", "I REVIEW", "PRODUCTION"]),
}


def flows():
    for key, (title, sub, steps) in FLOWS.items():
        H, x0, x1, y = 150, 84, 796, 90
        xs = [x0 + i * (x1 - x0) / (len(steps) - 1) for i in range(len(steps))]
        st = []
        for i, (x, lab) in enumerate(zip(xs, steps)):
            last = i == len(steps) - 1
            st.append(f"""
  <circle cx="{x:.0f}" cy="{y}" r="{7.5 if last else 6}" fill="{GOLD if last else BG}" stroke="{CARAMEL}" stroke-width="2"/>
  <circle cx="{x:.0f}" cy="{y}" r="6" fill="{GOLD}" opacity="0">
    <animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{0.02 + i * 0.2:.2f};{0.1 + i * 0.2:.2f};1" dur="6s" repeatCount="indefinite"/>
  </circle>
  <text class="mono" x="{x:.0f}" y="{y + 34}" font-size="12.5" fill="{GOLD if last else MUTED}" letter-spacing="1.2" text-anchor="middle">{lab}</text>""")
        write(f"flows/{key}.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">{title.capitalize()}: {' → '.join(s.lower() for s in steps)}. {sub}.</title>
  <style>{STYLE}</style>
  <defs>{GLOW}</defs>
  {frame(H)}
  <text class="mono" x="36" y="44" font-size="13" fill="{CARAMEL}" letter-spacing="1.8">{title}</text>
  <text class="serif" x="{W - 36}" y="44" font-size="17" font-style="italic" fill="{MUTED}" text-anchor="end">{sub}</text>
  <line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{SHADOW}" stroke-width="1.6" stroke-dasharray="2 6" stroke-linecap="round"/>
  {''.join(st)}
  <circle cx="{x0}" cy="{y}" r="4" fill="#fff4e4" filter="url(#glow)">
    <animate attributeName="cx" values="{x0};{x1};{x1}" keyTimes="0;0.82;1" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;0 0 1 1"/>
    <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.03;0.8;0.86;1" dur="6s" repeatCount="indefinite"/>
  </circle>
</svg>
""")


# ------------------------------------------------------------------ selected work
CARDS = [
    ("01 — INSURANCE · ALFRED®", "Motor insurance launch",
     ["Technical lead and partner contact on OpenGI's",
      "Mobius APIs: quote, bind, payment and",
      "activation, demoed live to OpenGI and Allianz."],
     "Live in production within months", ["OpenGI", "FastAPI", "Step Functions"], "shield"),
    ("02 — MESSAGING · ALFRED®", "Dispatch",
     ["Regulated email, push and SMS with a provable",
      "record of every message, versioned event intake",
      "and daily integrity checks."],
     "Shipped in about two weeks", ["Customer.io", "EventBridge", "k6"], "fan"),
    ("03 — AGENTIC TESTING · ALFRED®", "AI test agent",
     ["Runs the mobile journey in a headless browser",
      "instead of a simulator, and showed fewer than",
      "half the quote questions affect price."],
     "Test runs in seconds, not minutes", ["Playwright", "React Native"], "bolt"),
    ("04 — BROADCAST · GNN", "Election Portal",
     ["Built a national TV network's digital platform",
      "from scratch, plus a React app wired to Vizrt",
      "that drove live on-air election graphics."],
     "Live on national TV", ["React", "Vizrt", "Laravel"], "signal"),
]

ICONS = {
    "shield": '<path d="M0 -16l14 5v10c0 9-6 15-14 18c-8-3-14-9-14-18v-10z"/><path d="M-6 1l4 4l8-8"/>',
    "fan": '<rect x="-24" y="-6" width="16" height="12" rx="2"/><path d="M-8 0h6M-2 0c6 0 6-12 12-12M-2 0h12M-2 0c6 0 6 12 12 12"/><circle cx="14" cy="-12" r="3"/><circle cx="14" cy="0" r="3"/><circle cx="14" cy="12" r="3"/>',
    "bolt": '<rect x="-20" y="-16" width="40" height="32" rx="4"/><line x1="-20" y1="-8" x2="20" y2="-8"/><path d="M2 -4l-7 10h6l-3 8l9-12h-6l3-6z"/>',
    "signal": '<rect x="-16" y="-6" width="32" height="22" rx="3"/><path d="M-8 -14a11 11 0 0 1 16 0M-13 -20a18 18 0 0 1 26 0"/>',
}


def work():
    CW, CH, G = 432, 312, 16
    out = []
    for i, (eyebrow, title, body, outcome, tags, icon) in enumerate(CARDS):
        cx, cy = (i % 2) * (CW + G), (i // 2) * (CH + G)
        tag_svg, tx = [], 26
        for t in tags:
            w = len(t) * 7.6 + 24
            tag_svg.append(f'<rect x="{tx:.0f}" y="{CH - 46}" width="{w:.0f}" height="26" rx="13" fill="none" stroke="#3d322a"/>'
                           f'<text class="mono" x="{tx + w / 2:.0f}" y="{CH - 28}" font-size="12.5" fill="{MUTED}" text-anchor="middle">{t}</text>')
            tx += w + 8
        lines = "".join(f'<text class="sans" x="26" y="{122 + j * 23}" font-size="15.5" fill="{TEXT2}">{l}</text>' for j, l in enumerate(body))
        out.append(f"""
  <g transform="translate({cx} {cy})">
    <rect x="0.5" y="0.5" width="{CW - 1}" height="{CH - 1}" rx="18" fill="{PANEL}" stroke="{LINE}"/>
    <g transform="translate({CW - 46} 50)" fill="none" stroke="{CARAMEL}" stroke-opacity="0.8" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>
    <text class="mono" x="26" y="42" font-size="12" fill="{CARAMEL}" letter-spacing="1.3">{eyebrow}</text>
    <text class="serif" x="25" y="84" font-size="29" fill="{CREAM}">{title}</text>
    {lines}
    <line x1="26" y1="{CH - 124}" x2="{CW - 26}" y2="{CH - 124}" stroke="{LINE}"/>
    <circle cx="32" cy="{CH - 102}" r="6" fill="none" stroke="{CARAMEL}" stroke-width="1.5"/>
    <path d="M29.2 {CH - 102}l2 2l3.8-3.8" fill="none" stroke="{CARAMEL}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    <text class="mono" x="45" y="{CH - 98}" font-size="12" fill="{CARAMEL}" letter-spacing="1.6">OUTCOME</text>
    <text class="serif" x="26" y="{CH - 66}" font-size="23" font-style="italic" fill="{GOLD}">{outcome}</text>
    {''.join(tag_svg)}
  </g>""")
    H = 2 * CH + G
    alt = "; ".join(f"{c[1]}: {' '.join(c[2])} Outcome: {c[3]}." for c in CARDS)
    write("selected-work.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">Selected work. {alt}</title>
  <style>{STYLE}</style>
  {''.join(out)}
</svg>
""")


# ------------------------------------------------------------------ route
STOPS = [
    ("2017", "MobiWAC", "Junior Web Developer"),
    ("2017–19", "Pacific Pharma", "IT Exec · SAP B1"),
    ("2019", "Firebolt63", "Full-Stack Developer"),
    ("2020–26", "Gourmet / Gicoh", "Principal Eng · ★ EOTY ’21"),
    ("2024", "Highnoon", "Manager, Software Dev"),
    ("2024–25", "US Group", "Deputy Manager, IT"),
    ("2026 →", "Alfred® · London", "Staff Software Engineer"),
]


def route():
    H, HIGH, LOW = 370, 178, 256
    x0, x1 = 96, 768
    pts = [(round(x0 + i * (x1 - x0) / 6), HIGH if i % 2 == 0 else LOW) for i in range(7)]

    p = [pts[0]] + pts + [pts[-1]]
    d = f"M{p[1][0]} {p[1][1]}"
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)
        c2 = (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {c[0]} {c[1]}"

    stops = []
    for i, ((x, y), (yr, co, role)) in enumerate(zip(pts, STOPS)):
        last = i == len(STOPS) - 1
        ty = y - 78 if y == HIGH else y + 38
        fill = GOLD if last or co.startswith("Gourmet") else BG
        stops.append(f"""
  <g class="pop" style="animation-delay:{0.25 + i * 0.28:.2f}s">
    <circle cx="{x}" cy="{y}" r="{8 if last else 6.5}" fill="{fill}" stroke="{CARAMEL}" stroke-width="2"/>
    <text class="mono" x="{x}" y="{ty}" font-size="12.5" fill="{CARAMEL}" letter-spacing="1.2" text-anchor="middle">{yr}</text>
    <text class="serif" x="{x}" y="{ty + 24}" font-size="19" fill="{CREAM}" text-anchor="middle">{co}</text>
    <text class="sans" x="{x}" y="{ty + 44}" font-size="13.5" fill="{MUTED}" text-anchor="middle">{role}</text>
  </g>""")
    lx, ly = pts[-1]
    write("route.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">Career route from Lahore in 2017 to Alfred in London (remote) in 2026: {'; '.join(f'{s[1]}, {s[2]}, {s[0]}' for s in STOPS)}.</title>
  <style>{STYLE}
    .draw {{ stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: draw 3s ease-out forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    .pop {{ opacity: 0; animation: pop .6s ease-out forwards; }}
    @keyframes pop {{ to {{ opacity: 1; }} }}
  </style>
  {frame(H)}
  <text class="mono" x="32" y="42" font-size="13" fill="{CARAMEL}" letter-spacing="1.8">THE ROUTE SO FAR</text>
  <text class="mono" x="{W - 32}" y="42" font-size="12.5" fill="#6f6256" letter-spacing="1.2" text-anchor="end">LAHORE → LONDON (REMOTE)</text>
  <path d="{d}" fill="none" stroke="#3a3029" stroke-width="2" stroke-dasharray="3 7"/>
  <path d="{d}" fill="none" stroke="{CARAMEL}" stroke-opacity="0.8" stroke-width="2" class="draw"/>
  {''.join(stops)}
  <circle cx="{lx}" cy="{ly}" r="8" fill="none" stroke="{GOLD}">
    <animate attributeName="r" values="8;20;8" dur="2.8s" repeatCount="indefinite"/>
    <animate attributeName="stroke-opacity" values=".8;0;.8" dur="2.8s" repeatCount="indefinite"/>
  </circle>
</svg>
""")


# ------------------------------------------------------------------ toolkit
ROWS = [
    [("AI-NATIVE ENGINEERING", [("claude", "Claude Code"), ("playwright", "Playwright"), ("k6", "k6"), ("datadog", "Datadog")]),
     ("CLOUD &amp; INFRA", [("aws", "AWS"), ("terraform", "Terraform"), ("docker", "Docker"), ("githubactions", "Actions")])],
    [("BACKEND", [("python", "Python"), ("fastapi", "FastAPI"), ("pydantic", "Pydantic"), ("nodedotjs", "Node.js"),
                  ("php", "PHP"), ("laravel", "Laravel"), ("postgresql", "Postgres"), ("mongodb", "MongoDB")])],
    [("FRONTEND &amp; MOBILE", [("typescript", "TypeScript"), ("react", "React"), ("expo", "RN · Expo"), ("nextdotjs", "Next.js"),
                                ("vite", "Vite"), ("threedotjs", "WebGL")]),
     ("PAYMENTS", [("stripe", "Stripe"), ("firebase", "Firebase")])],
]
INTEGRATIONS = ["OpenGI (Mobius)", "GoCardless", "Customer.io", "Segment", "Amplitude", "Adjust", "Branch", "SAP B1", "Vizrt"]


def embed(name, x, y, size):
    raw = open(os.path.join(A, "icons", name + ".svg"), encoding="utf-8").read()
    vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
    inner = re.sub(r"^.*?<svg[^>]*>", "", raw, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner.strip())
    inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
    fill = re.search(r'<svg[^>]*fill="([^"]+)"', raw)
    f = f' fill="{fill.group(1)}"' if fill else ""
    return f'<svg x="{x:.1f}" y="{y}" width="{size}" height="{size}" viewBox="{vb}"{f}>{inner}</svg>'


def toolkit():
    SLOT, SIZE, ROWH, X0 = 94, 32, 104, 32
    out, y = [], 84
    for row in ROWS:
        x = X0
        for label, items in row:
            out.append(f'<text class="mono" x="{x}" y="{y}" font-size="12.5" fill="{CARAMEL}" letter-spacing="1.4">{label}</text>')
            for i, (n, lab) in enumerate(items):
                cx = x + i * SLOT + SLOT / 2 - 12
                out.append(embed(n, cx - SIZE / 2, y + 16, SIZE))
                out.append(f'<text class="mono" x="{cx:.1f}" y="{y + 70}" font-size="12" fill="{DIM}" text-anchor="middle">{lab}</text>')
            x += len(items) * SLOT + 24
        y += ROWH
    out.append(f'<text class="mono" x="{X0}" y="{y}" font-size="12.5" fill="{CARAMEL}" letter-spacing="1.4">INTEGRATIONS SHIPPED</text>')
    x, cy = X0, y + 16
    for t in INTEGRATIONS:
        w = len(t) * 7.6 + 18
        if x + w > W - 32:
            x, cy = X0, cy + 36
        out.append(f'<rect x="{x:.0f}" y="{cy}" width="{w:.0f}" height="28" rx="14" fill="none" stroke="#3d322a"/>'
                   f'<text class="mono" x="{x + w / 2:.0f}" y="{cy + 19}" font-size="13" fill="{TEXT2}" text-anchor="middle">{t}</text>')
        x += w + 8
    H = cy + 28 + 28
    write("toolkit.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">Toolkit. AI-native: Claude Code, Playwright, k6, Datadog. Cloud: AWS, Terraform, Docker, GitHub Actions. Backend: Python, FastAPI, Pydantic, Node.js, PHP, Laravel, PostgreSQL, MongoDB. Frontend and mobile: TypeScript, React, React Native (Expo), Next.js, Vite, WebGL. Payments: Stripe, Firebase. Integrations: {', '.join(INTEGRATIONS)}.</title>
  <style>{STYLE}
    .mono {{ letter-spacing: .3px; }}
  </style>
  {frame(H)}
  <text class="serif" x="{X0}" y="46" font-size="24" fill="{CREAM}">Toolkit <tspan font-style="italic" fill="{MUTED}">— what I reach for</tspan></text>
  {''.join(out)}
</svg>
""")


# ------------------------------------------------------------------ footer
def footer():
    steam = "".join(f"""
    <path d="M{dx} 30c-6-7 6-11 0-19">
      <animate attributeName="stroke-opacity" values="0;.9;0" dur="3s" begin="{b}s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="translate" values="0 6;0 -2" dur="3s" begin="{b}s" repeatCount="indefinite"/>
    </path>""" for dx, b in ((-10, 0), (0, 1), (10, 2)))
    write("footer.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="140" viewBox="0 0 {W} 140" role="img" aria-labelledby="t">
  <title id="t">Brewed in Lahore, shipped to London.</title>
  <style>{STYLE}</style>
  <g fill="none" stroke="#b5783f" stroke-width="2.2" stroke-linecap="round" transform="translate({W // 2} 0)">{steam}
    <path d="M-22 40h40v14c0 11-9 18-20 18s-20-7-20-18z"/>
    <path d="M18 44h4a7 7 0 0 1 0 14h-5"/>
    <line x1="-28" y1="78" x2="24" y2="78"/>
  </g>
  <text class="serif" x="{W // 2}" y="116" font-size="19" font-style="italic" fill="{MUTED}" text-anchor="middle">Brewed in Lahore, shipped to London.</text>
</svg>
""")


if __name__ == "__main__":
    hero()
    flows()
    work()
    route()
    toolkit()
    footer()
