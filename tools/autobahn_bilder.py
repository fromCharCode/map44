"""Zeichnet die Autobahntafeln nach StVO/RWBA 2000 als Vektoren und packt sie in einen Atlas (benutzt von autobahn_schilder.py).

Maße in Metern. Schrift: D-DIN (Datto, SIL Open Font License 1.1, tools/schrift), eine freie Schrift nach DIN 1451. Ihre Normalstärke hat
Strichdicke 0,108 der Versalhöhe, die Mittelschrift der Norm 1/7: Die Striche werden beim Zeichnen um die Differenz verstärkt.
"""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCHRIFT = Path(__file__).resolve().parent / "schrift"
BLAU, WEISS, GELB, SCHWARZ = (7, 67, 147), (222, 224, 221), (236, 180, 12), (17, 17, 18)
ROT, BRAUN, GRUEN, GRAU = (178, 24, 20), (92, 50, 40), (0, 112, 66), (120, 122, 124)
FEIN = 4            # Überabtastung
MITTEL, ENG = "D-DIN.ttf", "D-DINCondensed.ttf"
WEISSE_ZIELE = {"GVZ", "Zollamt", "Dresden-Flughafen", "VW-Manufaktur", "Elbe Park"}      # innerörtliche Ziele: weiß unterlegt


@lru_cache(None)
def _font(datei, px):
    return ImageFont.truetype(str(SCHRIFT / datei), px)


class Tafel:
    def __init__(self, w, h, grund=BLAU, rand=WEISS, form="e", dichte=68):
        self.w, self.h, self.form, self.dichte = w, h, form, dichte
        self.k = dichte * FEIN
        self.b = Image.new("RGB", (round(w * self.k), round(h * self.k)), rand or grund)
        self.d = ImageDraw.Draw(self.b)
        self.rad = min(0.12, 0.09 * min(w, h) + 0.02)
        if rand:
            r = 0.035 if min(w, h) > 1.2 else 0.022
            self.rr(r, r, w - r, h - r, self.rad - r * 0.6, grund)

    def q(self, *v):
        return [a * self.k for a in v]

    def rr(self, x0, y0, x1, y1, r, f, u=None, us=0.0):
        self.d.rounded_rectangle(self.q(x0, y0, x1, y1), r * self.k, f, u, max(1, round(us * self.k)) if u else 0)

    def poly(self, pts, f):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], f)

    def text(self, x, y, s, cap, f=WEISS, anker="l", eng=False, max_w=None):
        """y = Oberkante der Versalien, Rückgabe: Breite"""
        w = breite(s, cap, eng)
        if max_w and w > max_w:
            if not eng:
                return self.text(x, y, s, cap, f, anker, True, max_w)
            y += cap * (1 - max_w / w) / 2
            cap *= max_w / w
            w = max_w
        px = round(cap * self.k / 0.6925)
        fo = _font(ENG if eng else MITTEL, px)
        x0 = x - (w if anker == "r" else w / 2 if anker == "m" else 0)
        self.d.text((x0 * self.k, (y + cap) * self.k), s, f, fo, anchor="ls", stroke_width=0.0165 * cap * self.k, stroke_fill=f)
        return w

    def fertig(self):
        return self.b.resize((round(self.w * self.dichte), round(self.h * self.dichte)), Image.LANCZOS)


def breite(s, cap, eng=False):
    return _font(ENG if eng else MITTEL, 1000).getlength(s) / 692.5 * cap


# --- Bausteine ------------------------------------------------------------------------------------
def nummer(t, x, y, ref, h=0.5, mitte=False):
    """Zeichen 405 (Autobahn: eingezogenes Sechseck, weiß umrandet), 401 (Bundesstraße: gelb) oder Europastraße (grün)"""
    art, zahl = ref.split()[0], ref.split()[-1]
    text = zahl if art in "AB" else (f"E {zahl}" if art == "E" else ref)
    w = max(h * 1.75, breite(text, h * 0.58) + h * 0.75)
    if mitte:
        x -= w / 2
    if art == "A":
        # Seiten zur Mitte hin eingezogen, wie auf dem Zeichen
        def sechs(e, f):
            k = h * 0.10
            t.poly([(x + e, y + e), (x + w - e, y + e), (x + w - e - k, y + h / 2), (x + w - e, y + h - e), (x + e, y + h - e), (x + e + k, y + h / 2)], f)
        t.rr(x, y, x + w, y + h, h * 0.08, WEISS)
        sechs(h * 0.075, BLAU)
        t.text(x + w / 2, y + h * 0.21, text, h * 0.58, WEISS, "m")
    else:
        g, v = (GRUEN, WEISS) if art == "E" else (GELB, SCHWARZ)
        t.rr(x, y, x + w, y + h, h * 0.14, v)
        e = h * 0.06
        if art != "E":
            t.rr(x - e * 0.6, y - e * 0.6, x + w + e * 0.6, y + h + e * 0.6, h * 0.16, g)
            t.rr(x, y, x + w, y + h, h * 0.14, v)
        t.rr(x + e, y + e, x + w - e, y + h - e, h * 0.10, g)
        t.text(x + w / 2, y + h * 0.21, text, h * 0.58, v, "m")
    return w


def flugzeug(t, x, y, h):
    t.rr(x, y, x + h, y + h, 0.02, WEISS)
    m = x + h / 2
    P = [(0, .10), (.045, .16), (.05, .38), (.40, .60), (.40, .68), (.05, .57), (.04, .78), (.14, .86), (.14, .91), (0, .87)]
    t.poly([(m + a * h, y + b * h) for a, b in P] + [(m - a * h, y + b * h) for a, b in reversed(P)], SCHWARZ)
    return h


def kuerzel(t, x, y, s, h, oval=False):
    w = breite(s, h * 0.52) + h * 0.55
    if oval:
        t.d.ellipse(t.q(x, y, x + w, y + h), WEISS)
    else:
        t.rr(x, y, x + w, y + h, 0.03, WEISS)
        t.rr(x + .03, y + .03, x + w - .03, y + h - .03, 0.02, WEISS, SCHWARZ, 0.02)
    t.text(x + w / 2, y + h * 0.24, s, h * 0.52, SCHWARZ, "m")
    return w


def symbol(t, x, y, art, h):
    """Weiße Felder mit schwarzem Sinnbild für Rastanlagen"""
    t.rr(x, y, x + h, y + h, 0.04, WEISS)
    p = lambda pts, f=SCHWARZ: t.poly([(x + a * h, y + b * h) for a, b in pts], f)
    if art == "tank":
        p([(.24, .18), (.58, .18), (.58, .86), (.24, .86)])
        p([(.30, .26), (.52, .26), (.52, .44), (.30, .44)], WEISS)
        p([(.18, .84), (.64, .84), (.64, .90), (.18, .90)])
        p([(.58, .50), (.66, .50), (.66, .72), (.72, .72), (.72, .38), (.63, .28), (.67, .24), (.78, .35), (.78, .78), (.60, .78), (.60, .56), (.58, .56)])
    elif art == "essen":
        p([(.26, .14), (.31, .14), (.31, .40), (.345, .40), (.345, .14), (.385, .14), (.385, .40), (.42, .40), (.42, .14), (.47, .14), (.47, .46), (.405, .54), (.405, .88), (.325, .88), (.325, .54), (.26, .46)])
        p([(.60, .14), (.70, .22), (.72, .50), (.67, .54), (.67, .88), (.59, .88)])
    elif art == "bett":
        p([(.12, .30), (.18, .30), (.18, .58), (.88, .58), (.88, .80), (.82, .80), (.82, .70), (.18, .70), (.18, .80), (.12, .80)])
        p([(.36, .42), (.80, .44), (.88, .50), (.88, .56), (.36, .56)])
        t.d.ellipse([(x + .20 * h) * t.k, (y + .40 * h) * t.k, (x + .34 * h) * t.k, (y + .55 * h) * t.k], SCHWARZ)
    elif art == "wc":
        t.text(x + h / 2, y + h * .32, "WC", h * .36, SCHWARZ, "m")
    elif art == "p":
        t.rr(x, y, x + h, y + h, 0.04, WEISS)
        t.rr(x + .03, y + .03, x + h - .03, y + h - .03, 0.03, BLAU)
        t.text(x + h / 2, y + h * .20, "P", h * .60, WEISS, "m")
    return h


def pfeil(t, x0, y0, x1, y1, b=0.13, kopf=0.42):
    """Pfeil mit gerader Spitze von (x0, y0) nach (x1, y1)"""
    l = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / l, (y1 - y0) / l
    nx, ny = -uy, ux
    k = kopf * 0.95
    m = l - k
    t.poly([(x0 + ux * a + nx * c, y0 + uy * a + ny * c) for a, c in
            [(0, b / 2), (m, b / 2), (m - 0.02, kopf / 2), (l, 0), (m - 0.02, -kopf / 2), (m, -b / 2), (0, -b / 2)]], WEISS)


def abzweig(t, x, y0, y1, b=0.13, r=0.62):
    """Durchgehender Pfeil mit Abzweig nach rechts oben (449); y0 Fuß, y1 Spitze"""
    pfeil(t, x, y0, x, y1, b)
    # Bogen, dann gerades Stück unter 40° zur Waagerechten
    pts, n = [], 12
    fuss = y0 - 0.02
    for i in range(n + 1):
        w = math.radians(50 * i / n)
        pts.append((x + r * (1 - math.cos(w)), fuss - 0.10 - r * math.sin(w), w))
    ex, ey, w = pts[-1]
    li = [(px - b / 2 * math.cos(a), py - b / 2 * math.sin(a)) for px, py, a in pts]
    re = [(px + b / 2 * math.cos(a), py + b / 2 * math.sin(a)) for px, py, a in pts]
    t.poly(li + re[::-1], WEISS)
    pfeil(t, ex - 0.05 * math.sin(w), ey + 0.05 * math.cos(w), ex + 0.55 * math.sin(w), ey - 0.55 * math.cos(w), b)
    return ex + 0.55 * math.sin(w) - x


def zeile_b(z, cap, sym):
    s = sym.get(z)
    if z == "P+R":
        return cap * 2.6
    return breite(z, cap) + (0.14 + cap * 1.45 if s == "flug" else 0.14 + cap * 2.1 if s == "CZ" else 0) + (0.2 if z in WEISSE_ZIELE else 0)


def zeile(t, x, y, z, cap, sym, anker="l", max_w=None):
    """Zielzeile, dahinter Flugzeug oder CZ-Oval; innerörtliche Ziele schwarz auf weißem Feld"""
    w = zeile_b(z, cap, sym)
    if anker == "m":
        x -= w / 2
    if z == "P+R":
        kuerzel(t, x, y - cap * 0.2, "P+R", cap * 1.4)
        return
    s = sym.get(z)
    if z in WEISSE_ZIELE:
        t.rr(x, y - cap * 0.30, x + breite(z, cap) + 0.2, y + cap * 1.30, 0.05, WEISS)
        t.text(x + 0.1, y, z, cap, SCHWARZ)
        x += 0.2
    else:
        t.text(x, y, z, cap)
    x += breite(z, cap) + 0.14
    if s == "flug":
        flugzeug(t, x, y - cap * 0.22, cap * 1.45)
    elif s == "CZ":
        kuerzel(t, x, y - cap * 0.18, "CZ", cap * 1.36, True)


def ring(t, mx, my, nr, d):
    """Zeichen 406: Nummer im Ring, bei drei Zeichen als Langrund"""
    w = d if len(nr) < 3 else d * 1.38
    s = d * 0.065
    t.rr(mx - w / 2, my - d / 2, mx + w / 2, my + d / 2, d / 2, WEISS)
    t.rr(mx - w / 2 + s, my - d / 2 + s, mx + w / 2 - s, my + d / 2 - s, d / 2 - s, BLAU)
    cap = d * 0.52
    t.text(mx, my - cap / 2, nr, cap, WEISS, "m", max_w=w - 4.2 * s)


def s_ausfahrt(t, x, y, h, dreieck=False):
    """Sinnbild Ausfahrt bzw. Dreieck: Fahrbahn in Fluchtsicht mit abzweigendem Pfeil"""
    p = lambda pts: t.poly([(x + a * h, y + b * h) for a, b in pts], WEISS)
    if dreieck:
        p([(.02, 1), (.28, 1), (.36, .62), (.40, 0), (.24, 0), (.18, .55)])
        p([(.40, 1), (.66, 1), (.60, .74), (.98, .34), (1.08, .44), (1.16, .06), (.78, .14), (.88, .24), (.50, .62), (.52, 0), (.42, 0)])
    else:
        p([(0, 1), (.30, 1), (.40, 0), (.24, 0)])
        p([(.42, 1), (.76, 1), (.72, .72), (1.04, .30), (1.15, .39), (1.24, 0), (.86, .10), (.96, .21), (.64, .58), (.60, 0), (.48, 0)])
    return h * 1.22


def teile(name):
    if name.startswith("Dreieck "):
        return ["Dreieck", name[8:]]
    if name.startswith("Rasthof "):
        return ["Rasthof", name[8:]]
    if "-" in name:
        a, b = name.split("-", 1)
        return [a + "-", b]
    return [name]


# --- Tafeln ---------------------------------------------------------------------------------------
def t448(nr, name, dist, cap=0.35):
    zs = teile(name)
    dreieck = name.startswith("Dreieck")
    kopf = 0.92
    kw = kopf * 1.22 + 0.45 + (kopf if len(nr) < 3 else kopf * 1.38)
    w = max(max(breite(z, cap) for z in zs), kw, breite(dist, cap)) + 0.9
    h = 0.32 + kopf + 0.28 + (len(zs) + 1) * cap * 1.62 + 0.10
    t = Tafel(w, h)
    x = w / 2 - kw / 2
    s_ausfahrt(t, x, 0.32, kopf, dreieck)
    ring(t, x + kw - (kopf if len(nr) < 3 else kopf * 1.38) / 2, 0.32 + kopf / 2, nr, kopf)
    y = 0.32 + kopf + 0.30
    for z in zs + [dist]:
        t.text(w / 2, y, z, cap, WEISS, "m")
        y += cap * 1.62
    return t


def t449(ref, gerade, zref, ziele, dist, sym, cap=0.35):
    """Vorwegweiser neben der Fahrbahn: durchgehender Pfeil, oben die Fortsetzung, unten die Ausfahrt"""
    zp = cap * 1.62
    bw = max(max(zeile_b(z, cap, sym) for z in gerade + ziele), 0.45 + (1.3 if zref else 0) + breite(dist, cap))
    w = 0.45 + 0.35 + 1.05 + bw + 0.42
    oben = 0.34 + len(gerade) * zp
    h = oben + 0.42 + len(ziele) * zp + 0.12 + 0.62 + 0.22
    t = Tafel(w, h)
    nw = nummer(t, 0.32, 0.30, ref, 0.50)
    ax, tx = 0.32 + nw / 2, 0.32 + max(nw, 0.9) + 0.38
    w2 = tx + bw + 0.4
    if abs(w2 - w) > 0.02:
        t = Tafel(w2, h)
        nummer(t, 0.32, 0.30, ref, 0.50)
    y = 0.36
    for z in gerade:
        zeile(t, tx, y, z, cap, sym)
        y += zp
    y += 0.42
    for z in ziele:
        zeile(t, tx, y, z, cap, sym)
        y += zp
    y += 0.10
    x = tx + 0.45
    if zref:
        x += nummer(t, x, y, zref, 0.50) + 0.3
    t.text(x, y + 0.08, dist, cap)
    abzweig(t, ax, h - 0.32, 0.98, r=0.55)
    return t


def t449o(n, ref, gerade, zref, ziele, dist, sym, cap=0.35):
    """Vorwegweiser über der Fahrbahn (n durchgehende Fahrstreifen), nach den Tafeln der A 4 in Dresden"""
    zp = cap * 1.62
    bl = max(max(zeile_b(z, cap, sym) for z in gerade), 3.9 if n >= 3 else 2.6)
    br = max(max(zeile_b(z, cap, sym) for z in ziele), breite(dist, cap) + (1.4 if zref else 0))
    zl = max(len(gerade) + 1, len(ziele) + 1)
    h = max(0.34 + zl * zp + 0.42, 2.75)
    xl, xm = 0.48, 0.48 + 0.45 + bl + 0.55
    w = xm + 1.05 + br + 0.36
    t = Tafel(w, h)
    pfeil(t, xl, h - 0.30, xl, 0.34)
    abzweig(t, xm, h - 0.30, 0.34)
    y = 0.38
    for z in gerade:
        zeile(t, (xl + xm) / 2, y, z, cap, sym, "m")
        y += zp
    m, yu = (xl + xm) / 2, h - 0.30 - 0.50
    if n >= 3:
        nummer(t, m - 1.25, yu, ref, 0.50, True)
        nummer(t, m + 1.25, yu, ref, 0.50, True)
        pfeil(t, m, yu + 0.50, m, yu - 0.02, 0.15, 0.40)
    else:
        nummer(t, m, yu, ref, 0.50, True)
    y = 0.38
    for z in ziele:
        zeile(t, xm + 1.05, y, z, cap, sym)
        y += zp
    x = xm + 1.05
    if zref:
        x += nummer(t, x, yu, zref, 0.50) + 0.3
    t.text(x, yu + 0.08, dist, cap)
    return t


def t332(zref, ziele, sym, cap=0.35, mittig=False):
    """Ausfahrttafel: Ziele, darunter Nummer und Pfeil schräg rechts; mittig = Pfeil in Tafelmitte, damit er über dem Fahrstreifen steht"""
    zp = cap * 1.62
    bw = max(max(zeile_b(z, cap, sym) for z in ziele), 2.2)
    w, h = bw + 0.84, 0.36 + len(ziele) * zp + 0.98
    if mittig and zref:
        w = max(w, 3.9)
    t = Tafel(w, h)
    y = 0.36
    for z in ziele:
        zeile(t, 0.42, y, z, cap, sym)
        y += zp
    if zref:
        nummer(t, 0.42, h - 0.30 - 0.52, zref, 0.52)
    x = w / 2 - 0.36 if mittig else w - 1.25 if zref else w / 2 - 0.4
    pfeil(t, x, h - 0.28, x + 0.72, h - 1.00, 0.15, 0.44)
    return t


def t332o(ref, ziele, sym, schraeg, n=2, spur=3.75, cap=0.35):
    """Überkopftafel an der Trennung zweier Autobahnen: Ziele, unten je Fahrstreifen ein Pfeil im Abstand der Streifen, dazwischen die Nummer"""
    zp = cap * 1.62
    w = max(max(zeile_b(z, cap, sym) for z in ziele) + 0.8, 3.6, (n - 1) * spur + 1.3)
    h = 0.36 + max(len(ziele), 3) * zp + 0.92
    t = Tafel(w, h)
    y = 0.36
    for z in ziele:
        zeile(t, w / 2, y, z, cap, sym, "m")
        y += zp
    yu = h - 0.30 - 0.52
    pf = [w / 2 + (i - (n - 1) / 2) * spur for i in range(n)]
    for x in [(p + q) / 2 for p, q in zip(pf, pf[1:])] or [w / 2 - 1.2]:
        nummer(t, x, yu, ref, 0.52, True)
    for x in pf:
        if schraeg:
            pfeil(t, x - 0.30, yu + 0.54, x + 0.30, yu - 0.06, 0.15, 0.42)
        else:
            pfeil(t, x, yu + 0.54, x, yu - 0.08, 0.15, 0.42)
    return t


def t453(refs, ziele, andere, cap=0.35):
    """Entfernungstafel: fernstes Ziel oben, unter dem Strich die abzweigende Autobahn"""
    zp = cap * 1.62
    kmb = breite("km", cap * 0.72)
    alle = ziele + [(z, d) for _r, z, d in andere]
    zahl = max(breite(str(d), cap) for _z, d in alle)
    bw = max([breite(z, cap) for z, _d in ziele] + [breite(z, cap) + 1.25 for _r, z, _d in andere])
    w = 0.42 + bw + 0.55 + zahl + 0.10 + kmb + 0.42
    h = 0.30 + 0.50 + 0.26 + len(ziele) * zp + (0.22 + len(andere) * zp if andere else 0) + 0.12
    t = Tafel(w, h)
    x = w / 2 - 0.65 * (len(refs) - 1)
    for r in refs:
        nummer(t, x, 0.28, r, 0.50, True)
        x += 1.3
    y = 0.28 + 0.50 + 0.28

    def reihe(y, x, z, d):
        t.text(x, y, z, cap)
        t.text(w - 0.42 - kmb - 0.10, y, str(d), cap, WEISS, "r")
        t.text(w - 0.42, y + cap * 0.28, "km", cap * 0.72, WEISS, "r")
    for z, d in ziele:
        reihe(y, 0.42, z, d)
        y += zp
    if andere:
        t.poly([(0.36, y - 0.03), (w - 0.36, y - 0.03), (w - 0.36, y + 0.02), (0.36, y + 0.02)], WEISS)
        y += 0.20
        for r, z, d in andere:
            nummer(t, 0.42, y - 0.06, r, 0.47)
            reihe(y, 0.42 + 1.25, z, d)
            y += zp
    return t


def bake(n, nr=""):
    """Zeichen 450-50/51/52: 0,65 × 1,50 m, weiße Streifen unter 30°, 0,12 m breit"""
    t = Tafel(0.65, 1.5, dichte=128)
    s, st, r = math.tan(math.radians(30)), 0.12 / math.cos(math.radians(30)), 0.022
    for i in range(n):
        y = (1.165 if n == 1 else 1.40) - i * 2 * st
        t.poly([(r, y), (.65 - r, y - s * (.65 - 2 * r)), (.65 - r, y - s * (.65 - 2 * r) - st), (r, y - st)], WEISS)
    t.text(.325, .10, f"{n}00", 0.19, WEISS, "m")
    t.text(.325, .335, "m", 0.15, WEISS, "m")
    return t


def ausfahrt():
    """Zeichen 333: Pfeilschild 2,0 × 0,5 m"""
    t = Tafel(2.0, 0.5, WEISS, None, "p", 128)
    r = 0.028
    t.poly([(r, r), (1.60, r), (2.0 - r * 1.6, .25), (1.60, .5 - r), (r, .5 - r)], BLAU)
    t.text(0.80, 0.135, "Ausfahrt", 0.23, WEISS, "m")
    return t


def kilometer(ref, km):
    """Kilometertafel (alle 500 m, blau mit weißer Zahl)"""
    t = Tafel(0.86, 0.62, dichte=112)
    t.text(.43, .075, ref, 0.13, WEISS, "m")
    t.text(.43, .285, f"{km:.1f}".replace(".", ","), 0.24, WEISS, "m", max_w=0.76)
    return t


def kreis(t, m, r, f):
    t.d.ellipse(t.q(m - r, m - r, m + r, m + r), f)


def tempo(v):
    """Zeichen 274 bzw. 282 als Ronde"""
    t = Tafel(1.0, 1.0, WEISS, None, "r", 128)
    if v:
        kreis(t, .5, .492, ROT)
        kreis(t, .5, .385, WEISS)
        t.text(.5, .5 - .19 if v < 100 else .5 - .165, str(v), .38 if v < 100 else .33, SCHWARZ, "m", eng=v >= 100, max_w=.66)
    else:
        for i in range(5):
            o = -0.10 + i * 0.05
            t.poly([(.10 + o, .90 + o), (.90 + o, .10 + o), (.917 + o, .127 + o), (.127 + o, .917 + o)], (70, 70, 72))
        maske = Image.new("L", t.b.size, 0)
        ImageDraw.Draw(maske).ellipse(t.q(.03, .03, .97, .97), 255)
        t.b = Image.composite(t.b, Image.new("RGB", t.b.size, WEISS), maske)
        t.d = ImageDraw.Draw(t.b)
        t.d.ellipse(t.q(.008, .008, .992, .992), None, (70, 70, 72), max(1, round(.012 * t.k)))
    return t


def autobahn(ende):
    """Zeichen 330.1 / 330.2"""
    t = Tafel(0.9, 0.9, dichte=128)
    p = lambda pts, f=WEISS: t.poly([(a * .9, b * .9) for a, b in pts], f)
    p([(.16, .88), (.43, .88), (.455, .47), (.31, .47)])
    p([(.57, .88), (.84, .88), (.69, .47), (.545, .47)])
    p([(.36, .36), (.465, .36), (.475, .10), (.43, .10)])
    p([(.535, .36), (.64, .36), (.57, .10), (.525, .10)])
    p([(.10, .385), (.90, .385), (.90, .425), (.10, .425)])
    p([(.19, .425), (.265, .425), (.265, .47), (.19, .47)])
    p([(.735, .425), (.81, .425), (.81, .47), (.735, .47)])
    if ende:
        p([(.03, .90), (.90, .03), (.97, .10), (.10, .97)], ROT)
    return t


def tunnel(name, laenge):
    """Zeichen 327 mit Namen und Länge"""
    t = Tafel(1.9, 2.7)
    t.rr(.35, .28, 1.55, 1.42, .02, WEISS)
    t.d.pieslice(t.q(.47, .45, 1.43, 1.41), 180, 360, SCHWARZ)
    t.poly([(.47, .92), (1.43, .92), (1.43, 1.26), (.47, 1.26)], SCHWARZ)
    t.d.pieslice(t.q(.52, .50, 1.38, 1.36), 180, 360, WEISS)
    t.poly([(.52, .92), (1.38, .92), (1.38, 1.23), (.52, 1.23)], WEISS)
    t.d.pieslice(t.q(.57, .55, 1.33, 1.31), 180, 360, SCHWARZ)
    t.poly([(.57, .92), (1.33, .92), (1.33, 1.26), (.57, 1.26)], SCHWARZ)
    zs = name.split(" ", 1) if len(name) < 24 else [name.split(" ", 1)[0], name.split(" ", 1)[1]]
    for i, z in enumerate(zs):
        t.text(.95, 1.58 + i * .30, z, .20, WEISS, "m", max_w=1.72)
    pfeil(t, .24, 2.56, .24, 2.20, .05, .17)
    pfeil(t, 1.66, 2.56, 1.66, 2.20, .05, .17)
    t.text(.95, 2.26, laenge, .25, WEISS, "m", max_w=1.15)
    return t


def rast(name, symbole, dist, cap=0.35):
    """Hinweis auf Rastanlage oder Parkplatz: mit Entfernung (Ankündigung) oder Pfeil (an der Ausfahrt)"""
    zs = teile(name)
    sh = 0.80
    w = max(max(breite(z, cap) for z in zs), len(symbole) * (sh + .14), 2.4) + 0.84
    h = 0.32 + len(zs) * cap * 1.62 + sh + 0.22 + 0.82
    t = Tafel(w, h)
    y = 0.34
    for z in zs:
        t.text(w / 2, y, z, cap, WEISS, "m")
        y += cap * 1.62
    x = w / 2 - (len(symbole) * (sh + .14) - .14) / 2
    for s in symbole:
        symbol(t, x, y, s, sh)
        x += sh + .14
    if dist:
        t.text(w / 2, h - 0.62, dist, cap, WEISS, "m")
    else:
        pfeil(t, w / 2 - 0.30, h - 0.22, w / 2 + 0.34, h - 0.82, 0.14, 0.40)
    return t


def tourist(name, bild):
    """Zeichen 386.3: braune Unterrichtungstafel 3,6 × 2,4 m mit vereinfachtem Sinnbild"""
    t = Tafel(3.6, 2.4, BRAUN)
    p = lambda pts, f=WEISS: t.poly(pts, f)
    e = lambda x0, y0, x1, y1, f=WEISS: t.d.ellipse(t.q(x0, y0, x1, y1), f)
    B = BRAUN
    p([(.35, 1.62), (3.25, 1.62), (3.25, 1.67), (.35, 1.67)])
    if bild == "bahn":
        p([(.75, 1.25), (.75, .78), (1.25, .78), (1.25, .62), (1.95, .62), (1.95, 1.25)])
        p([(.62, .60), (1.30, .60), (1.30, .68), (.62, .68)])
        p([(1.55, .62), (1.55, .36), (1.50, .30), (1.76, .30), (1.71, .36), (1.71, .62)])
        p([(1.95, 1.25), (2.12, 1.45), (.70, 1.45), (.70, 1.25)])
        for x in (.82, 1.22, 1.62):
            e(x, 1.20, x + .36, 1.56)
            e(x + .10, 1.30, x + .26, 1.46, B)
        p([(2.25, .72), (3.10, .72), (3.10, 1.38), (2.25, 1.38)])
        for x in (2.33, 2.60, 2.87):
            p([(x, .82), (x + .17, .82), (x + .17, 1.04), (x, 1.04)], B)
        for x in (2.32, 2.80):
            e(x, 1.32, x + .24, 1.56)
        for i, (x, r) in enumerate(((1.85, .10), (2.10, .13), (2.42, .15))):
            e(x - r, .34 - i * .02 - r, x + r, .34 - i * .02 + r)
    elif bild == "stadt":                                    # Kuppel, Türme, Fluss
        e(1.42, .52, 2.18, 1.30)
        p([(1.42, .92), (2.18, .92), (2.24, 1.45), (1.36, 1.45)])
        p([(1.72, .55), (1.72, .36), (1.80, .24), (1.88, .36), (1.88, .55)])
        for x in (1.30, 2.18):
            p([(x, 1.45), (x, .80), (x + .06, .66), (x + .12, .80), (x + .12, 1.45)])
        p([(.62, 1.45), (.62, .70), (.70, .30), (.78, .70), (.78, 1.45)])
        p([(.78, 1.45), (.78, 1.05), (1.26, 1.05), (1.26, 1.45)])
        p([(2.55, 1.45), (2.55, .62), (2.66, .34), (2.77, .62), (2.77, 1.45)])
        p([(2.77, 1.45), (2.77, 1.02), (3.05, .90), (3.12, 1.02), (3.12, 1.45)])
        for x in (.88, 1.06, 1.56, 1.76, 1.96, 2.86, 2.98):
            p([(x, 1.14), (x + .08, 1.14), (x + .08, 1.32), (x, 1.32)], B)
    elif bild == "schloss":
        p([(.95, 1.45), (.95, .85), (2.65, .85), (2.65, 1.45)])
        p([(.95, .85), (1.10, .62), (2.50, .62), (2.65, .85)])
        for x in (.72, 2.52):
            p([(x, 1.45), (x, .72), (x + .36, .72), (x + .36, 1.45)])
            e(x, .52, x + .36, .92)
            p([(x + .14, .55), (x + .18, .26), (x + .22, .55)])
        for x in (1.22, 1.50, 1.98, 2.26):
            p([(x, .96), (x + .12, .96), (x + .12, 1.18), (x, 1.18)], B)
        p([(1.72, 1.45), (1.72, 1.12), (1.80, 1.04), (1.88, 1.12), (1.88, 1.45)], B)
    elif bild == "museum":
        p([(.85, .78), (1.80, .34), (2.75, .78)])
        p([(.92, .82), (2.68, .82), (2.68, .92), (.92, .92)])
        for x in (1.02, 1.34, 1.66, 1.98, 2.30):
            p([(x, .94), (x + .20, .94), (x + .20, 1.36), (x, 1.36)])
        p([(.85, 1.38), (2.75, 1.38), (2.75, 1.46), (.85, 1.46)])
    elif bild == "bier":
        p([(1.30, .62), (2.00, .62), (2.00, 1.45), (1.30, 1.45)])
        for x in (1.38, 1.60, 1.80):
            e(x - .14, .38, x + .22, .72)
        p([(2.00, .76), (2.28, .76), (2.34, .84), (2.34, 1.22), (2.26, 1.30), (2.00, 1.30), (2.00, 1.20), (2.20, 1.20), (2.24, 1.16), (2.24, .90), (2.20, .86), (2.00, .86)])
        for x in (1.42, 1.62, 1.82):
            p([(x, .82), (x + .07, .82), (x + .07, 1.32), (x, 1.32)], B)
    elif bild == "blume":
        for i in range(6):
            a = math.radians(60 * i + 30)
            e(1.80 + .27 * math.cos(a) - .19, .70 + .27 * math.sin(a) - .19, 1.80 + .27 * math.cos(a) + .19, .70 + .27 * math.sin(a) + .19)
        e(1.67, .57, 1.93, .83, B)
        p([(1.77, 1.05), (1.83, 1.05), (1.83, 1.50), (1.77, 1.50)])
        p([(1.83, 1.40), (2.10, 1.16), (2.30, 1.20), (2.10, 1.36)])
    elif bild == "buch":
        p([(.95, .60), (1.76, .72), (1.76, 1.46), (.95, 1.34)])
        p([(2.65, .60), (1.84, .72), (1.84, 1.46), (2.65, 1.34)])
        for y in (.80, .94, 1.08):
            p([(1.08, y), (1.64, y + .08), (1.64, y + .12), (1.08, y + .04)], B)
            p([(2.52, y), (1.96, y + .08), (1.96, y + .12), (2.52, y + .04)], B)
    t.text(1.8, 1.84, name, .27, WEISS, "m", max_w=3.2)
    return t


def led(v):
    """Wechselverkehrszeichen: LED-Matrix auf Schwarz (Punktabstand 25 mm), v = 0 dunkel"""
    t = Tafel(1.5, 1.5, (9, 9, 10), (30, 31, 33), dichte=160)
    if v:
        u = Tafel(1.5, 1.5, (0, 0, 0), None, dichte=160)
        kreis(u, .75, .66, (255, 40, 24))
        kreis(u, .75, .53, (0, 0, 0))
        u.text(.75, .75 - .25, str(v), .50, (255, 236, 205), "m", eng=v >= 100, max_w=.98)
        u.text(.765, .75 - .25, str(v), .50, (255, 236, 205), "m", eng=v >= 100, max_w=.98)
        p = 0.025
        n = int(1.5 / p)
        klein = u.b.resize((n, n), Image.BOX)
        for j in range(n):
            for i in range(n):
                c = klein.getpixel((i, j))
                if max(c) > 70:
                    x, y, r = (i + .5) * p, (j + .5) * p, p * .40
                    t.d.ellipse(t.q(x - r, y - r, x + r, y + r), tuple(min(255, int(q * 1.15)) for q in c))
    return t


def packe(tafeln, breite_px=4096, luft=8):
    """Regalpackung, Ränder um luft Pixel fortgesetzt, damit die Mipstufen nicht ineinanderlaufen"""
    b = sorted(((n, t, t.fertig()) for n, t in tafeln.items()), key=lambda q: (-q[2].height, -q[2].width, q[0]))
    x = y = hoch = 0
    ort = {}
    for n, _t, im in b:
        if x + im.width + 2 * luft > breite_px:
            x, y, hoch = 0, y + hoch, 0
        ort[n] = (x + luft, y + luft)
        x += im.width + 2 * luft
        hoch = max(hoch, im.height + 2 * luft)
    h = (y + hoch + 63) // 64 * 64
    atlas = Image.new("RGB", (breite_px, h), (60, 62, 64))
    lage = {}
    for n, t, im in b:
        px, py = ort[n]
        gross = Image.fromarray(np.pad(np.asarray(im), ((luft, luft), (luft, luft), (0, 0)), mode="edge"))
        atlas.paste(gross, (px - luft, py - luft))
        lage[n] = [px, py, im.width, im.height, round(t.w, 3), round(t.h, 3), t.form]
    return atlas, lage
