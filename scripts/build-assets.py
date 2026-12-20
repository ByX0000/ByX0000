#!/usr/bin/env python3
"""Generates the animated SVG assets used in the profile README.

All animation is SMIL / CSS inside the SVG, so it plays on GitHub without scripts.
The black mamba is drawn as ~100 overlapping body segments that follow one track
with animateMotion; each segment is time-shifted, so the body follows the head.
Run:  python3 scripts/build-assets.py   (writes into assets/)
"""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

FONT = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


# ---------------------------------------------------------------- helpers
def smooth_path(pts):
    """Catmull-Rom through pts -> cubic Bezier path string."""
    d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d)


def arc_length(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def mamba(track_pts, track_id, speed=80.0, start_at=0.35, spacing=3.6, length=380,
          scale=1.0, flip=False):
    """Return (defs, body) SVG strings for a black mamba slithering along track_pts."""
    if flip:
        track_pts = list(reversed(track_pts))
    # densify for an accurate length
    P = arc_length(track_pts)
    T = P / speed                      # seconds for one lap
    dt = spacing / speed               # delay between segments
    n = int(length / spacing)
    X = T + start_at * T               # global phase so the snake is on screen at t=0

    defs = (f'<path id="{track_id}" d="{smooth_path(track_pts)}" fill="none"/>'
            f'<filter id="{track_id}-sh" x="-10%" y="-50%" width="120%" height="200%">'
            f'<feDropShadow dx="0" dy="{4*scale:.1f}" stdDeviation="{3*scale:.1f}" '
            f'flood-color="#000" flood-opacity="0.6"/></filter>')

    def motion(begin):
        return (f'<animateMotion dur="{T:.3f}s" begin="{begin:.3f}s" repeatCount="indefinite" '
                f'rotate="auto"><mpath href="#{track_id}" xlink:href="#{track_id}"/></animateMotion>')

    def radius(i):
        s = i / n                               # 0 = neck, 1 = tail tip
        if s < 0.06:
            r = 6.0 + (s / 0.06) * 0.8          # slim neck behind the coffin head
        elif s < 0.30:
            r = 6.8 + ((s - 0.06) / 0.24) * 1.9  # body thickens
        else:
            r = 8.7 * (1 - (s - 0.30) / 0.70) ** 1.15 + 0.9  # long whip tail
        return r * scale

    def col(i):
        s = i / n
        a = (0x40, 0x46, 0x3b)    # olive-gunmetal near the head
        b = (0x2c, 0x31, 0x29)    # darker toward the tail
        c = tuple(int(a[k] + (b[k] - a[k]) * s) for k in range(3))
        # faint banding every few segments
        if (i // 4) % 3 == 0:
            c = tuple(max(0, v - 7) for v in c)
        return "#%02x%02x%02x" % c

    neck_gap = 9.5 * scale
    layers = {"outline": [], "fill": [], "sheen": [], "belly": []}
    for i in range(n, -1, -1):       # tail first, head last (head on top)
        begin = -X + (neck_gap / speed) + i * dt
        r = radius(i)
        m = motion(begin)
        layers["outline"].append(f'<g><circle r="{r + 1.3*scale:.2f}" fill="#070806"/>{m}</g>')
        layers["fill"].append(f'<g><circle r="{r:.2f}" fill="{col(i)}"/>{m}</g>')
        if True:
            layers["sheen"].append(
                f'<g><ellipse cy="{-0.34*r:.2f}" rx="{0.55*r+1:.2f}" ry="{0.26*r:.2f}" '
                f'fill="#9aa48f" opacity="0.16"/>{m}</g>')
            layers["belly"].append(
                f'<g><ellipse cy="{0.5*r:.2f}" rx="{0.5*r+1:.2f}" ry="{0.2*r:.2f}" '
                f'fill="#6e7564" opacity="0.12"/>{m}</g>')

    k = scale
    head = f'''<g>
  <g transform="scale({k})">
    <g transform="translate(15.5,0)"><g>
      <path d="M0,0 L10,0 M10,0 L14,-3.2 M10,0 L14,3.2" stroke="#1a0608" stroke-width="1.5" stroke-linecap="round" fill="none"/>
      <animateTransform attributeName="transform" type="scale" dur="2.8s" repeatCount="indefinite"
        values="0 1;0 1;1 1;0.35 1;1 1;0 1;0 1" keyTimes="0;0.55;0.62;0.68;0.74;0.81;1"/>
    </g></g>
    <path d="M-13,-7.3 C-6,-9.6 5,-9.8 11,-6.6 Q16.5,-3.4 16.5,0 Q16.5,3.4 11,6.6 C5,9.8 -6,9.6 -13,7.3 Z"
      fill="#434a3e" stroke="#070806" stroke-width="1.4"/>
    <path d="M-10,-4.6 C-3,-6.4 5,-6.4 10,-4" stroke="#a9b39d" stroke-width="1.6" stroke-linecap="round" opacity="0.28" fill="none"/>
    <path d="M1,-7.6 Q6,-8.6 9.5,-6.4 M1,7.6 Q6,8.6 9.5,6.4" stroke="#1c1f19" stroke-width="1" fill="none"/>
    <circle cx="5.6" cy="-5.9" r="2.1" fill="#050505"/><circle cx="6.2" cy="-6.5" r="0.6" fill="#cfd6c6"/>
    <circle cx="5.6" cy="5.9" r="2.1" fill="#050505"/><circle cx="6.2" cy="5.3" r="0.6" fill="#cfd6c6"/>
    <circle cx="14.2" cy="-1.6" r="0.55" fill="#0a0a0a"/><circle cx="14.2" cy="1.6" r="0.55" fill="#0a0a0a"/>
  </g>
  {motion(-X)}
</g>'''

    body = (f'<g filter="url(#{track_id}-sh)">'
            + "".join(layers["outline"]) + "".join(layers["fill"])
            + "".join(layers["belly"]) + "".join(layers["sheen"]) + head + "</g>")
    return defs, body


def track(x0, x1, base, amp, lam, wander=0.0, wlam=900.0, step=12):
    pts = []
    x = x0
    while x <= x1:
        y = base + amp * math.sin(2 * math.pi * x / lam) + wander * math.sin(2 * math.pi * x / wlam + 0.8)
        pts.append((x, y))
        x += step
    return pts


def svg(w, h, title, defs, body, extra_style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
            f'<title>{title}</title><style>{extra_style}</style><defs>{defs}</defs>{body}</svg>')


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1200, 430
    t_defs, t_body = mamba(track(-480, 1680, 372, 15, 230, wander=12), "hm", speed=85, start_at=0.30, scale=1.22, spacing=4.2, length=470)

    # DNA helix on the right
    helix = []
    cx0, cy, A, n = 835, 168, 52, 17
    for j in range(n):
        x = cx0 + j * 19
        phase = j * 0.42
        ys1, ys2, r1, r2, o1, o2 = [], [], [], [], [], []
        for f in range(25):
            th = 2 * math.pi * f / 24 + phase
            s, c = math.sin(th), math.cos(th)
            ys1.append(f"{cy + A*s:.1f}"); ys2.append(f"{cy - A*s:.1f}")
            r1.append(f"{4.2 + 1.8*c:.2f}"); r2.append(f"{4.2 - 1.8*c:.2f}")
            o1.append(f"{0.55 + 0.45*c:.2f}"); o2.append(f"{0.55 - 0.45*c:.2f}")
        dur = 'dur="7s" repeatCount="indefinite"'
        helix.append(
            f'<line x1="{x}" x2="{x}" stroke="#30363d" stroke-width="1.6">'
            f'<animate attributeName="y1" values="{";".join(ys1)}" {dur}/>'
            f'<animate attributeName="y2" values="{";".join(ys2)}" {dur}/></line>'
            f'<circle cx="{x}" fill="#58a6ff"><animate attributeName="cy" values="{";".join(ys1)}" {dur}/>'
            f'<animate attributeName="r" values="{";".join(r1)}" {dur}/>'
            f'<animate attributeName="opacity" values="{";".join(o1)}" {dur}/></circle>'
            f'<circle cx="{x}" fill="#a371f7"><animate attributeName="cy" values="{";".join(ys2)}" {dur}/>'
            f'<animate attributeName="r" values="{";".join(r2)}" {dur}/>'
            f'<animate attributeName="opacity" values="{";".join(o2)}" {dur}/></circle>')

    # drifting particles
    parts = []
    import random
    rnd = random.Random(7)
    for _ in range(38):
        x, y = rnd.uniform(0, W), rnd.uniform(40, H - 20)
        d = rnd.uniform(7, 16); b = -rnd.uniform(0, d); rr = rnd.uniform(0.7, 1.8)
        col = rnd.choice(["#58a6ff", "#a371f7", "#3fb950", "#8b949e"])
        parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.1f}" fill="{col}">'
                     f'<animate attributeName="cy" values="{y:.0f};{y-60:.0f}" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="0;0.8;0" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>')

    roles = ["Turkish Language &amp; Literature Teacher",
             "iGEM Primary PI  ·  Gold Medal 2026",
             "FRC Lead Coach  ·  Team #12423  ·  Gotham 2027",
             "Oracle Academy Coordinator",
             "Builder of open tools for students"]
    per = 3.2; T = per * len(roles)
    role_txt = []
    for i, r in enumerate(roles):
        a = i * per / T; b = (i * per + 0.4) / T; c = ((i + 1) * per - 0.4) / T; e = (i + 1) * per / T
        kt = sorted(set([0, a, b, c, e, 1]))
        vals = []
        for k in kt:
            vals.append("1" if b <= k <= c else "0")
        role_txt.append(
            f'<text x="72" y="214" class="role" opacity="0">{r}'
            f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" dur="{T}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x" values="{";".join("72" if v=="1" else "60" for v in vals)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" dur="{T}s" repeatCount="indefinite"/></text>')

    chips = [("iGEM 2026 · GOLD", "#e3b341", "#2b2410", 170), ("FRC #12423", "#f85149", "#2a1414", 122),
             ("ORACLE ACADEMY", "#ff7b72", "#2a1714", 160), ("ISTANBUL · TR", "#58a6ff", "#0f1d30", 140)]
    cx = 72; chip_svg = []
    for label, fg, bg, w in chips:
        chip_svg.append(f'<g transform="translate({cx},280)"><rect width="{w}" height="30" rx="15" fill="{bg}" stroke="{fg}" stroke-opacity="0.55"/>'
                        f'<text x="{w/2}" y="20" text-anchor="middle" class="chip" fill="{fg}">{label}</text></g>')
        cx += w + 12

    defs = t_defs + f'''
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0f15"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
<radialGradient id="glow1" cx="0.18" cy="0.25" r="0.55"><stop offset="0" stop-color="#1f6feb" stop-opacity="0.28"/><stop offset="1" stop-color="#1f6feb" stop-opacity="0"/></radialGradient>
<radialGradient id="glow2" cx="0.82" cy="0.4" r="0.45"><stop offset="0" stop-color="#8957e5" stop-opacity="0.22"/><stop offset="1" stop-color="#8957e5" stop-opacity="0"/></radialGradient>
<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#f0f6fc"/><stop offset="0.55" stop-color="#9ecbff"/><stop offset="1" stop-color="#b392f0"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#161b22" stroke-width="1"/></pattern>
<linearGradient id="scan" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#58a6ff" stop-opacity="0"/><stop offset="0.5" stop-color="#58a6ff" stop-opacity="0.07"/><stop offset="1" stop-color="#58a6ff" stop-opacity="0"/></linearGradient>
<linearGradient id="ground" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#0d1117" stop-opacity="0"/><stop offset="1" stop-color="#161b22"/></linearGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>'''

    style = f'''
.name{{font:800 70px {FONT};letter-spacing:-1.5px}}
.role{{font:500 25px {FONT};fill:#c9d1d9}}
.tag{{font:500 16px {MONO};fill:#7d8590}}
.chip{{font:700 12.5px {FONT};letter-spacing:1.2px}}
.small{{font:600 12px {MONO};fill:#484f58;letter-spacing:2px}}'''

    body = f'''<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#grid)" opacity="0.9"/>
<rect width="{W}" height="{H}" fill="url(#glow1)"/><rect width="{W}" height="{H}" fill="url(#glow2)"/>
<rect width="{W}" height="140" fill="url(#scan)"><animate attributeName="y" values="-140;{H}" dur="7s" repeatCount="indefinite"/></rect>
{"".join(parts)}
<text x="72" y="66" class="small">BYX0000 · GITHUB PROFILE</text>
<text x="70" y="150" class="name" fill="url(#name)">Mesut Akatay</text>
<rect x="72" y="168" height="4" rx="2" fill="#1f6feb" width="0"><animate attributeName="width" values="0;240;240;0" keyTimes="0;0.15;0.85;1" dur="9s" repeatCount="indefinite"/></rect>
<rect x="72" y="168" height="4" rx="2" fill="#a371f7" width="0" opacity="0.8"><animate attributeName="width" values="0;0;120;120;0" keyTimes="0;0.12;0.3;0.85;1" dur="9s" repeatCount="indefinite"/></rect>
{"".join(role_txt)}
<text x="72" y="254" class="tag">$ build --at education × ai × synthetic-biology × open-knowledge</text>
<rect x="676" y="240" width="9" height="18" fill="#58a6ff"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>
{"".join(chip_svg)}
{"".join(helix)}
<text x="990" y="262" text-anchor="middle" class="small">ZIPTIDE · ZONULIN / TJ</text>
<rect y="320" width="{W}" height="{H-320}" fill="url(#ground)"/>
{t_body}
</g>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="#30363d"/>'''
    return svg(W, H, "Mesut Akatay — teacher, builder, iGEM PI, FRC lead coach", defs, body, style)


# ---------------------------------------------------------------- mamba strip
def strip(flip, name, label):
    W, H = 1200, 120
    t_defs, t_body = mamba(track(-440, 1640, 62, 17, 210, wander=7, wlam=620), name,
                           speed=95, start_at=0.55 if flip else 0.25, flip=flip)
    defs = t_defs + f'<linearGradient id="{name}-line" x1="0" x2="1"><stop offset="0" stop-color="#30363d" stop-opacity="0"/><stop offset="0.5" stop-color="#30363d"/><stop offset="1" stop-color="#30363d" stop-opacity="0"/></linearGradient>'
    style = f".lbl{{font:600 11px {MONO};fill:#3d444d;letter-spacing:3px}}"
    body = (f'<rect x="0" y="{H/2:.0f}" width="{W}" height="1" fill="url(#{name}-line)"/>'
            f'<text x="{W/2}" y="{H-8}" text-anchor="middle" class="lbl">{label}</text>' + t_body)
    return svg(W, H, "A black mamba slithering across the page", defs, body, style)


# ---------------------------------------------------------------- gold medal card
def gold():
    W, H = 1200, 270
    import random
    rnd = random.Random(3)
    sparkles = []
    for _ in range(16):
        x, y = rnd.uniform(40, W - 40), rnd.uniform(25, H - 25)
        d = rnd.uniform(2.2, 4.5); b = -rnd.uniform(0, d); s = rnd.uniform(3, 7)
        sparkles.append(f'<path d="M{x:.0f},{y-s:.1f} L{x+s*0.25:.1f},{y:.0f} L{x:.0f},{y+s:.1f} L{x-s*0.25:.1f},{y:.0f} Z M{x-s:.1f},{y:.0f} L{x:.0f},{y+s*0.25:.1f} L{x+s:.1f},{y:.0f} L{x:.0f},{y-s*0.25:.1f} Z" fill="#f2cc60">'
                        f'<animate attributeName="opacity" values="0;0.9;0" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></path>')
    chips = ["Model", "Integrated Human Practices", "Education", "Main-stage talk"]
    widths = [80, 228, 104, 140]
    cx = 330; chip_svg = []
    for c, w in zip(chips, widths):
        chip_svg.append(f'<g transform="translate({cx},196)"><rect width="{w}" height="30" rx="15" fill="#2b2410" stroke="#e3b341" stroke-opacity="0.5"/>'
                        f'<text x="{w/2}" y="20" text-anchor="middle" class="chip">{c}</text></g>')
        cx += w + 10
    defs = '''
<linearGradient id="gbg" x1="0" x2="1"><stop offset="0" stop-color="#17130a"/><stop offset="0.5" stop-color="#0d1117"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
<linearGradient id="gborder" x1="0" x2="1"><stop offset="0" stop-color="#e3b341"/><stop offset="0.6" stop-color="#e3b341" stop-opacity="0.25"/><stop offset="1" stop-color="#30363d"/></linearGradient>
<radialGradient id="medal" cx="0.38" cy="0.32" r="0.8"><stop offset="0" stop-color="#fff2b8"/><stop offset="0.35" stop-color="#f2cc60"/><stop offset="0.75" stop-color="#c78f1c"/><stop offset="1" stop-color="#7a5508"/></radialGradient>
<linearGradient id="gtext" x1="0" x2="1"><stop offset="0" stop-color="#fff2b8"/><stop offset="0.5" stop-color="#f2cc60"/><stop offset="1" stop-color="#d29922"/></linearGradient>
<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="disc"><circle cx="160" cy="146" r="66"/></clipPath>
<clipPath id="card"><rect width="1200" height="270" rx="18"/></clipPath>
<linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="#f2cc60" stop-opacity="0"/><stop offset="0.5" stop-color="#f2cc60" stop-opacity="0.08"/><stop offset="1" stop-color="#f2cc60" stop-opacity="0"/></linearGradient>'''
    style = f'''
.kick{{font:700 13px {MONO};fill:#d29922;letter-spacing:3px}}
.big{{font:800 58px {FONT};letter-spacing:-1px}}
.line{{font:500 19px {FONT};fill:#c9d1d9}}
.sub{{font:400 16px {FONT};fill:#8b949e}}
.chip{{font:700 13px {FONT};fill:#f2cc60}}
.mtxt{{font:800 22px {FONT};fill:#5c3d00;letter-spacing:2px}}
.myr{{font:800 15px {FONT};fill:#5c3d00;letter-spacing:3px}}'''
    body = f'''<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#gbg)"/>
<rect width="300" height="{H}" fill="url(#sweep)"><animate attributeName="x" values="-300;1200" dur="6s" repeatCount="indefinite"/></rect>
{"".join(sparkles)}
<path d="M118,8 L146,86 L160,80 L132,8 Z" fill="#1f6feb"/><path d="M202,8 L174,86 L160,80 L188,8 Z" fill="#8957e5"/>
<path d="M132,8 L160,80 L188,8" fill="none" stroke="#0d1117" stroke-width="2" opacity="0.4"/>
<g><animateTransform attributeName="transform" type="rotate" values="-4 160 84;4 160 84;-4 160 84" dur="5s" repeatCount="indefinite"/>
<circle cx="160" cy="146" r="72" fill="#7a5508"/>
<circle cx="160" cy="146" r="66" fill="url(#medal)"/>
<circle cx="160" cy="146" r="54" fill="none" stroke="#7a5508" stroke-width="2" stroke-dasharray="3 4" opacity="0.6"/>
<text x="160" y="142" text-anchor="middle" class="mtxt">GOLD</text>
<text x="160" y="166" text-anchor="middle" class="myr">iGEM 2026</text>
<g clip-path="url(#disc)"><rect x="60" y="60" width="40" height="180" fill="url(#shine)" transform="rotate(25 160 146)">
<animate attributeName="x" values="20;300;300" keyTimes="0;0.45;1" dur="4s" repeatCount="indefinite"/></rect></g>
</g>
<text x="330" y="62" class="kick">iGEM GRAND JAMBOREE · PARIS · NOV 13–16, 2026</text>
<text x="327" y="124" class="big" fill="url(#gtext)">Gold Medal</text>
<text x="330" y="158" class="line">Team GİKAL · ZipTide · #6490 — the only team from Türkiye in iGEM 2026</text>
<text x="330" y="182" class="sub">8-mer peptides targeting the zonulin / tight-junction pathway of the gut barrier</text>
{"".join(chip_svg)}
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="18" fill="none" stroke="url(#gborder)" stroke-width="1.5"/>'''
    return svg(W, H, "iGEM 2026 Gold Medal — Team GİKAL, ZipTide #6490", defs, body, style)


# ---------------------------------------------------------------- terminal
def terminal():
    W = 1200
    lines = [
        ("p", "$ whoami"),
        ("o", "Mesut Akatay — Turkish literature teacher who builds science teams and open tools"),
        ("p", "$ status --now"),
        ("k", "[iGEM]  ", "Gold 2026 in Paris → selecting the 2027 team, automating the dry lab"),
        ("k", "[FRC]   ", "Team #12423 · swerve build → Gotham Regional, New York · Apr 2027"),
        ("k", "[CS]    ", "Oracle Academy coordinator · 100-seat programme · classes from Dec 21"),
        ("k", "[SCI]   ", "TESS exoplanet scan · GenBankası · TÜBİTAK 2204-A research lines"),
        ("k", "[ROLE]  ", "stepping down as International Projects Coordinator · focus: building"),
        ("p", "$ echo $MOTTO"),
        ("o", "Scientia potentia est — but only when shared."),
    ]
    lh = 27; top = 74; H = top + lh * len(lines) + 34
    T = 16.0; t0 = 0.4
    out = []
    t = t0
    for i, ln in enumerate(lines):
        y = top + i * lh
        text = ("mesut@istanbul:~" + ln[1]) if ln[0] == "p" else (ln[1] if ln[0] != "k" else ln[1] + ln[2])
        n = len(text)
        dur = 0.9 if ln[0] == "p" else min(1.4, 0.35 + n * 0.012)
        a, b = t / T, (t + dur) / T
        w = int(n * 9.62) + 12
        cid = f"c{i}"
        out.append(f'<clipPath id="{cid}"><rect x="40" y="{y-19}" height="26" width="0">'
                   f'<animate attributeName="width" values="0;0;{w};{w};0" keyTimes="0;{a:.4f};{b:.4f};0.94;1" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>')
        if ln[0] == "p":
            out.append(f'<text x="40" y="{y}" class="t" clip-path="url(#{cid})"><tspan fill="#3fb950">mesut@istanbul</tspan><tspan fill="#8b949e">:</tspan><tspan fill="#58a6ff">~</tspan><tspan fill="#c9d1d9" xml:space="preserve">{ln[1]}</tspan></text>')
        elif ln[0] == "k":
            col = {"[iGEM]  ": "#e3b341", "[FRC]   ": "#f85149", "[CS]    ": "#ff7b72", "[SCI]   ": "#a371f7", "[ROLE]  ": "#58a6ff"}[ln[1]]
            out.append(f'<text x="40" y="{y}" class="t" clip-path="url(#{cid})" xml:space="preserve"><tspan fill="{col}">{ln[1]}</tspan><tspan fill="#c9d1d9">{ln[2]}</tspan></text>')
        else:
            out.append(f'<text x="40" y="{y}" class="t" fill="#8b949e" clip-path="url(#{cid})">{ln[1]}</text>')
        t += dur + 0.25
    # blinking cursor after last line
    y = top + len(lines) * lh
    out.append(f'<text x="40" y="{y}" class="t" fill="#3fb950">mesut@istanbul<tspan fill="#8b949e">:</tspan><tspan fill="#58a6ff">~</tspan><tspan fill="#c9d1d9">$</tspan></text>'
               f'<rect x="{40+9.62*17:.0f}" y="{y-16}" width="9" height="19" fill="#c9d1d9"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    style = f".t{{font:500 16px {MONO}}} .ttl{{font:500 13px {FONT};fill:#7d8590}}"
    defs = "".join(o for o in out if o.startswith("<clipPath"))
    body = f'''<rect width="{W}" height="{H}" rx="14" fill="#0d1117" stroke="#30363d"/>
<path d="M0,14 Q0,0 14,0 H{W-14} Q{W},0 {W},14 V40 H0 Z" fill="#161b22"/>
<circle cx="26" cy="20" r="6" fill="#ff5f57"/><circle cx="46" cy="20" r="6" fill="#febc2e"/><circle cx="66" cy="20" r="6" fill="#28c840"/>
<text x="{W/2}" y="25" text-anchor="middle" class="ttl">mesut@istanbul — zsh — 2026</text>
{"".join(o for o in out if not o.startswith("<clipPath"))}'''
    return svg(W, H, "Terminal: what Mesut Akatay is working on now", defs, body, style)


if __name__ == "__main__":
    files = {
        "hero.svg": hero(),
        "mamba-strip.svg": strip(False, "ms1", "· DENDROASPIS POLYLEPIS ·"),
        "mamba-strip-reverse.svg": strip(True, "ms2", "· FORK EVERYTHING · SHARE EVERYTHING · BUILD EVERYTHING ·"),
        "igem-gold.svg": gold(),
        "terminal.svg": terminal(),
    }
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(content)
        print(f"{name:28s} {len(content)/1024:7.1f} KB")
