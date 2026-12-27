"""Writes assets/dashboard-dark.svg and assets/dashboard-light.svg. Run: python build.py"""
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
W = 1200
LX, LW, RX, RW = 20, 652, 748, 432          # left and right columns
BL, BH = 702, 718                           # x of CAN_L and CAN_H in the gutter


class Sheet:
    def __init__(self, c):
        self.c, self.o, self.checks = c, [], []

    def t(self, x, y, s, size=17, col="text", b=False, mono=False, a="start", mw=None, halo=False):
        """mw = width available for this text."""
        self.checks.append([s, mw])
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

    def dot(self, x, y):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{self.c["wire"]}"/>')

    def panel(self, n, x, y, w, h, title, note=""):
        self.r(x, y, w, h, "panel", "frame")
        self.r(x, y, w, 34, "bar", "frame")
        self.p([(x + 40, y), (x + 40, y + 34)])
        self.t(x + 20, y + 23, str(n), 17, "bus", True, True, "middle")
        share = 0.56 if note else 1
        self.t(x + 52, y + 23, title, 18, "text", True, mw=(w - 64) * share)
        if note:
            self.t(x + w - 14, y + 23, note, 17, "muted", mono=True, a="end", mw=(w - 64) * .5)

    def stub(self, x, y):
        """Two-wire tap to a panel edge. A dot is a joint, a crossing without a dot is not."""
        s = -1 if x < BL else 1
        for wire, yy in ((BL, y - 6), (BH, y + 6)):
            self.p([(wire, yy), (x, yy)], "wire", 2)
            self.dot(wire, yy)
        self.r(x - (0 if s < 0 else 6), y - 13, 6, 26, "wire")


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


def build(name):
    c = THEMES[name]
    s = Sheet(c)
    t, r, p = s.t, s.r, s.p

    # ---- 1 profile -------------------------------------------------------
    y = 20
    s.panel(1, 20, y, 1160, 296, "Profile", "Chemnitz, Germany")
    t(40, y + 87, "Shreyas Gaiki", 46, b=True, mw=640)
    t(40, y + 123, "M.Sc. Embedded Systems, TU Chemnitz", 23, b=True, mw=650)
    t(40, y + 150, "10/2025 to 08/2028 (expected)", 18, "muted", mono=True, mw=640)
    t(40, y + 180, "Before that: automotive software at KPIT Technologies, Pune", 19, mw=650)
    r(748, y + 50, 412, 134, "sigsoft", "sig")
    t(764, y + 76, "Looking for", 18, "sig", True, mw=380)
    t(764, y + 107, "Now", 18, "muted", True, True, mw=60)
    t(824, y + 107, "Werkstudent / HiWi job", 20, b=True, mw=325)
    t(824, y + 131, "embedded or automotive software", 18, mw=325)
    t(764, y + 165, "2027", 18, "muted", True, True, mw=60)
    t(824, y + 165, "Mandatory internship", 20, b=True, mw=325)
    p([(20, y + 200), (1180, y + 200)])
    kpis = [("close to 3 years", "at KPIT Technologies, Pune", "04/2022 to 01/2025"),
            ("43", "VHAL feature sets at KPIT", "20\u201330 properties each"),
            ("up to 14,000", "CAN / CAN-FD test cases", "per migration cycle"),
            ("9.19 / 10", "CGPA, B.E. Electronics", "and Telecommunication")]
    for i, (v, a, b) in enumerate(kpis):
        x = 20 + i * 290
        if i:
            p([(x, y + 200), (x, y + 296)])
        t(x + 20, y + 239, v, 26, "sig", True, True, mw=262)
        t(x + 20, y + 263, a, 17, mw=255)
        t(x + 20, y + 284, b, 17, mw=255)

    # ---- column geometry -------------------------------------------------
    top = 374
    lh = rh = [356, 320, 342, 132]                     # rows line up in both columns
    gap = 20
    ly = [top + sum(lh[:i]) + gap * i for i in range(4)]
    ry = [top + sum(rh[:i]) + gap * i for i in range(4)]
    end = ly[3] + lh[3]
    assert end == ry[3] + rh[3], (end, ry[3] + rh[3])
    tl = end + 58                                      # timeline panel

    # ---- CAN bus: one line, terminated at both ends ---------------------------
    h1, h2 = 335, end + 19
    p([(96, h1), (BH, h1), (BH, h2), (1104, h2)], "wire", 2)
    p([(96, h1 + 20), (BL, h1 + 20), (BL, h2 + 20), (1104, h2 + 20)], "wire", 2)
    for x, yy in ((96, h1), (1104, h2)):
        p([(x, yy - 1.5), (x, yy + 21.5)], "wire", 2)
        r(x - 5, yy + 3, 10, 14, "bg", "wire", 2)
    for i, lab in enumerate(("CAN_H", "CAN_L")):
        r(130, h1 + 20 * i - 9, 68, 18, "bg")
        t(164, h1 + 20 * i + 6, lab, 17, "bus", True, True, "middle", mw=68)
    t(748, h1 + 16, "Panels are drawn as nodes on one CAN bus.", 17, "muted", mw=432)
    for x, y0, yy in ((394, h1, 316), (406, h1 + 20, 316), (944, h2, tl), (956, h2 + 20, tl)):
        p([(x, y0), (x, yy)], "wire", 2)
        s.dot(x, y0)
    r(387, 316, 26, 6, "wire")
    r(937, tl - 6, 26, 6, "wire")
    for i in range(4):
        s.stub(LX + LW, ly[i] + 90 if i < 3 else ly[i] + 60)
        s.stub(RX, ry[i] + (130, 130, 130, 94)[i])

    # ---- 2 KPIT layers -----------------------------------------------------
    y = ly[0]
    s.panel(2, LX, y, LW, lh[0], "KPIT: work by software layer", "Honda, Alpine programmes")
    rows = [("AOSP middleware", 46, 46, "4\u20135 sequences, end to end", "C, C++, Java"),
            ("VHAL", 108, 92, "43 feature sets, 20\u201330 properties each", "Design, development and integration testing"),
            ("CAN / CAN-FD", 216, 46, "Integration testing in Vector CANoe", "with my own CAPL scripts"),
            ("ECUs", 278, 46, "About 20 ECUs", "")]
    for i, (n, dy, hh, a, b) in enumerate(rows):
        yy, mine = y + dy, n != "ECUs"
        r(36, yy, 182, hh, "sigfill" if mine else "none", "sig" if mine else "frame", 1.5, None if mine else "5 4")
        t(127, yy + hh / 2 + 6, n, 18, b=True, a="middle", mw=182)
        if i < 3:
            p([(127, yy + hh + 5), (127, yy + hh + 11)], "muted", 2)
            s.head(127, yy + hh + 1, "u", "muted", 4)
            s.head(127, yy + hh + 15, "d", "muted", 4)
        p([(218, yy + 24), (232, yy + 24)])
        t(240, yy + (20 if b else 30), a, 18, b=True, mw=420)
        if b:
            t(240, yy + 42, b, 17, mw=425)
    for i in range(43):                                    # one square per feature set
        r(241 + i % 22 * 18.5, y + 162 + i // 22 * 19, 13, 13, "sigfill", "sig", 1.2)
    t(36, y + 345, "Dashed: context, simplified", 17, "muted", mw=300)
    t(656, y + 345, "1 square = 1 feature set", 17, "muted", a="end", mw=300)

    # ---- 3 test campaigns ----------------------------------------------------
    y = ry[0]
    s.panel(3, RX, y, RW, rh[0], "CAN test campaigns", "KPIT")
    ax, aw = RX + 80, 224                                  # 0..4 months
    t(RX + 16, y + 60, "Time per migration cycle", 18, b=True, mw=RW - 30)
    for m in range(5):
        p([(ax + aw * m / 4, y + 72), (ax + aw * m / 4, y + 142)], "grid", 1.5)
        t(ax + aw * m / 4, y + 160, str(m), 17, "muted", mono=True, a="middle", mw=40)
    r(ax, y + 78, aw * 3 / 4, 24, "sig")
    r(ax + aw * 3 / 4, y + 78, aw / 4, 24, "sigfill", "sig", 1.5, "4 3")
    r(ax, y + 112, aw / 4, 24, "sig")
    t(RX + 16, y + 96, "Solo", mw=60)
    t(RX + 16, y + 130, "Team", mw=60)
    t(ax + aw / 4 + 12, y + 130, "about 1 month", 17, mw=200)
    t(ax + aw + 12, y + 96, "3\u20134 months", 17, mw=112)
    t(ax + aw + 12, y + 160, "months", 17, "muted", mw=100)
    p([(RX, y + 176), (RX + RW, y + 176)], "grid", 1.5)
    t(RX + 16, y + 232, "50\u201380", 32, "sig", True, True, mw=130)
    t(RX + 150, y + 219, "test cases per day,", 17, mw=265)
    t(RX + 150, y + 241, "individually", 17, mw=265)
    p([(RX, y + 268), (RX + RW, y + 268)], "grid", 1.5)
    t(RX + 16, y + 294, "Recurring workflow, 7,000\u20138,000 cases", 18, b=True, mw=RW - 30)
    r(RX + 16, y + 306, 400, 16, "off")
    r(RX + 16, y + 306, 200, 16, "sig")
    t(RX + 16, y + 344, "Helped automate about half with AI tools", 17, mw=RW - 30)

    # ---- 4 pump hysteresis plot -------------------------------------------
    y = ly[1]
    s.panel(4, LX, y, LW, lh[1], "Battery cooling: pump hysteresis", "battery-thermal-control")
    x0, x1, yt, yb = 112, 652, y + 76, y + 232
    X = lambda k: x0 + (k - 285) / 40 * (x1 - x0)
    Y = lambda f: yb - f / 0.6 * (yb - yt)
    for k in range(285, 326, 5):
        p([(X(k), yt), (X(k), yb)], "grid", 1)
    for f in range(0, 7):
        p([(x0, Y(f / 10)), (x1, Y(f / 10))], "grid", 1)
    for k in (295, 305, 315):
        p([(X(k), yt), (X(k), yb)], "frame", 1.2, "3 4")
    r(x0, yt, x1 - x0, yb - yt, "none", "frame")
    for k in (285, 295, 305, 315, 325):
        p([(X(k), yb), (X(k), yb + 6)])
        t(X(k), yb + 24, str(k), 17, mono=True, a="middle", mw=100)
    for f in (0.05, 0.25, 0.50):
        p([(x0 - 6, Y(f)), (x0, Y(f))])
        t(x0 - 11, Y(f) + 6, f"{f:.2f}", 17, mono=True, a="end", mw=70)
    lo, me, hi, q = Y(.05), Y(.25), Y(.5), 3             # q: offset where both paths share a level
    p([(X(285), lo - q), (X(305), lo - q), (X(305), me - q), (X(315), me - q), (X(315), hi - q), (X(325), hi - q)], "up", 3.5)
    p([(X(325), hi + q), (X(305), hi + q), (X(305), me + q), (X(295), me + q), (X(295), lo + q), (X(285), lo + q)], "sig", 3.5, "9 4")
    s.head(X(305), (lo + me) / 2 - 8, "u", "up")
    s.head(X(315), (me + hi) / 2 - 8, "u", "up")
    s.head(X(305), (me + hi) / 2 + 8, "d", "sig")
    s.head(X(295), (lo + me) / 2 + 8, "d", "sig")
    t(X(300), lo - 14, "LOW", 17, "muted", True, True, "middle", mw=100)
    t(X(310), me + 25, "MED", 17, "muted", True, True, "middle", mw=100)
    t(X(320), hi + 25, "HIGH", 17, "muted", True, True, "middle", mw=100)
    t(34, y + 60, "Flow in kg/s", 17, "muted", mw=130)
    p([(300, y + 54), (336, y + 54)], "up", 3.5)
    t(344, y + 60, "temperature rising", 17, mw=165)
    p([(508, y + 54), (544, y + 54)], "sig", 3.5, "9 4")
    t(552, y + 60, "falling", 17, mw=105)
    t(x1, yb + 47, "Temperature in K", 17, "muted", a="end", mw=200)
    t(34, yb + 47, "Lines offset slightly so both show", 17, "muted", mw=330)
    t(34, y + 306, "Team of three. My part: the control logic. C version: 18 checks pass.", 17, mw=626)

    # ---- 5 state chart -----------------------------------------------------
    y = ry[1]
    s.panel(5, RX, y, RW, rh[1], "Pump state chart", "Simulink, C")
    bx, bw, bh = RX + 116, 200, 44
    ys = [y + 48 + i * 82 for i in range(3)]
    for (nm, fl), yy in zip((("HIGH", "0.50 kg/s"), ("MED", "0.25 kg/s"), ("LOW", "0.05 kg/s")), ys):
        s.o.append(f'<rect x="{bx}" y="{yy}" width="{bw}" height="{bh}" rx="9" fill="{c["bar"]}" stroke="{c["frame"]}" stroke-width="1.5"/>')
        t(bx + 14, yy + 28, nm, 18, b=True, mono=True, mw=60)
        t(bx + bw - 14, yy + 28, fl, 17, mono=True, a="end", mw=112)
    for i, (u, d) in enumerate((("T > 315 K", "T < 305 K"), ("T > 305 K", "T < 295 K"))):
        a, b = ys[i] + bh, ys[i + 1]
        p([(bx + 40, b), (bx + 40, a + 9)], "up", 3)
        s.head(bx + 40, a + 1, "u", "up")
        p([(bx + bw - 40, a), (bx + bw - 40, b - 9)], "sig", 3)
        s.head(bx + bw - 40, b - 1, "d", "sig")
        t(bx + 26, (a + b) / 2 + 6, u, 17, "up", True, True, "end", mw=122)
        t(bx + bw - 26, (a + b) / 2 + 6, d, 17, "sig", True, True, mw=122)
    t(RX + 16, y + 294, "Hysteresis: 10 K between up and down limits.", 17, "muted", mw=RW - 30)

    # ---- 6 software projects ---------------------------------------------------
    y = ly[2]
    s.panel(6, LX, y, LW, lh[2], "Software projects")
    y += 8
    t(36, y + 62, "job-radar", 19, b=True, mono=True, mw=160)
    t(656, y + 62, "Python. 25 tests pass.", 17, a="end", mw=300)
    x = 36
    boxes = [("Collect", 92), ("De-duplicate", 130), ("Check", 84), ("Score 0\u2013100", 130), ("Excel", 80)]
    for i, (n, w) in enumerate(boxes):
        r(x, y + 76, w, 40, "sigfill", "sig")
        t(x + w / 2, y + 102, n, 17, a="middle", mw=w)
        if i < 4:
            p([(x + w, y + 96), (x + w + 18, y + 96)], "muted", 2)
            s.head(x + w + 26, y + 96, "r", "muted", 5)
        x += w + 26
    y += 12
    p([(20, y + 136), (672, y + 136)], "grid", 1.5)
    y += 4
    t(36, y + 164, "seven-segment-display", 19, b=True, mono=True, mw=300)
    t(656, y + 164, "C, Arduino. 21 checks pass.", 17, a="end", mw=300)
    for i, byte in enumerate((0x01, 0x30, 0x6D | 0x80, 0x5B)):        # "-12.5", as in the repo's tests
        dx = 52 + i * 78
        seg7(s, dx, y + 186, 32, 64, byte)
        t(dx + 18, y + 286, f"0x{byte:02X}", 17, "muted", mono=True, a="middle", mw=78)
    t(356, y + 200, "Text to MAX7219 segment patterns", 17, mw=316)
    t(356, y + 226, "Example: \u221212.5 and its four bytes", 17, mw=290)
    t(356, y + 252, "Bits: DP A B C D E F G", 17, mw=290)
    t(356, y + 286, "Not tested on hardware", 17, "up", mw=290)

    # ---- 7 earlier projects ------------------------------------------------------
    y = ry[2]
    s.panel(7, RX, y, RW, rh[2], "Earlier hardware and team projects")
    items = [("Lactometer and weight display", ["Proteus schematics, Arduino C firmware.", "+25% measurement accuracy.", "Industry-sponsored."]),
             ("ABU Robocon, Team CiPHER", ["Electronics co-lead 2019\u20132022. YOLO/OpenCV.", "3\u00d7 national qualifier, Top 10."]),
             ("Smart Helmet", ["Integration lead. Arduino, GPS, GSM."]),
             ("NaviAR", ["Research and logic design.", "Unity, ARCore, QR codes."])]
    yy = y + 60
    for i, (n, ls) in enumerate(items):
        t(RX + 16, yy, n, 18, b=True, mw=RW - 30)
        for ln in ls:
            yy += 22
            t(RX + 16, yy, ln, 17, mw=RW - 24)
        if i < 3:
            p([(RX, yy + 10), (RX + RW, yy + 10)], "grid", 1.5)
        yy += 31

    # ---- 8 tools, 9 languages -----------------------------------------------------
    y = ly[3]
    s.panel(8, LX, y, LW, lh[3], "Tools and where I used them")
    t(36, y + 62, "KPIT", 18, "sig", True, mw=100)
    t(140, y + 62, "C, C++, Java, CAPL, VHAL, AOSP,", mw=520)
    t(140, y + 84, "CAN / CAN-FD, Vector CANoe", mw=520)
    p([(20, y + 96), (672, y + 96)], "grid", 1.5)
    t(36, y + 120, "Projects", 18, "sig", True, mw=100)
    t(140, y + 120, "C, Python, MATLAB, Simulink, Simscape, Arduino, Proteus", mw=525)
    y = ry[3]
    s.panel(9, RX, y, RW, rh[3], "Languages")
    for i, (a, b) in enumerate((("English", "C1"), ("German", "A2 completed, B1 in progress"), ("Hindi, Marathi", "native"))):
        t(RX + 16, y + 57 + i * 22, a, b=True, mw=146)
        t(RX + 164, y + 57 + i * 22, b, mw=262)

    # ---- 10 timeline -----------------------------------------------------------------
    y, th = tl, 262
    s.panel(10, 20, y, 1160, th, "Timeline, to scale", "2018\u20132028")
    a0, sc = 44, 1112 / 11
    G = lambda yr, m=0: a0 + (yr - 2018 + m / 12) * sc          # m = months since 1 January
    for k in range(2018, 2030):
        p([(G(k), y + 34), (G(k), y + 236)], "grid", 1.5)
        if k < 2029:
            t(G(k) + sc / 2, y + 55, str(k), 17, "muted", mono=True, a="middle", mw=sc)

    def years(first, last, yy, h):                              # only years known: first and last year pale
        r(G(first), yy, G(last + 1) - G(first), h, "sigsoft", "sig", 1.5, "4 3")
        r(G(first + 1), yy, G(last) - G(first + 1), h, "sigfill")
    years(2018, 2022, y + 66, 50)
    t(G(2018) + 10, y + 87, "B.E. Electronics and Telecommunication, Pune", 17, b=True, mw=490)
    t(G(2018) + 10, y + 108, "Honours in IoT, CGPA 9.19/10", 17, mw=490)
    r(G(2025, 9), y + 66, G(2028, 8) - G(2025, 9), 50, "sigfill", "sig")
    t(G(2025, 9) + 10, y + 87, "M.Sc. Embedded Systems", 17, b=True, mw=280)
    t(G(2025, 9) + 10, y + 108, "10/2025\u201308/2028 (expected)", 17, mw=280)
    k = [G(2022, 3), G(2022, 8.5), G(2023, 8.5), G(2025, 1)]
    for i, lab in enumerate(("Intern, 04/2022\u201309/2022", "Software Engineer Trainee, 09/2022\u201309/2023",
                             "Software Engineer, 09/2023\u201301/2025")):
        yy = y + 124 + i * 27
        r(k[i], yy, k[i + 1] - k[i], 20, "sig")
        t(k[i + 1] + 10, yy + 16, lab, 17, mw=(G(2029) - k[i + 1] - 10), halo=True)
    t(k[0] - 12, y + 140, "KPIT Technologies, Pune", 17, b=True, a="end", mw=400, halo=True)
    t(k[0] - 12, y + 167, "close to three years", 17, a="end", mw=400, halo=True)
    years(2019, 2022, y + 207, 26)
    t(G(2019) + 10, y + 226, "ABU Robocon, electronics co-lead", 17, mw=390)
    r(G(2027), y + 207, sc, 26, "none", "up", 2, "5 4")
    t(G(2027) - 10, y + 226, "Mandatory internship, within 2027", 17, a="end", mw=330, halo=True)
    t(34, y + 254, "Pale ends: only the year is given, not the month.", 17, "muted", mw=700)

    H = tl + th + 20
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="Shreyas Gaiki, M.Sc. Embedded Systems at TU Chemnitz: profile dashboard" font-family="{SANS}">'
           f'<style>.m{{font-family:{MONO}}}</style><rect width="{W}" height="{H}" fill="{c["bg"]}"/>'
           f'<title>Shreyas Gaiki: engineering profile</title><desc>M.Sc. Embedded Systems student at TU Chemnitz, before that close to three years at KPIT. Panels: work by software layer, CAN test campaigns, battery pump control, projects, tools, languages and a timeline from 2018 to 2028. The main facts are in the text below the image.</desc>'
           + "\n".join(s.o) + "</svg>")
    (HERE / f"dashboard-{name}.svg").write_text(svg, encoding="utf-8")
    return s.checks


if __name__ == "__main__":
    for theme in THEMES:
        build(theme)
