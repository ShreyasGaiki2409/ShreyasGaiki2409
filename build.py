"""Draws the panels on the profile page: assets/<panel>-dark.svg and assets/<panel>-light.svg. Run: python build.py"""
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent / "assets"
# bus = CAN wiring, up = temperature rising, sig = data, results and falling temperature
THEMES = {
    "dark": dict(bg="#0d1117", panel="#10161e", bar="#1a222c", frame="#48525e", grid="#222b35",
                 text="#e6edf3", muted="#a3aebb", bus="#3fb99a", wire="#2c7a69", up="#e3a13a", sig="#62acf5",
                 sigfill="#17324d", sigsoft="#122436", off="#26303b"),
    "light": dict(bg="#ffffff", panel="#ffffff", bar="#eef2f5", frame="#8a96a3", grid="#e1e6eb",
                  text="#17202a", muted="#4d5967", bus="#0b7a5f", wire="#6fae9f", up="#9a5b00", sig="#0b5cad",
                  sigfill="#cfe2f6", sigsoft="#eaf2fb", off="#dde3e9"),
}
MONO = "ui-monospace,Consolas,Menlo,monospace"
SANS = "system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
W, H = 420, 312                             # one tile; two fit side by side on GitHub, one on a phone
TILES = {}


def tile(title, note="", w=W, h=H):
    """Register a drawing function as one panel."""
    def add(fn):
        TILES[fn.__name__.replace("_", "-")] = (fn, title, note, w, h)
        return fn
    return add


class Sheet:
    def __init__(self, c):
        self.c, self.o = c, []

    def t(self, x, y, s, size=17, col="text", b=False, mono=False, a="start", halo=False):
        self.o.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{self.c[col]}"'
                      f'{" font-weight=\"700\"" if b else ""}{" class=\"m\"" if mono else ""}'
                      f'{f" stroke=\"{self.c['panel']}\" stroke-width=\"7\" paint-order=\"stroke\"" if halo else ""}'
                      f'{"" if a == "start" else f" text-anchor=\"{a}\""}>{escape(s)}</text>')

    def r(self, x, y, w, h, fill="none", stroke=None, sw=1.5, dash=None):
        self.o.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{self.c.get(fill, fill)}"'
                      + (f' stroke="{self.c[stroke]}" stroke-width="{sw}"' if stroke else "")
                      + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def p(self, pts, col="frame", sw=1.5, dash=None):
        d = "M" + "L".join(f"{x:g} {y:g}" for x, y in pts)
        self.o.append(f'<path d="{d}" fill="none" stroke="{self.c[col]}" stroke-width="{sw}"'
                      + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def head(self, x, y, d, col, s=7):
        """Arrow head with its tip at x,y pointing u, d, l or r."""
        dx, dy = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}[d]
        bx, by = x - dx * s * 1.7, y - dy * s * 1.7
        self.o.append(f'<path d="M{x:g} {y:g}L{bx + dy * s:g} {by + dx * s:g}L{bx - dy * s:g} {by - dx * s:g}Z"'
                      f' fill="{self.c[col]}"/>')

    def frame(self, w, h, title, note):
        self.r(1, 1, w - 2, h - 2, "panel", "frame")
        self.r(1, 1, w - 2, 36, "bar", "frame")
        self.t(14, 25, title, 17, "text", True)
        if note:
            self.t(w - 14, 25, note, 14, "muted", mono=True, a="end")

    def foot(self, s, col="muted"):
        self.p([(1, H - 36), (W - 1, H - 36)], "grid")
        self.t(14, H - 13, s, 15, col)

    def box(self, x, y, w, h, s, fill="sigfill", stroke="sig", size=15, b=False):
        self.r(x, y, w, h, fill, stroke)
        self.t(x + w / 2, y + h / 2 + size * .35, s, size, b=b, a="middle")


def seg7(s, x, y, w, h, byte):
    """One digit. Bit order as in the MAX7219 without decode: DP A B C D E F G."""
    m, k = h / 2, 4
    segs = [(0x40, x, y, w, 0), (0x20, x + w, y, 0, m), (0x10, x + w, y + m, 0, m), (0x08, x, y + h, w, 0),
            (0x04, x, y + m, 0, m), (0x02, x, y, 0, m), (0x01, x, y + m, w, 0)]
    for on in (False, True):
        for bit, sx, sy, dx, dy in segs:
            if bool(byte & bit) == on:
                a, b = (k, 0) if dx else (0, k)
                s.p([(sx + a, sy + b), (sx + dx - a, sy + dy - b)], "sig" if on else "off", 6)
    s.r(x + w + 8, y + h - 3, 6, 6, "sig" if byte & 0x80 else "off")


# ---- header, wide and for phones ------------------------------------------------
KPIS = [("close to 3 years", "at KPIT, Pune"), ("43", "VHAL feature sets"),
        ("up to 14,000", "CAN test cases per cycle"), ("9.19 / 10", "CGPA, bachelor's degree")]


@tile("Profile", "Chemnitz, Germany", 848, 262)
def header(s):
    s.t(24, 88, "Shreyas Gaiki", 40, b=True)
    s.t(24, 120, "M.Sc. Embedded Systems, TU Chemnitz", 20, b=True)
    s.t(24, 147, "Before: automotive software engineer at KPIT", 17, "muted")
    s.r(500, 54, 328, 104, "sigsoft", "sig")
    s.t(516, 79, "Looking for", 16, "sig", True)
    s.t(516, 107, "Now", 16, "muted", mono=True)
    s.t(566, 107, "Werkstudent / HiWi, embedded", 17, b=True)
    s.t(516, 139, "2027", 16, "muted", mono=True)
    s.t(566, 139, "Mandatory internship", 17, b=True)
    s.p([(1, 176), (847, 176)])
    for i, (v, a) in enumerate(KPIS):
        x = 1 + i * 211.5
        if i:
            s.p([(x, 176), (x, 261)])
        s.t(x + 16, 213, v, 20, "sig", True, True)
        s.t(x + 16, 239, a, 15.5)


@tile("Profile", "Chemnitz, Germany", W, 430)
def header_phone(s):
    s.t(16, 84, "Shreyas Gaiki", 36, b=True)
    s.t(16, 114, "M.Sc. Embedded Systems, TU Chemnitz", 19, b=True)
    s.t(16, 140, "Before: automotive engineer at KPIT", 17, "muted")
    s.r(16, 158, 388, 96, "sigsoft", "sig")
    s.t(30, 182, "Looking for", 17, "sig", True)
    s.t(30, 209, "Now", 16, "muted", mono=True)
    s.t(80, 209, "Werkstudent / HiWi, embedded", 18, b=True)
    s.t(30, 238, "2027", 16, "muted", mono=True)
    s.t(80, 238, "Mandatory internship", 18, b=True)
    for i, (v, a) in enumerate(KPIS):
        x, y = 1 + i % 2 * 209, 270 + i // 2 * 80
        s.r(x, y, 209, 80, "none", "frame")
        s.t(x + 14, y + 34, v, 19, "sig", True, True)
        s.t(x + 14, y + 60, a, 16)


# ---- projects ---------------------------------------------------------------------
@tile("battery-thermal-control", "Simulink, C")
def battery(s):
    x0, x1, yt, yb = 62, 400, 84, 222
    X = lambda k: x0 + (k - 285) / 40 * (x1 - x0)
    Y = lambda f: yb - f / 0.6 * (yb - yt)
    for k in range(285, 326, 10):
        s.p([(X(k), yt), (X(k), yb)], "grid")
        s.t(X(k), yb + 19, str(k), 14, "muted", mono=True, a="middle" if k < 325 else "end")
    for f in (.05, .25, .5):
        s.p([(x0, Y(f)), (x1, Y(f))], "grid")
        s.t(x0 - 8, Y(f) + 5, f"{f:.2f}", 14, "muted", mono=True, a="end")
    s.r(x0, yt, x1 - x0, yb - yt, "none", "frame")
    lo, me, hi, q = Y(.05), Y(.25), Y(.5), 2.5
    s.p([(X(285), lo - q), (X(305), lo - q), (X(305), me - q), (X(315), me - q), (X(315), hi - q), (X(325), hi - q)], "up", 3)
    s.p([(X(325), hi + q), (X(305), hi + q), (X(305), me + q), (X(295), me + q), (X(295), lo + q), (X(285), lo + q)], "sig", 3, "8 4")
    s.head(X(315), (me + hi) / 2 - 8, "u", "up", 6)
    s.head(X(295), (lo + me) / 2 + 8, "d", "sig", 6)
    s.t(X(300), lo - 11, "LOW", 14, "muted", True, True, "middle")
    s.t(X(310), me + 21, "MED", 14, "muted", True, True, "middle")
    s.t(X(320), hi + 21, "HIGH", 14, "muted", True, True, "middle")
    s.t(14, 64, "Pump flow, kg/s", 15, b=True)
    s.p([(170, 59), (196, 59)], "up", 3)
    s.t(202, 64, "heating", 15)
    s.p([(278, 59), (304, 59)], "sig", 3, "8 4")
    s.t(310, 64, "cooling", 15)
    s.t(x1, yb + 40, "Battery temperature, K", 14, "muted", a="end")
    s.foot("18 checks pass. Team of three; I did the control logic.")


@tile("pocket-planner", "JavaScript")
def pocket(s):
    s.t(14, 62, "Phone planner that works offline and syncs later", 15, b=True)
    for x, n, note in ((22, "Phone", "full copy"), (288, "Laptop", "full copy")):
        s.r(x, 84, 110, 132, "none", "frame")
        s.t(x + 55, 106, n, 15, b=True, a="middle")
        for i, on in enumerate((1, 1, 0) if n == "Phone" else (1, 0, 1)):
            s.r(x + 16, 120 + i * 22, 13, 13, "sig" if on else "none", "sig")
            s.r(x + 38, 124 + i * 22, 54, 5, "off")
        s.t(x + 55, 206, note, 14, "muted", a="middle")
    s.box(172, 122, 76, 56, "Hub", b=True)
    for y, d in ((138, 1), (162, -1)):
        for a, b in ((132, 172), (248, 288)):
            s.p([(a + 5, y), (b - 5, y)], "bus", 2)
            s.head(b - 2 if d > 0 else a + 2, y, "r" if d > 0 else "l", "bus", 5)
    s.t(14, 244, "Only changes travel. The later edit wins, per field.", 15)
    s.t(14, 266, "Habits, goals, journal, focus timer. No libraries.", 15)
    s.foot("Tests: two devices, offline edits, conflicts")


@tile("new-tab-planner", "Chrome extension")
def newtab(s):
    s.t(14, 62, "A new tab page with today's plan and exams", 15, b=True)
    s.r(14, 76, 392, 154, "sigsoft", "frame")
    s.r(24, 86, 122, 62, "panel", "frame")
    s.t(34, 120, "08:00", 28, "sig", True, True)
    s.t(34, 139, "Monday", 14, "muted")
    s.r(24, 156, 122, 64, "panel", "frame")
    for i in range(3):
        s.r(34, 164 + i * 18, 11, 11, "sig" if i == 0 else "none", "sig")
        s.r(54, 168 + i * 18, 78 - i * 14, 5, "off")
    s.r(256, 86, 140, 76, "panel", "frame")
    s.t(266, 106, "Today", 14, b=True)
    for i, h in enumerate(("08:00", "10:00", "14:00")):
        s.t(266, 122 + i * 15, h, 13, "muted", mono=True)
        s.r(316, 115 + i * 15, 66 - i * 12, 5, "off")
    s.r(256, 170, 140, 50, "panel", "frame")
    s.t(266, 191, "Exam", 14, b=True)
    s.t(386, 191, "12 days", 14, "up", True, a="end")
    s.r(266, 201, 120, 7, "off")
    s.r(266, 201, 84, 7, "up")
    s.t(201, 158, "picture", 14, "muted", a="middle")
    s.t(14, 256, "Groups tabs, sorts bookmarks with undo. Sends nothing.", 15)
    s.foot("5 tests pass. Reads an .ics calendar file.")


@tile("job-radar", "Python")
def jobradar(s):
    s.t(14, 62, "Finds, checks and ranks job ads. Demo run:", 15, b=True)
    x = 14
    for i, (n, v, w) in enumerate((("Collect", "7", 78), ("Unique", "5", 74), ("Check", "5", 70), ("Rank", "0\u2013100", 90))):
        s.r(x, 76, w, 50, "sigfill", "sig")
        s.t(x + w / 2, 96, n, 15, b=True, a="middle")
        s.t(x + w / 2, 116, v, 15, "sig", True, True, "middle")
        if i < 3:
            s.p([(x + w, 101), (x + w + 16, 101)], "muted", 2)
            s.head(x + w + 25, 101, "r", "muted", 5)
        x += w + 26.6
    for i, (sc, n) in enumerate(((100, "Embedded Software"), (64, "Test Automation"), (36, "Firmware (needs German)"))):
        y = 144 + i * 27
        s.r(14, y, 130, 18, "off")
        s.r(14, y, 1.3 * sc, 18, "sig")
        s.t(180, y + 14, str(sc), 15, "sig", True, True, "end")
        s.t(192, y + 14, n, 15)
    s.t(14, 248, "Reads 6 job sources. Two more ads scored 0:", 15)
    s.t(14, 267, "wrong level, or a finished degree needed.", 15)
    s.foot("25 tests pass. Open for contributions.")


@tile("seven-segment-display", "C, Arduino")
def sevenseg(s):
    s.t(14, 62, "Turns a reading into MAX7219 display bytes", 15, b=True)
    s.t(14, 92, 'seg7_format("-12.5", digits, 4)', 15, "sig", mono=True)
    for i, byte in enumerate((0x01, 0x30, 0x6D | 0x80, 0x5B)):       # "-12.5", as in the repo's tests
        dx = 40 + i * 94
        seg7(s, dx, 114, 40, 78, byte)
        s.t(dx + 22, 222, f"0x{byte:02X}", 16, "muted", mono=True, a="middle")
    s.t(14, 256, "No floating point, no dynamic memory.", 15)
    s.foot("21 checks pass. Not yet tested on hardware.")


@tile("cantools: pull request 999", "Python, CAN")
def cantools(s):
    s.t(14, 62, "Clear error for a mistyped CAN signal value", 15, b=True)
    s.t(14, 90, "encode(Enable='Enabeld')", 15, "muted", mono=True)
    s.r(14, 104, 392, 48, "none", "up")
    s.t(26, 124, "Before", 14, "up", True)
    s.t(26, 143, "KeyError, with no signal name", 15, mono=True)
    s.p([(210, 152), (210, 160)], "muted", 2)
    s.head(210, 170, "d", "muted", 5)
    s.r(14, 172, 392, 66, "sigsoft", "sig")
    s.t(26, 192, "After", 14, "sig", True)
    s.t(26, 211, "EncodeError: Invalid value specified", 15, mono=True)
    s.t(26, 230, 'for signal "Enable": "Enabeld"', 15, mono=True)
    s.t(14, 262, "Fix and a new test, sent to the cantools project.", 15)
    s.foot("Open, waiting for review", "up")


# ---- work, tools, timeline ------------------------------------------------------------
@tile("KPIT: work by layer", "2022\u20132025")
def layers(s):
    rows = [("AOSP middleware", "4\u20135 sequences, C, C++, Java"), ("VHAL", "43 feature sets, from design to test"),
            ("CAN / CAN-FD", "Vector CANoe, my CAPL scripts"), ("ECUs", "about 20 control units")]
    for i, (n, a) in enumerate(rows):
        y = 50 + i * 42
        s.r(14, y, 140, 32, "none" if n == "ECUs" else "sigfill", "frame" if n == "ECUs" else "sig", dash="5 4" if n == "ECUs" else None)
        s.t(84, y + 21, n, 15, b=True, a="middle")
        s.t(166, y + 21, a, 15)
        if i < 3:
            s.p([(84, y + 32), (84, y + 42)], "muted", 2)
    for i in range(43):
        s.r(14 + i % 22 * 17.9, 226 + i // 22 * 18, 12, 12, "sigfill", "sig", 1.2)
    s.foot("1 square = 1 feature set, 20\u201330 properties each")


@tile("KPIT: CAN test campaigns", "CANoe, CAPL")
def campaigns(s):
    ax, aw = 68, 220
    s.t(14, 62, "Months per cycle of up to 14,000 cases", 15, b=True)
    for m in range(5):
        s.p([(ax + aw * m / 4, 72), (ax + aw * m / 4, 132)], "grid")
        s.t(ax + aw * m / 4, 148, str(m), 14, "muted", mono=True, a="middle")
    s.r(ax, 76, aw * 3 / 4, 22, "sig")
    s.r(ax + aw * 3 / 4, 76, aw / 4, 22, "sigfill", "sig", 1.5, "4 3")
    s.r(ax, 106, aw / 4, 22, "sig")
    s.t(14, 92, "Solo", 15)
    s.t(14, 122, "Team", 15)
    s.t(ax + aw + 12, 92, "3\u20134 months", 15)
    s.t(ax + aw / 4 + 10, 122, "about 1 month", 15)
    s.p([(1, 160), (W - 1, 160)], "grid")
    s.t(14, 196, "50\u201380", 28, "sig", True, True)
    s.t(112, 192, "test cases a day, on my own", 15)
    s.p([(1, 212), (W - 1, 212)], "grid")
    s.t(14, 236, "Recurring workflow, 7,000\u20138,000 cases", 15, b=True)
    s.r(14, 247, 392, 16, "off")
    s.r(14, 247, 196, 16, "sig")
    s.foot("Helped automate about half, with AI tools")


@tile("Tools and languages")
def tools(s):
    rows = [("At KPIT", ["C, C++, Java, CAPL", "VHAL, AOSP, CAN / CAN-FD, Vector CANoe"]),
            ("In projects", ["C, Python, MATLAB, Simulink", "Simscape, Arduino, Proteus"]),
            ("I speak", ["English C1, Hindi and Marathi native", "German A2 completed, B1 in progress"])]
    for i, (n, ls) in enumerate(rows):
        y = 64 + i * 88
        if i:
            s.p([(1, y - 26), (W - 1, y - 26)], "grid")
        s.t(14, y, n, 16, "sig", True)
        for j, ln in enumerate(ls):
            s.t(14, y + 23 + j * 21, ln, 16)


@tile("Timeline, to scale", "2018\u20132028")
def timeline(s):
    G = lambda yr, m=0: 14 + (yr - 2018 + m / 12) * 392 / 11            # m = months since 1 January
    for k in range(2018, 2030):
        s.p([(G(k), 37), (G(k), 292)], "grid", 1)
        if k < 2029 and k % 2 == 0:
            s.t(G(k) + 3, 53, str(k), 13, "muted", mono=True)
    bars = [(G(2018), G(2023), "sigfill", "B.E. Electronics and Telecom., Pune", 0),
            (G(2019), G(2023), "sigfill", "ABU Robocon, electronics co-lead", 0),
            (G(2022, 3), G(2025, 1), "sig", "KPIT: intern to software engineer", 1),
            (G(2025, 9), G(2028, 8), "sig", "M.Sc. Embedded Systems, Chemnitz", 1),
            (G(2027), G(2028), "none", "Mandatory internship, within 2027", 1)]
    for i, (a, b, fill, lab, end) in enumerate(bars):
        y = 76 + i * 43
        s.t(b if end else a, y, lab, 15, b=True, a="end" if end else "start", halo=True)
        s.r(a, y + 6, b - a, 13, fill, "up" if fill == "none" else "sig", 1.5, None if fill == "sig" else "4 3")
    s.t(14, 303, "Dashed: only the year is given or planned.", 13.5, "muted", halo=True)


def draw(name, theme):
    fn, title, note, w, h = TILES[name]
    s = Sheet(THEMES[theme])
    s.frame(w, h, title, note)
    fn(s)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" font-family="{SANS}">'
           f'<title>{escape(title)}</title><style>.m{{font-family:{MONO}}}</style>' + "\n".join(s.o) + "</svg>\n")
    (HERE / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for tile_name in TILES:
        for theme_name in THEMES:
            draw(tile_name, theme_name)
