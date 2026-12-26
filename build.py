"""Draw the profile dashboard and project cards in a dark and a light version.

Run: python build.py
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "assets"
THEMES = {
    "dark": dict(bg="#1b1330", card="#2a1f47", ink="#f4eefc", mute="#b3a5d1", acc="#c79bff", acc2="#ff9ec7", line="#3d2f63", ok="#7be0a8"),
    "light": dict(bg="#faf7ff", card="#ffffff", ink="#2b1a3d", mute="#6b5a80", acc="#7a45c9", acc2="#b83a80", line="#e2d8f0", ok="#1f7a4d"),
}
STATS = [
    ("43", "vehicle feature sets", "worked on at KPIT", "acc"),
    ("14,000", "test cases in the", "largest CAN cycles", "acc2"),
    ("+25%", "accuracy on a", "sensor display unit", "ok"),
    ("3×", "Robocon national", "qualifier, Top 10", "acc"),
]
PATH = [
    ("2018 – 2022", "B.E. Electronics", "& Telecom, Pune"),
    ("2022 – 2025", "KPIT Technologies", "Software Engineer"),
    ("2025 – 2028", "M.Sc. Embedded", "Systems, Chemnitz"),
]
SKILLS = [
    ["C", "C++", "Python", "Java", "CAPL"],
    ["CAN / CAN-FD", "Vector CANoe", "VHAL", "AOSP"],
    ["MATLAB", "Simulink", "Simscape", "Arduino", "Proteus"],
]
CARDS = {
    "job-radar": ("job-radar", "Python", "Finds job ads, removes duplicates", "and ranks what fits.", "acc"),
    "battery": ("battery-thermal-control", "Simulink · C", "Pump control for an EV battery,", "from model to tested C.", "acc2"),
    "display": ("seven-segment-display", "C · Arduino", "Display driver logic you can test", "without a board.", "ok"),
    "linkedin": ("Get in touch", "LinkedIn", "Working-student job now,", "mandatory internship in 2027.", "acc"),
}


def text(x, y, size, value, fill, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(value)}</text>')


def box(x, y, w, h, c, radius=16):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{c["card"]}" stroke="{c["line"]}"/>'


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(label)}" font-family="system-ui,-apple-system,Segoe UI,Roboto,sans-serif">{"".join(body)}</svg>\n')


def dashboard(c):
    body = [f'<rect width="840" height="742" rx="22" fill="{c["bg"]}"/>']
    # header
    body += [box(20, 20, 800, 138, c), f'<rect x="20" y="44" width="6" height="90" rx="3" fill="{c["acc"]}"/>',
             text(48, 72, 38, "Shreyas Gaiki", c["ink"], 700),
             text(48, 106, 22, "M.Sc. Embedded Systems student · TU Chemnitz", c["acc"], 600),
             text(48, 136, 20, "Before that: close to three years of automotive software at KPIT", c["mute"])]
    # stat tiles
    for i, (big, a, b, color) in enumerate(STATS):
        x = 20 + i * 203
        body += [box(x, 176, 191, 140, c), text(x + 95.5, 232, 42, big, c[color], 700, "middle"),
                 text(x + 95.5, 268, 18, a, c["mute"], 400, "middle"), text(x + 95.5, 292, 18, b, c["mute"], 400, "middle")]
    # path
    body += [box(20, 334, 800, 172, c), text(44, 368, 18, "PATH", c["mute"], 700),
             f'<line x1="153" x2="687" y1="394" y2="394" stroke="{c["line"]}" stroke-width="4"/>']
    for i, (years, a, b) in enumerate(PATH):
        x = 153 + i * 267
        now = i == len(PATH) - 1
        body += [f'<circle cx="{x}" cy="394" r="10" fill="{c["acc"] if now else c["card"]}" stroke="{c["acc"]}" stroke-width="4"/>',
                 text(x, 432, 20, years, c["acc"], 700, "middle"),
                 text(x, 460, 20, a, c["ink"], 600, "middle"), text(x, 485, 20, b, c["ink"], 600, "middle")]
    # skills
    body += [box(20, 524, 800, 198, c), text(44, 558, 18, "TOOLS I HAVE WORKED WITH", c["mute"], 700)]
    for row, names in enumerate(SKILLS):
        x, y = 44, 572 + row * 48
        for name in names:
            w = round(len(name) * 11.2 + 34)
            body += [f'<rect x="{x}" y="{y}" width="{w}" height="38" rx="19" fill="{c["bg"]}" stroke="{c["line"]}"/>',
                     text(x + w / 2, y + 26, 19, name, c["ink"], 500, "middle")]
            x += w + 10
    return svg(840, 742, "Profile dashboard of Shreyas Gaiki", body)


def card(c, name, tag, a, b, color):
    return svg(410, 158, f"{name}: {a} {b}", [
        f'<rect x="1" y="1" width="408" height="156" rx="16" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>',
        f'<rect x="1" y="26" width="6" height="106" rx="3" fill="{c[color]}"/>',
        text(26, 44, 25, name, c["ink"], 700), text(26, 78, 20, a, c["mute"]), text(26, 104, 20, b, c["mute"]),
        text(26, 137, 18, tag, c[color], 700), text(384, 137, 18, "open →", c["mute"], 600, "end")])


for theme, colors in THEMES.items():
    (OUT / f"dashboard-{theme}.svg").write_text(dashboard(colors), encoding="utf-8")
    for key, values in CARDS.items():
        (OUT / f"{key}-{theme}.svg").write_text(card(colors, *values), encoding="utf-8")
