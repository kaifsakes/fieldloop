#!/usr/bin/env python3
"""Generate the animated SVGs used in the README.

Run:  python3 assets/src/make_svgs.py
Writes assets/*.svg. No dependencies beyond the standard library.

The SVGs use CSS keyframes and SMIL, which GitHub renders when the file is
shown through an <img> tag. Each SVG draws its own dark card background, so
it reads the same in GitHub's light and dark themes.

The data in pattern.svg and verify.svg is the fictional PumpGuard example
(see examples/pumpguard); it illustrates the method, not real measurements.
"""
from __future__ import annotations

import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent

BG = "#0b1220"
CARD = "#111a2e"
EDGE = "#24324d"
TEXT = "#e5ecf6"
MUTED = "#8ea0bd"
CYAN = "#22d3ee"
GREEN = "#34d399"
AMBER = "#fbbf24"
RED = "#f87171"
VIOLET = "#a78bfa"
FONT = "ui-sans-serif, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def svg(w: int, h: int, body: str, style: str = "", title: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">
<title>{title}</title>
<style>
text {{ font-family: {FONT}; fill: {TEXT}; }}
.mono {{ font-family: {MONO}; }}
.muted {{ fill: {MUTED}; }}
{style}
</style>
<rect x="0" y="0" width="{w}" height="{h}" rx="18" fill="{BG}"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="{EDGE}"/>
{body}
</svg>
"""


# ---------------------------------------------------------------------------
# 1. The loop
# ---------------------------------------------------------------------------
def loop_svg() -> str:
    W, H = 1100, 660
    lead = [(0, "Spec"), (1, "Hardware", "research"), (2, "Capture", "system")]
    ring = [
        (3, "Data", "protocol"), (4, "Dashboard", "ingest + QA"), (5, "Label", "&amp; align"),
        (6, "Emulator", "bit-exact"), (7, "Pattern", "search"), (8, "Validate", "hold out groups"),
        (9, "Deploy", "OTA + shadow"), (10, "Field", "verify"), (11, "Iterate", "more data / retune"),
    ]
    human = {0, 2, 3, 8, 9, 10}
    cx, cy, r = 720, 345, 205
    lead_y = 345
    lead_x = [95, 215, 335]
    step = 1.0           # seconds per stage
    t_lead = 3 * step    # lead-in duration
    t_ring = 9 * step    # one loop
    css = [f"""
.node {{ fill: {CARD}; stroke: {EDGE}; stroke-width: 2; }}
.num {{ font-size: 20px; font-weight: 700; text-anchor: middle; dominant-baseline: central; }}
.lab {{ font-size: 15px; font-weight: 600; }}
.sub {{ font-size: 12px; fill: {MUTED}; }}
.track {{ fill: none; stroke: {EDGE}; stroke-width: 3; }}
.flow {{ fill: none; stroke: {CYAN}; stroke-width: 3; stroke-dasharray: 6 10; animation: flow 1.2s linear infinite; opacity: .55; }}
.retune {{ fill: none; stroke: {VIOLET}; stroke-width: 2.5; stroke-dasharray: 5 7; animation: flow 1.2s linear infinite; }}
@keyframes flow {{ to {{ stroke-dashoffset: -32; }} }}
@keyframes once {{ 0% {{ fill: {CARD}; stroke: {EDGE}; }} 30% {{ fill: #0e3a46; stroke: {CYAN}; }} 100% {{ fill: #0f3329; stroke: {GREEN}; }} }}
@keyframes lit {{ 0% {{ fill: #0e3a46; stroke: {CYAN}; }} {100*step/t_ring*1.2:.1f}% {{ fill: #0e3a46; stroke: {CYAN}; }} {100*step/t_ring*1.6:.1f}% {{ fill: {CARD}; stroke: {EDGE}; }} 100% {{ fill: {CARD}; stroke: {EDGE}; }} }}
.gate {{ fill: {AMBER}; }}
.gatet {{ font-size: 10px; font-weight: 800; fill: #1a1200; text-anchor: middle; dominant-baseline: central; }}
"""]
    body = []
    # title
    body.append(f'<text x="40" y="58" style="font-size:30px;font-weight:800">fieldloop</text>')
    body.append(f'<text x="40" y="86" class="muted" style="font-size:15px">Set up once, then loop. Every turn adds real data and evidence.</text>')
    # lead-in track
    body.append(f'<path class="track" d="M{lead_x[0]},{lead_y} L{cx-r},{cy}"/>')
    body.append(f'<path class="flow" d="M{lead_x[0]},{lead_y} L{cx-r},{cy}"/>')
    body.append(f'<text x="{lead_x[0]-30}" y="{lead_y-70}" class="muted" style="font-size:13px;font-weight:700;letter-spacing:.08em">SET UP ONCE</text>')
    # ring track
    ring_path = f"M{cx-r},{cy} A{r},{r} 0 1 1 {cx+r},{cy} A{r},{r} 0 1 1 {cx-r},{cy}"
    body.append(f'<path class="track" d="{ring_path}"/>')
    body.append(f'<path class="flow" d="{ring_path}"/>')
    body.append(f'<text x="{cx+r+60}" y="{cy-r+10}" class="muted" style="font-size:13px;font-weight:700;letter-spacing:.08em">THE LOOP ↻</text>')

    def ring_pos(k: int) -> tuple[float, float, float]:
        ang = math.radians(180 + (k - 3) * 40)
        return cx + r * math.cos(ang), cy + r * math.sin(ang), ang

    # retune shortcut 11 -> 7
    x11, y11, _ = ring_pos(11)
    x7, y7, _ = ring_pos(7)
    body.append(f'<path class="retune" d="M{x11:.1f},{y11:.1f} Q{cx},{cy+95} {x7:.1f},{y7:.1f}"/>')
    body.append(f'<text x="{cx}" y="{cy+78}" text-anchor="middle" style="font-size:12px;fill:{VIOLET};font-weight:600">retune shortcut (11 → 7)</text>')
    # centre text
    body.append(f'<text x="{cx}" y="{cy-22}" text-anchor="middle" style="font-size:17px;font-weight:700">real data → pattern</text>')
    body.append(f'<text x="{cx}" y="{cy+2}" text-anchor="middle" style="font-size:17px;font-weight:700">→ chip → field evidence</text>')
    body.append(f'<text x="{cx}" y="{cy+26}" text-anchor="middle" class="muted" style="font-size:13px">→ more data</text>')

    def node(x, y, k, l1, l2, anim, label_side):
        g = [f'<circle class="node" cx="{x:.1f}" cy="{y:.1f}" r="27" style="{anim}"/>',
             f'<text class="num" x="{x:.1f}" y="{y:.1f}">{k}</text>']
        if k in human:
            g.append(f'<circle class="gate" cx="{x+20:.1f}" cy="{y-20:.1f}" r="9"/>'
                     f'<text class="gatet" x="{x+20:.1f}" y="{y-20:.1f}">H</text>')
        lx, ly, anchor = label_side
        g.append(f'<text class="lab" x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}">{l1}</text>')
        if l2:
            g.append(f'<text class="sub" x="{lx:.1f}" y="{ly+16:.1f}" text-anchor="{anchor}">{l2}</text>')
        return "\n".join(g)

    for i, item in enumerate(lead):
        k, l1 = item[0], item[1]
        l2 = item[2] if len(item) > 2 else ""
        x = lead_x[i]
        anim = f"animation: once {step*1.0}s ease-out {i*step:.2f}s forwards;"
        body.append(node(x, lead_y, k, l1, l2, anim, (x, lead_y + 50, "middle")))

    for k, l1, l2 in ring:
        x, y, ang = ring_pos(k)
        delay = t_lead + (k - 3) * step
        anim = f"animation: lit {t_ring}s linear {delay:.2f}s infinite;"
        lx = cx + (r + 48) * math.cos(ang)
        ly = cy + (r + 48) * math.sin(ang)
        c = math.cos(ang)
        anchor = "middle" if abs(c) < 0.35 else ("start" if c > 0 else "end")
        if abs(c) < 0.35:
            ly += -6 if math.sin(ang) < 0 else 10
        body.append(node(x, y, k, l1, l2, anim, (lx, ly - 4, anchor)))

    # travelling pulse: lead-in once, then around the ring forever
    body.append(f"""<circle r="9" fill="{CYAN}" opacity="0">
  <animate attributeName="opacity" values="0;1" dur="0.01s" begin="0s" fill="freeze"/>
  <animateMotion dur="{t_lead}s" begin="0s" fill="freeze" path="M{lead_x[0]},{lead_y} L{cx-r},{cy}"/>
  <animate attributeName="opacity" values="1;0" dur="0.01s" begin="{t_lead}s" fill="freeze"/>
</circle>
<circle r="9" fill="{CYAN}" opacity="0">
  <animate attributeName="opacity" values="0;1" dur="0.01s" begin="{t_lead}s" fill="freeze"/>
  <animateMotion dur="{t_ring}s" begin="{t_lead}s" repeatCount="indefinite" path="{ring_path}"/>
</circle>""")
    # legend
    lgx, lgy = 40, H - 22
    body.append(f'<circle class="gate" cx="{lgx+9}" cy="{lgy-4}" r="9"/><text class="gatet" x="{lgx+9}" y="{lgy-4}">H</text>')
    body.append(f'<text x="{lgx+26}" y="{lgy}" class="muted" style="font-size:13px">human gate: you record, label, flash, approve, or open the holdout. Claude agents do the rest and write down what they did.</text>')
    return svg(W, H, "\n".join(body), "".join(css), "The fieldloop research loop")


# ---------------------------------------------------------------------------
# 2. Finding the pattern (fictional PumpGuard example)
# ---------------------------------------------------------------------------
def pattern_svg() -> str:
    W, H = 1100, 520
    x0, x1 = 90, 1040
    y_run, y_zero = 170, 400   # y of 100 % running current and of 0 A
    T = 14.0

    def Y(frac):  # current as fraction of running current
        return y_zero - (y_zero - y_run) * frac

    n = 240
    t_drop = 0.28   # where the drop happens (fraction of width)

    def trace(fn):
        pts = []
        for i in range(n + 1):
            u = i / n
            pts.append(f"{x0 + (x1-x0)*u:.1f},{Y(fn(u)):.1f}")
        return "M" + " L".join(pts)

    def wobble(u, a=0.012, f=55):
        return a * math.sin(u * f) + a * 0.6 * math.sin(u * f * 2.3 + 1)

    def dry(u):       # drop to a flat plateau ~0.5
        if u < t_drop:
            return 1.0 + wobble(u)
        d = min(1, (u - t_drop) / 0.03)
        return 1.0 - 0.5 * d + (0.004 * math.sin(u * 90) if d >= 1 else wobble(u))

    def stop(u):      # normal stop: drop to zero
        if u < t_drop:
            return 0.97 + wobble(u + .3)
        d = min(1, (u - t_drop) / 0.04)
        return 0.97 * (1 - d)

    def sag(u):       # mains sag: dip and recover
        if u < t_drop:
            return 1.02 + wobble(u + .7)
        if u < t_drop + 0.10:
            return 1.02 - 0.55 * math.sin(math.pi * (u - t_drop) / 0.10)
        return 1.02 + wobble(u + .7)

    def cycling(u):   # low-demand cycling: drops then wanders
        if u < t_drop:
            return 0.99 + wobble(u + 1.3)
        d = min(1, (u - t_drop) / 0.03)
        base = 0.99 - 0.45 * d
        return base + (0.16 * math.sin((u - t_drop) * 38) if d >= 1 else 0)

    traces = [("dry-run", dry, CYAN), ("normal stop", stop, MUTED), ("mains sag", sag, AMBER), ("low-demand cycling", cycling, VIOLET)]
    thr_y = Y(0.75)
    ax_ = x0 + (x1 - x0) * (t_drop + 0.06)
    bx_ = x0 + (x1 - x0) * (t_drop + 0.40)
    band_hi, band_lo = Y(0.62), Y(0.38)

    def kf(name, pts):  # opacity keyframes from (time_s, value) list
        body = " ".join(f"{100*t/T:.2f}% {{ opacity: {v}; }}" for t, v in pts)
        return f"@keyframes {name} {{ {body} }}\n"

    css = f"""
.axis {{ stroke: {EDGE}; stroke-width: 2; }}
.tr {{ fill: none; stroke-width: 3; stroke-linejoin: round; stroke-dasharray: 1400; stroke-dashoffset: 1400; animation: draw {T}s ease-out infinite; }}
@keyframes draw {{ 0% {{ stroke-dashoffset: 1400; }} 18% {{ stroke-dashoffset: 0; }} 92% {{ stroke-dashoffset: 0; opacity: 1; }} 100% {{ stroke-dashoffset: 0; opacity: 0; }} }}
.s1 {{ animation: s1 {T}s infinite; opacity: 0; }}
.s2 {{ animation: s2 {T}s infinite; opacity: 0; }}
.cap0 {{ animation: c0 {T}s infinite; }}
.cap1 {{ animation: c1 {T}s infinite; opacity: 0; }}
.cap2 {{ animation: c2 {T}s infinite; opacity: 0; }}
{kf('s1', [(0,0),(3.2,0),(3.8,1),(7.2,1),(7.8,0),(14,0)])}
{kf('s2', [(0,0),(7.8,0),(8.4,1),(12.8,1),(13.4,0),(14,0)])}
{kf('c0', [(0,1),(3.0,1),(3.4,0),(14,0)])}
{kf('c1', [(0,0),(3.4,0),(3.8,1),(7.2,1),(7.6,0),(14,0)])}
{kf('c2', [(0,0),(7.8,0),(8.2,1),(12.8,1),(13.2,0),(14,0)])}
"""
    b = []
    b.append(f'<text x="40" y="52" style="font-size:24px;font-weight:800">Finding the pattern</text>')
    b.append(f'<text x="40" y="78" class="muted" style="font-size:14px">Fictional PumpGuard example: pump current, aligned on the moment it drops. Which feature separates a dry-running pump from everything else?</text>')
    # captions
    b.append(f'<text class="cap0" x="40" y="118" style="font-size:16px;font-weight:700">1 · Collect labelled events from the field: the real thing and its confusers.</text>')
    b.append(f'<text class="cap1" x="40" y="118" style="font-size:16px;font-weight:700;fill:{RED}">2 · The obvious feature, "current dropped", fires on all four. It doesn\'t separate.</text>')
    b.append(f'<text class="cap2" x="40" y="118" style="font-size:16px;font-weight:700;fill:{GREEN}">3 · The aftermath does: only a dry-run settles on a low, flat plateau. That becomes the detector.</text>')
    # axes
    b.append(f'<line class="axis" x1="{x0}" y1="{y_zero}" x2="{x1}" y2="{y_zero}"/>')
    b.append(f'<line class="axis" x1="{x0}" y1="{y_run-30}" x2="{x0}" y2="{y_zero}"/>')
    b.append(f'<text x="{x0-10}" y="{y_run+4}" text-anchor="end" class="muted" style="font-size:12px">100 %</text>')
    b.append(f'<text x="{x0-10}" y="{y_zero+4}" text-anchor="end" class="muted" style="font-size:12px">0</text>')
    b.append(f'<text x="{x1}" y="{y_zero+22}" text-anchor="end" class="muted" style="font-size:12px">time →</text>')
    # step 2: threshold + X marks
    s1 = [f'<line x1="{x0}" y1="{thr_y:.1f}" x2="{x1}" y2="{thr_y:.1f}" stroke="{RED}" stroke-width="2" stroke-dasharray="8 6"/>',
          f'<text x="{x1-4}" y="{thr_y-8:.1f}" text-anchor="end" style="font-size:12px;fill:{RED}">alarm if current &lt; 75 %</text>']
    for j, (_, _, col) in enumerate(traces):
        xx = x0 + (x1 - x0) * (t_drop + 0.035) + j * 26
        s1.append(f'<text x="{xx:.1f}" y="{thr_y+30:.1f}" style="font-size:20px;font-weight:800;fill:{col}">✕</text>')
    b.append(f'<g class="s1">{"".join(s1)}</g>')
    # step 3: aftermath band
    s2 = [f'<rect x="{ax_:.1f}" y="{band_hi:.1f}" width="{bx_-ax_:.1f}" height="{band_lo-band_hi:.1f}" fill="{GREEN}" opacity="0.12" stroke="{GREEN}" stroke-dasharray="5 5"/>',
          f'<rect x="{(ax_+bx_)/2-200:.1f}" y="{Y(0.2)-16:.1f}" width="400" height="24" rx="6" fill="{BG}" opacity=".9"/><text x="{(ax_+bx_)/2:.1f}" y="{Y(0.2):.1f}" text-anchor="middle" style="font-size:13px;font-weight:600;fill:{GREEN}">held flat inside 40–60 % for &gt; 2 s, pressure collapsed</text>',
          f'<circle cx="{bx_+22:.1f}" cy="{Y(0.5):.1f}" r="16" fill="{GREEN}"/><text x="{bx_+22:.1f}" y="{Y(0.5)+7:.1f}" text-anchor="middle" style="font-size:20px;font-weight:900;fill:{BG}">✓</text>']
    # traces + legend
    for j, (name, fn, col) in enumerate(traces):
        b.append(f'<path class="tr" stroke="{col}" d="{trace(fn)}" style="animation-delay:{j*0.25:.2f}s"/>')
        lx = 90 + j * 230
        b.append(f'<rect x="{lx}" y="{H-52}" width="22" height="5" rx="2" fill="{col}"/><text x="{lx+30}" y="{H-45}" style="font-size:14px">{name}</text>')
    b.append(f'<g class="s2">{"".join(s2)}</g>')
    b.append(f'<text x="{W-40}" y="52" text-anchor="end" class="muted" style="font-size:12px">illustrative, not real data</text>')
    return svg(W, H, "\n".join(b), css, "Finding the pattern: the aftermath separates, the drop does not")


# ---------------------------------------------------------------------------
# 3. Device vs emulator gate
# ---------------------------------------------------------------------------
def verify_svg() -> str:
    W, H = 1100, 400
    T = 12.0
    x0, x1 = 150, 1040
    yd, ye = 175, 285
    alarms = [0.06, 0.17, 0.31, 0.44, 0.58, 0.71, 0.86, 0.95]
    bad = 4  # index that mismatches at first
    css = f"""
.lane {{ stroke: {EDGE}; stroke-width: 2; }}
.tick {{ stroke-width: 4; stroke-linecap: round; }}
.link {{ stroke: {GREEN}; stroke-width: 2; stroke-dasharray: 110; stroke-dashoffset: 110; animation: link {T}s infinite; }}
@keyframes link {{ 0%,8% {{ stroke-dashoffset: 110; opacity: 1; }} 22% {{ stroke-dashoffset: 0; }} 92% {{ stroke-dashoffset: 0; opacity: 1; }} 100% {{ opacity: 0; }} }}
.miss {{ animation: miss {T}s infinite; }}
@keyframes miss {{ 0%,24% {{ opacity: 0; }} 27%,33%,39%,45%,52% {{ opacity: 1; }} 30%,36%,42% {{ opacity: .25; }} 58%,100% {{ opacity: 0; }} }}
.fixed {{ animation: fixed {T}s infinite; opacity: 0; }}
@keyframes fixed {{ 0%,58% {{ opacity: 0; }} 63%,92% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
.c1 {{ animation: c1 {T}s infinite; }}
@keyframes c1 {{ 0%,22% {{ opacity: 1; }} 25%,100% {{ opacity: 0; }} }}
.c2 {{ animation: c2 {T}s infinite; opacity: 0; }}
@keyframes c2 {{ 0%,24% {{ opacity: 0; }} 27%,56% {{ opacity: 1; }} 59%,100% {{ opacity: 0; }} }}
.c3 {{ animation: c3 {T}s infinite; opacity: 0; }}
@keyframes c3 {{ 0%,59% {{ opacity: 0; }} 62%,92% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
"""
    b = [f'<text x="40" y="52" style="font-size:24px;font-weight:800">The truth gate: device = emulator, alarm by alarm</text>',
         f'<text x="40" y="78" class="muted" style="font-size:14px">Every field recording is replayed through the bit-exact emulator. One unexplained mismatch halts field sessions until it is understood (rule R27).</text>']
    b.append(f'<text x="{x0-20}" y="{yd+5}" text-anchor="end" style="font-size:15px;font-weight:700">device log</text>')
    b.append(f'<text x="{x0-20}" y="{ye+5}" text-anchor="end" style="font-size:15px;font-weight:700">emulator</text>')
    b.append(f'<line class="lane" x1="{x0}" y1="{yd}" x2="{x1}" y2="{yd}"/><line class="lane" x1="{x0}" y1="{ye}" x2="{x1}" y2="{ye}"/>')
    for i, a in enumerate(alarms):
        x = x0 + (x1 - x0) * a
        if i != bad:  # the device did not alarm here; only the emulator did
            b.append(f'<line class="tick" x1="{x:.1f}" y1="{yd-16}" x2="{x:.1f}" y2="{yd+16}" stroke="{CYAN}"/>')
        if i == bad:
            # emulator fires too (≥) where the chip does not (>): emulator-only alarm
            b.append(f'<line class="tick" x1="{x:.1f}" y1="{ye-16}" x2="{x:.1f}" y2="{ye+16}" stroke="{RED}"/>')
        else:
            b.append(f'<line class="tick" x1="{x:.1f}" y1="{ye-16}" x2="{x:.1f}" y2="{ye+16}" stroke="{CYAN}"/>')
            b.append(f'<line class="link" x1="{x:.1f}" y1="{yd+18}" x2="{x:.1f}" y2="{ye-18}" style="animation-delay:{i*0.12:.2f}s"/>')
    xb = x0 + (x1 - x0) * alarms[bad]
    # device tick for the bad one is drawn AFTER the fix (chip had it; emulator had extra one) - show as emulator-only
    b.append(f'<g class="miss"><rect x="{xb-60:.1f}" y="{ye+26}" width="120" height="28" rx="6" fill="{RED}" opacity=".18" stroke="{RED}"/><text x="{xb:.1f}" y="{ye+45}" text-anchor="middle" style="font-size:14px;font-weight:800;fill:{RED}">HALT</text></g>')
    b.append(f'<g class="fixed"><line x1="{xb:.1f}" y1="{ye-21}" x2="{xb:.1f}" y2="{ye+21}" stroke="{BG}" stroke-width="9"/><line x1="{xb-12:.1f}" y1="{ye}" x2="{xb+12:.1f}" y2="{ye}" stroke="{EDGE}" stroke-width="2"/><text x="{xb:.1f}" y="{ye+45}" text-anchor="middle" style="font-size:14px;font-weight:800;fill:{GREEN}">resolved</text></g>')
    b.append(f'<text class="c1" x="40" y="{H-34}" style="font-size:15px">Match each device alarm to an emulator alarm within a small window …</text>')
    b.append(f'<text class="c2" x="40" y="{H-34}" style="font-size:15px;fill:{RED}">… an emulator-only alarm. Stop the field sessions. Don\'t retune around it: find the cause.</text>')
    b.append(f'<text class="c3" x="40" y="{H-34}" style="font-size:15px;fill:{GREEN}">Cause: the chip compares "&gt;", the emulator assumed "≥". Fix the emulator, re-verify every past session, resume.</text>')
    b.append(f'<text x="{W-40}" y="{H-14}" text-anchor="end" class="muted" style="font-size:12px">fictional example</text>')
    return svg(W, H, "\n".join(b), css, "Device versus emulator gate")


# ---------------------------------------------------------------------------
# 4. The agent team and its feedback loops
# ---------------------------------------------------------------------------
def team_svg() -> str:
    W, H = 1100, 640
    # right column = the field loop; left = the build roles around the lead
    N = {
        "human": (560, 140, "You", "record · label · flash · approve", AMBER, 250),
        "lead": (430, 320, "loop-lead", "routes work · keeps STATUS · gates", CYAN, 250),
        "hw": (150, 175, "hardware-researcher", "datasheets → constraints", TEXT, 210),
        "fw": (140, 320, "firmware-engineer", "logging · alarms · OTA", TEXT, 210),
        "app": (150, 465, "app-engineer", "capture · labels · export", TEXT, 210),
        "dash": (225, 565, "dashboard-engineer", "ingest · QA · labels", TEXT, 210),
        "emu": (460, 565, "emulator-engineer", "bit-exact · export gate", TEXT, 210),
        "rev": (690, 565, "reviewer", "independent review", MUTED, 190),
        "field": (920, 140, "field-analyst", "device = emulator? · FA/h", GREEN, 210),
        "res": (920, 320, "pattern-researcher", "hypotheses · batches", VIOLET, 210),
        "val": (920, 480, "validator", "hold out groups · holdout once", VIOLET, 230),
    }
    css = f"""
.edge {{ stroke: {EDGE}; stroke-width: 2; fill: none; }}
.l2 {{ stroke: {VIOLET}; stroke-width: 2.5; fill: none; stroke-dasharray: 5 7; animation: fl 1s linear infinite; }}
.l1 {{ stroke: {GREEN}; stroke-width: 2.5; fill: none; stroke-dasharray: 5 7; animation: fl 1.4s linear infinite; }}
@keyframes fl {{ to {{ stroke-dashoffset: -24; }} }}
.box {{ fill: {CARD}; stroke-width: 2; }}
.nm {{ font-size: 14px; font-weight: 700; text-anchor: middle; }}
.ds {{ font-size: 11px; fill: {MUTED}; text-anchor: middle; }}
.pk {{ font-size: 11px; font-weight: 700; }}
"""
    b = [f'<text x="40" y="52" style="font-size:24px;font-weight:800">The team: Claude agents with fixed roles, handing work off through files</text>',
         f'<text x="40" y="78" class="muted" style="font-size:14px">The researcher proposes and the validator scores (never the same agent). Field results flow back in. You hold every irreversible step.</text>']
    lx, ly = N["lead"][:2]
    for k in ("human", "hw", "fw", "app", "dash", "emu", "rev", "res"):
        x, y = N[k][:2]
        b.append(f'<line class="edge" x1="{x}" y1="{y}" x2="{lx}" y2="{ly}"/>')
    hx, hy = N["human"][:2]
    fx, fy = N["field"][:2]
    rx, ry = N["res"][:2]
    vx, vy = N["val"][:2]
    p_ota = f"M{hx+125},{hy} L{fx-105},{fy}"
    p_neg = f"M{fx},{fy+26} L{rx},{ry-26}"
    p_batch = f"M{rx-40},{ry+26} L{vx-40},{vy-26}"
    p_scores = f"M{vx+40},{vy-26} L{rx+40},{ry+26}"
    p_rel = f"M{vx-115},{vy} C{vx-240},{vy} {hx+150},{hy+120} {hx+60},{hy+26}"
    for d in (p_ota, p_neg, p_rel):
        b.append(f'<path class="l1" d="{d}"/>')
    for d in (p_batch, p_scores):
        b.append(f'<path class="l2" d="{d}"/>')
    for k, (x, y, nm, ds, col, w) in N.items():
        b.append(f'<rect class="box" x="{x-w/2}" y="{y-26}" width="{w}" height="52" rx="10" stroke="{col}"/>')
        b.append(f'<text class="nm" x="{x}" y="{y-4}" style="fill:{col}">{nm}</text>')
        b.append(f'<text class="ds" x="{x}" y="{y+14}">{ds}</text>')

    T = 8.0  # one turn of the field loop

    def packet(label, path, start, length, col):
        """Visible from start to start+length (fractions of T), moving along path."""
        a, z = start, start + length
        kt = f"0;{a:.3f};{a+0.001:.3f};{z:.3f};{z+0.001:.3f};1"
        w = 8 + 6.4 * len(label)
        return (f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/>'
                f'<animateMotion dur="{T}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;0;1;1;1" keyTimes="{kt}" calcMode="linear"/>'
                f'<rect x="{-w/2:.0f}" y="-11" width="{w:.0f}" height="22" rx="11" fill="{col}"/>'
                f'<text class="pk" x="0" y="4" text-anchor="middle" style="fill:#0b1220">{label}</text></g>')
    b.append(packet("OTA + field data", p_ota, 0.00, 0.16, AMBER))
    b.append(packet("hard negatives", p_neg, 0.18, 0.14, GREEN))
    b.append(packet("batch.json", p_batch, 0.34, 0.10, VIOLET))
    b.append(packet("scores", p_scores, 0.46, 0.10, VIOLET))
    b.append(packet("batch.json", p_batch, 0.58, 0.10, VIOLET))
    b.append(packet("scores", p_scores, 0.70, 0.10, VIOLET))
    b.append(packet("release v2", p_rel, 0.82, 0.16, GREEN))
    b.append(f'<line x1="40" y1="{H-22}" x2="80" y2="{H-22}" class="l2"/><text x="90" y="{H-18}" class="muted" style="font-size:13px">research loop (hours)</text>')
    b.append(f'<line x1="260" y1="{H-22}" x2="300" y2="{H-22}" class="l1"/><text x="310" y="{H-18}" class="muted" style="font-size:13px">field loop (weeks)</text>')
    b.append(f'<text x="{W-40}" y="{H-18}" text-anchor="end" class="muted" style="font-size:13px">+ truth, contract, design and lesson loops (see AGENTS.md)</text>')
    return svg(W, H, "\n".join(b), css, "The fieldloop agent team and feedback loops")


# ---------------------------------------------------------------------------
# 5. Terminal demo
# ---------------------------------------------------------------------------
def terminal_svg() -> str:
    W, H = 1100, 470
    lines = [
        ("$ ", "claude", MUTED, TEXT),
        ("> ", "/fieldloop:fieldloop", CYAN, TEXT),
        ("● ", "Which sensor(s) and controller?         PMX-40 power monitor + ESP32-class MCU", AMBER, TEXT),
        ("● ", "How does data leave the device?         BLE to a technician app; SD card copy", AMBER, TEXT),
        ("● ", "What pattern do you want to find?       pump running dry, alarm within 10 s", AMBER, TEXT),
        ("● ", "False-alarm budget? Grouping unit?      ≤ 1 per pump-week · pump sites", AMBER, TEXT),
        ("✓ ", "docs/PROJECT.md written. Approve it?    yes", GREEN, TEXT),
        ("✓ ", "scaffolded CLAUDE.md AGENTS.md SKILLS.md docs/ research/ releases/", GREEN, TEXT),
        ("→ ", "next: /fieldloop:hardware-research  (hardware-researcher is reading 3 datasheets…)", CYAN, TEXT),
        ("→ ", "you: nothing yet. I'll ask for a bench recording at stage 2.", CYAN, MUTED),
    ]
    T = 16.0
    step = 1.1
    css = f"""
.ln {{ opacity: 0; font-size: 15px; }}
.cur {{ animation: blink 1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
"""
    for i in range(len(lines)):
        a = 0.6 + i * step
        css += (f"@keyframes l{i} {{ 0% {{ opacity: 0; }} {100*a/T:.2f}% {{ opacity: 0; }} {100*(a+0.15)/T:.2f}% {{ opacity: 1; }} "
                f"94% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}\n.l{i} {{ animation: l{i} {T}s infinite; }}\n")
    b = [f'<circle cx="34" cy="30" r="7" fill="#ff5f57"/><circle cx="56" cy="30" r="7" fill="#febc2e"/><circle cx="78" cy="30" r="7" fill="#28c840"/>',
         f'<text x="{W/2}" y="35" text-anchor="middle" class="muted" style="font-size:13px">~/pumpguard (fictional project)</text>',
         f'<line x1="1" y1="56" x2="{W-1}" y2="56" stroke="{EDGE}"/>']
    y = 96
    for i, (p, t, pc, tc) in enumerate(lines):
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        b.append(f'<text class="mono ln l{i}" x="36" y="{y}" xml:space="preserve"><tspan style="fill:{pc}">{p}</tspan><tspan style="fill:{tc}">{t}</tspan></text>')
        y += 34
    return svg(W, H, "\n".join(b), css, "fieldloop setup in Claude Code")


def main() -> None:
    files = {
        "loop.svg": loop_svg(),
        "pattern.svg": pattern_svg(),
        "verify.svg": verify_svg(),
        "team.svg": team_svg(),
        "terminal.svg": terminal_svg(),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"wrote assets/{name} ({len(content)//1024} KB)")


if __name__ == "__main__":
    main()
