"""Bildhauerarbeiten der Exedra an der Semperoper: Pantherquadriga (Johannes Schilling, Bronze) mit Dionysos und Ariadne, der Tambour mit Masken
und Rebgirlanden, die Pinienzapfen auf den Postamenten, die geflügelten Sphingen in den Bogenzwickeln, Kartusche mit Krone über der Prunktür und
das Girlandenband in der Nische.

Größen aus einer Frontalaufnahme, deren Kamera über das Gebäudemodell gelöst ist: Dionysos reicht 5,0 m über den Tambour, der Thyrsos 5,5 m,
die äußeren Panther 2,9 m. Alles in Metern, Ursprung und Achsen wie semperoper.py (Front -z). Eigenes Modell statt Figurenbibliothek: Man
sieht die Gruppe immer aus über 30 m, dort stünden Bibliotheksfiguren schon in der groben Stufe.
"""
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import figuren
import figuren_fein
import lmlib
from figuren import V3, ell, kapsel, kasten, maske, rot_x, rot_y, smax, smin
from figuren_fein import Nymphe, falte, glatt, hand, leib, straehne
from figuren_fein import kopf as gesicht
from lmlib import *
from reiter import kette, netz

INFO = {"file": "semper_exedra.glb", "zelle": 60.0, "teilhoehe": 60.0, "ao_weite": 1.4,
        "notes": "Bildhauerarbeiten der Exedra an der Semperoper (Pantherquadriga, Tambour, Sphingen, Kartusche, Girlanden): Haltung und Größe nach Fotos, Ursprung wie semperoper.glb."}

Y2 = 21.05                      # Oberkante des Gesimses unter dem Tambour
YQ = 24.65                      # Standfläche
MZ = -26.95                     # Mitte des Tambours
ZF = -30.1                      # Front der Exedra im Obergeschoss, einen Meter hinter dem Erdgeschoss
RN = 3.02                       # halbe Breite der Nische, Tiefe 3,9
BRONZE = 'Bronze'
KOPF = 1.32                     # Größe der Pantherköpfe gegenüber den Maßen in katzenkopf


def einheit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def runden(P, n):
    """Catmull-Rom durch die Punkte P, n Teilstücke je Abschnitt"""
    P = np.asarray(P, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    A = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n:
            a, b, c, d = Q[i - 1:i + 3]
            A.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return A + [P[-1]]


def pfote(p, c, r, n, s=1.0):
    """Pranke um c, Zehen in Richtung r, Oberseite n"""
    r = einheit(r)
    n = np.asarray(n, float)
    n = einheit(n - r * (n @ r))
    L = np.stack([(p - c) @ np.cross(n, r), (p - c) @ n, (p - c) @ r], 1) / s
    d = ell(L, V3(0, .002, .0), V3(.082, .052, .095))
    for i in range(4):
        x = -.057 + .038 * i
        d = smin(d, kapsel(L, V3(x, .010, .040), V3(x * 1.12, -.014, .112 - .009 * abs(i - 1.5)), .030, .025), .008)
    return d * s


def katzenkopf(p, c, gier, neig, maul=.55):
    """Pantherkopf um c, Blick nach -z; gier dreht zur Seite, neig > 0 hebt die Schnauze, maul = Öffnung des Kiefers"""
    h = rot_x(rot_y(p - c, -gier), neig) / KOPF
    m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    d = ell(h, V3(0, .020, .030), V3(.150, .140, .175))
    d = smin(d, ell(m, V3(.095, -.035, -.045), V3(.075, .085, .085)), .035)
    d = smin(d, kapsel(h, V3(0, .008, -.085), V3(0, -.004, -.215), .100, .080), .035)
    d = smin(d, ell(m, V3(.046, -.026, -.225), V3(.054, .048, .062)), .015)                  # Lefzen
    d = smin(d, kapsel(m, V3(.030, .100, -.120), V3(.108, .070, -.075), .030, .022), .020)   # Brauenwulst
    d = smin(d, ell(h, V3(0, .034, -.286), V3(.038, .024, .026)), .008)                      # Nase
    d = d - .0045 * falte(h[:, 2] * 150 + 30 * m[:, 0]) * np.exp(-((h[:, 2] + .19) / .05) ** 2 - ((h[:, 1] - .055) / .035) ** 2)
    d = smax(d, -ell(m, V3(.074, .052, -.140), V3(.030, .019, .026)), .006)
    d = smin(d, ell(m, V3(.071, .050, -.122), V3(.021, .018, .019)), .002)
    # Unterkiefer schwenkt um das Kiefergelenk
    k = rot_x(h - V3(0, -.060, .010), -maul) + V3(0, -.060, .010)
    kn = np.stack([np.abs(k[:, 0]), k[:, 1], k[:, 2]], 1)
    u = kapsel(k, V3(0, -.080, -.030), V3(0, -.074, -.205), .074, .056)
    u = smin(u, ell(k, V3(0, -.084, -.230), V3(.052, .038, .036)), .015)
    u = smax(u, -kapsel(k, V3(0, -.030, -.020), V3(0, -.024, -.230), .050, .038), .010)
    d = smax(d, -kapsel(h, V3(0, -.092, -.050), V3(0, -.090, -.235), .050, .046), .008)
    d = smin(d, u, .012)
    for a, b in (((.043, -.050, -.262), (.040, -.112, -.268)), ((.026, -.052, -.280), (.025, -.074, -.282))):
        d = smin(d, kapsel(m, V3(*a), V3(*b), .013, .003), .003)
    d = smin(d, kapsel(kn, V3(.031, -.055, -.246), V3(.030, .002, -.250), .012, .003), .003)
    d = smin(d, kapsel(k, V3(0, -.045, -.060), V3(0, -.030, -.200), .026, .018), .006)       # Zunge
    # Ohren, vorn gehöhlt
    o = ell(m, V3(.112, .150, .050), V3(.050, .062, .030))
    o = smax(o, -ell(m, V3(.112, .158, .018), V3(.034, .044, .024)), .008)
    return smin(d, o, .018) * KOPF


class Panther:
    """Großkatze im Geschirr. J: Gelenkpunkte in Metern, x nach rechts, Blick nach -z"""

    def __init__(self, J):
        self.J = J
        P = np.array([J['kruppe'], J['brust'], J['kopf']] + [q for k in ('vl', 'vr', 'hl', 'hr', 'schwanz') for q in J[k]], float)
        self.lo, self.hi = P.min(0) - .32, P.max(0) + .34
        self.lo[1] = max(self.lo[1], -.012)

    def __call__(self, p):
        J = self.J
        kr, le, br, na, ko = [V3(*J[k]) for k in ('kruppe', 'lende', 'brust', 'nacken', 'kopf')]
        d = smin(kapsel(p, kr, le, .255, .235), kapsel(p, le, br, .235, .300), .12)
        d = smin(d, ell(p, kr, V3(.225, .270, .270)), .08)
        d = smin(d, ell(p, br + V3(0, -.02, -.05), V3(.275, .325, .290)), .08)
        # Rippenbogen und Rückgrat
        t = einheit(br - kr)
        l = (p - kr) @ t
        d = d - .003 * np.sin(l * 38) * np.exp(-((l - .55) / .25) ** 2) * np.clip(np.abs(p[:, 0] - kr[0]) / .22, 0, 1) ** 2
        hals = smin(kapsel(p, br + V3(0, .12, .02), na, .265, .225), kapsel(p, na, ko + V3(0, -.02, .05), .225, .185), .08)
        d = smin(d, hals, .06)
        # Halskrause: Zotten unter dem Kiefer
        f = einheit(na - br)
        q = (p - na) @ f
        d = d - .013 * np.abs(straehne((p[:, 0] - na[0]) * 52 + 3 * np.sin(q * 17))) * np.exp(-(q / .13) ** 2)
        for s, bein in ((-1, 'vl'), (1, 'vr')):
            a, b, c, e = [V3(*v) for v in J[bein]]
            d = smin(d, ell(p, a + (b - a) * .18, V3(.125, .185, .165)), .06)
            d = smin(d, kapsel(p, a, b, .165, .120), .05)
            d = smin(d, kapsel(p, b, b + (c - b) * .55, .120, .100), .04)
            d = smin(d, kapsel(p, b + (c - b) * .5, c, .100, .078), .04)
            d = smin(d, kapsel(p, c, e, .078, .074), .03)
            frei = e[1] > .2
            r = einheit(e - c) * .75 + V3(0, 0, -.55) if frei else V3(s * .10, -.05, -1.0)
            d = smin(d, pfote(p, e, r, V3(0, 1, -.15) if not frei else einheit(V3(0, .8, -.5)), 1.30), .03)
        for s, bein in ((-1, 'hl'), (1, 'hr')):
            a, b, c, e = [V3(*v) for v in J[bein]]
            d = smin(d, kapsel(p, a, b, .215, .130), .06)
            d = smin(d, ell(p, a * .55 + b * .45 + V3(0, 0, .05), V3(.125, .230, .190)), .05)
            d = smin(d, kapsel(p, b, c, .125, .074), .04)
            d = smin(d, kapsel(p, c, e, .074, .076), .03)
            d = smin(d, pfote(p, e, V3(s * .08, -.04, -1.0), V3(0, 1, 0), 1.30), .03)
        T = [V3(*v) for v in runden(J['schwanz'], 3)]
        d = kette(d, p, T, list(np.linspace(.060, .040, len(T))), .03)
        # Riemen um den Halsansatz mit Zattelrand
        h = br * .55 + na * .45
        q = (p - h) @ f
        w = np.arctan2(p[:, 0] - h[0], -(p[:, 2] - h[2]))
        ri = np.maximum(hals - .026, np.abs(q) - .050 - .024 * np.abs(np.sin(w * 9)) * (q < 0))
        d = smin(d, ri, .006)
        return smin(d, katzenkopf(p, ko, J.get('gier', 0), J.get('neig', 0), J.get('maul', .5)), .035)


# Stellung nach zwei Aufnahmen: außen steigen die Tiere und wenden sich ab, innen schreiten sie. +x liegt vom Platz aus links
TIERE = [
    dict(kruppe=(1.22, 1.02, .45), lende=(1.28, 1.24, .06), brust=(1.36, 1.60, -.45), nacken=(1.45, 2.00, -.70), kopf=(1.56, 2.36, -.88), gier=.80, neig=.10, maul=.75,
         vr=((1.56, 1.66, -.66), (1.78, 1.42, -1.02), (2.12, 1.66, -1.30), (2.34, 1.78, -1.44)), vl=((1.17, 1.60, -.72), (1.20, 1.26, -1.10), (1.24, 1.38, -1.42), (1.26, 1.18, -1.52)),
         hr=((1.36, .98, .55), (1.44, .62, .22), (1.44, .34, .66), (1.45, .065, .54)), hl=((1.08, .98, .55), (1.02, .60, .14), (1.02, .33, .58), (1.02, .065, .44)),
         schwanz=((1.22, 1.05, .82), (1.24, .78, 1.02), (1.34, .52, 1.10), (1.56, .46, 1.16), (1.70, .62, 1.18))),
    dict(kruppe=(.44, 1.10, .62), lende=(.45, 1.16, .10), brust=(.47, 1.34, -.55), nacken=(.50, 1.70, -.92), kopf=(.56, 1.94, -1.08), gier=.42, neig=-.12, maul=.60,
         vr=((.64, 1.28, -.66), (.68, .86, -.86), (.70, .40, -1.18), (.70, .065, -1.34)), vl=((.28, 1.28, -.68), (.26, .96, -1.06), (.25, .92, -1.42), (.25, .70, -1.52)),
         hr=((.57, 1.02, .62), (.60, .64, .30), (.60, .36, .78), (.60, .065, .66)), hl=((.31, 1.02, .62), (.28, .62, .20), (.28, .34, .60), (.28, .065, .46)),
         schwanz=((.44, 1.12, .88), (.46, .86, 1.08), (.52, .62, 1.12), (.66, .52, 1.10))),
    dict(kruppe=(-.44, 1.10, .60), lende=(-.45, 1.16, .08), brust=(-.48, 1.38, -.57), nacken=(-.52, 1.78, -.88), kopf=(-.58, 2.08, -1.02), gier=-.40, neig=.42, maul=.85,
         vl=((-.65, 1.30, -.68), (-.70, .88, -.88), (-.72, .42, -1.24), (-.72, .065, -1.42)), vr=((-.29, 1.32, -.70), (-.24, 1.04, -1.10), (-.18, 1.12, -1.44), (-.16, .92, -1.56)),
         hr=((-.31, 1.02, .60), (-.28, .64, .30), (-.28, .36, .76), (-.28, .065, .64)), hl=((-.57, 1.02, .60), (-.60, .62, .18), (-.60, .34, .58), (-.60, .065, .44)),
         schwanz=((-.44, 1.12, .86), (-.46, .86, 1.06), (-.54, .62, 1.10), (-.70, .56, 1.08))),
    dict(kruppe=(-1.22, 1.04, .45), lende=(-1.26, 1.28, .06), brust=(-1.32, 1.68, -.42), nacken=(-1.37, 2.12, -.62), kopf=(-1.40, 2.50, -.74), gier=-.18, neig=.38, maul=.85,
         vl=((-1.51, 1.74, -.64), (-1.76, 1.56, -1.00), (-1.92, 1.98, -1.20), (-1.95, 2.22, -1.24)), vr=((-1.13, 1.68, -.68), (-1.06, 1.36, -1.06), (-1.00, 1.50, -1.36), (-.98, 1.30, -1.46)),
         hl=((-1.36, .98, .55), (-1.44, .62, .22), (-1.44, .34, .66), (-1.45, .065, .54)), hr=((-1.08, .98, .55), (-1.02, .60, .14), (-1.02, .33, .58), (-1.02, .065, .44)),
         schwanz=((-1.22, 1.06, .82), (-1.24, .78, 1.02), (-1.34, .52, 1.10), (-1.56, .46, 1.16), (-1.70, .62, 1.18))),
]


def band(p, P, breit, dick, ph=0.0, wellen=.0):
    """flatterndes Tuch entlang der Punkte P: Querschnitt breit (hoch gestellt) und dünn, mit Längsfalten"""
    d = np.full(len(p), 1e9)
    breit = np.interp(np.arange(3 * len(P) - 2) / 3, np.arange(len(P)), breit)
    P = runden(P, 3)
    n = len(P) - 1
    for i in range(n):
        a, b = V3(*P[i]), V3(*P[i + 1])
        t = einheit(b - a)
        u = einheit(np.cross(t, V3(0, 0, 1.0)))
        w = np.cross(t, u)
        l = np.linalg.norm(b - a)
        z = np.clip((p - a) @ t, 0, l)
        bz = breit[i] + (breit[i + 1] - breit[i]) * z / l
        q = p - a - z[:, None] * t
        s, h = q @ u, q @ w
        h = h - wellen * np.sin(s * 95 + ph + 9 * z)
        c = np.clip(s, -bz, bz)
        r = (p - a) @ t - z
        d = smin(d, np.sqrt((s - c) ** 2 + h * h + r * r) - dick, .010)
    return d


class Dionysos:
    """Körperhöhe 1: kurzer Chiton, Pantherfell über Schulter und Hüfte, Weinlaub im Haar, rechts der erhobene Thyrsos, links die Zügel"""

    lo, hi = V3(-.24, -.012, -.26), V3(.46, 1.10, .20)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        a = np.arctan2(x, -z)
        k = leib(p, 1)
        # Chiton: liegt am Oberkörper an, gegürtet, fällt bis übers Knie
        fa = falte(x * 190 + 4 * np.sin(y * 26)) * .5 + falte(150 * np.hypot(x * .8, y - .90)) * .5
        schulter = y - .848 + .36 * np.abs(x)
        d = smax(k - .010 - .0042 * fa, schulter, .030)
        rock = (np.hypot(x / (.108 + .20 * np.clip(.56 - y, 0, 1)), (z - .004) / (.088 + .22 * np.clip(.56 - y, 0, 1))) - 1) * .095
        rock = rock - .0105 * (.35 + glatt(.56, .36, y)) * (falte(a * 17 + 1.2 * np.sin(y * 20)) * .6 + falte(a * 9 - 18 * y + 1) * .4)
        rock = smax(rock, np.maximum(y - .575, .335 + .012 * np.sin(a * 6 + 1) - y), .006)
        d = smin(d, rock, .012)
        d = smin(d, np.maximum(np.abs(np.hypot(x / .108, z / .090) * .098 - .098) - .009, np.abs(y - .570) - .009), .005)
        # Beine: Standbein rechts, Spielbein links vorgesetzt
        for hue, kn, fu in ((V3(.05, .50, 0), V3(.072, .275, -.02), V3(.070, .04, .03)), (V3(-.05, .50, 0), V3(-.080, .280, -.075), V3(-.095, .04, -.02))):
            d = smin(d, kapsel(p, hue, kn, .066, .044), .02)
            d = smin(d, ell(p, kn + V3(0, .004, -.022), V3(.030, .034, .026)), .012)
            d = smin(d, kapsel(p, kn + V3(0, 0, .008), fu, .044, .026), .02)
            d = smin(d, ell(p, kn * .62 + fu * .38 + V3(0, 0, .022), V3(.040, .068, .040)), .02)
            d = smin(d, ell(p, fu + V3(0, -.018, -.045), V3(.028, .022, .070)), .015)
            for h in (.09, .15, .21):                                               # Riemen der Sandalenstiefel
                d = smin(d, np.maximum(kapsel(p, kn, fu, .044, .026) - .006, np.abs(y - h) - .006), .003)
        # Fell: schräg von der linken Schulter zur rechten Hüfte, ein Lauf hängt am Schenkel herab
        s = (x + .115) * .62 + (y - .80) * .78
        zott = .0016 * straehne(120 * s + 70 * z + 5 * np.sin(y * 31)) + .0014 * np.sin(x * 113 + 3 * np.sin(y * 47)) * np.sin(y * 97 + z * 60)
        fell = np.maximum(k - .021 - zott, np.maximum(np.abs(s + .012) - .050 - .007 * np.sin(y * 41 + 5 * np.sin(x * 23)), schulter - .012))
        d = smin(d, fell, .006)
        d = smin(d, kette(np.full(len(p), 1e9), p, [V3(.105, .600, -.055), V3(.135, .470, -.075), V3(.140, .340, -.060), V3(.128, .255, -.062)], [.040, .034, .024, .016], .02) - zott, .012)
        # Arme
        for sx, sh, el, ha, ri, ru, gr in ((1, V3(.128, .795, .0), V3(.240, .715, -.020), V3(.234, .872, -.058), V3(.10, 1, .04), V3(-.4, 0, .9), 1.0),
                                           (-1, V3(-.128, .785, .0), V3(-.180, .640, -.030), V3(-.080, .590, -.150), V3(.55, -.10, -.8), V3(-.3, 1, -.2), .80)):
            d = smin(d, ell(p, sh, V3(.050, .050, .050)), .025)
            d = smin(d, kapsel(p, sh, el, .040, .032), .02)
            d = smin(d, kapsel(p, el, el + (ha - el) * .5, .033, .030), .012)
            d = smin(d, kapsel(p, el + (ha - el) * .45, ha, .029, .018), .012)
            d = smin(d, hand(p / 1.10, ha / 1.10, ri, ru, sx, gr) * 1.10, .004)
        # Hals und Kopf, zu Ariadne gewandt
        hk = V3(.004, .925, -.014)
        d = smin(d, kapsel(p, V3(0, .80, .010), hk + V3(0, -.03, .010), .036, .031), .022)
        h = rot_y(p - hk, -.42) / 1.06
        d = smin(d, gesicht(h, 'juengling', 1.1) * 1.06, .005)
        # Weinlaub: Blätter und Trauben rund um den Scheitel
        w = np.arctan2(h[:, 0], -h[:, 2])
        r = np.hypot(np.hypot(h[:, 0] / .056, (h[:, 2] - .012) / .064) * .060 - .060, h[:, 1] - .042 - .010 * np.cos(w)) - .0085
        r = r - .0085 * np.abs(np.sin(w * 5.5 + 34 * h[:, 1])) - .0045 * np.sin(h[:, 1] * 190 + 2 * w) * np.sin(w * 13)
        d = smin(d, r * 1.06, .004)
        # Thyrsos mit Pinienzapfen und Bändern
        o, u = V3(.252, 1.000, -.075), V3(.176, .285, -.105)
        d = np.minimum(d, kapsel(p, u, o, .0075, .0075))
        c = p - V3(.257, 1.045, -.073)
        za = ell(c, V3(0, 0, 0), V3(.026, .044, .026)) - .0045 * np.abs(np.sin(np.arctan2(c[:, 0], c[:, 2]) * 4 + 95 * c[:, 1]) * np.sin(np.arctan2(c[:, 0], c[:, 2]) * 4 - 95 * c[:, 1]))
        d = np.minimum(d, za)
        d = np.minimum(d, band(p, [(.250, .975, -.070), (.290, .925, -.050), (.330, .860, -.045), (.385, .815, -.030), (.405, .755, -.035), (.375, .715, -.045), (.400, .665, -.030)],
                               [.010, .014, .016, .016, .017, .017, .008], .0055, 1.0, .002))
        d = np.minimum(d, band(p, [(.248, .985, -.068), (.292, .975, -.040), (.330, .930, -.020), (.345, .880, -.015)], [.010, .014, .013, .006], .0055, 2.0, .002))
        return d


class Ariadne(Nymphe):
    """Körperhöhe 1: langes gegürtetes Gewand, Stirnreif, der Schleier weht hinter dem Kopf zur Seite; die linke Hand am Wagenrand"""

    def __init__(self):
        super().__init__(52, 1, .28, rechts=(V3(.165, .700, .050), V3(.215, .600, .070), V3(.6, -.7, .1), V3(.3, .5, .8), .30),
                         links=(V3(-.170, .650, -.010), V3(-.205, .520, -.080), V3(-.1, -.8, -.6), V3(-.9, .1, -.2), .55))
        self.lo, self.hi = V3(-.46, -.012, -.20), V3(.27, 1.06, .24)

    def __call__(self, p):
        d = super().__call__(p)
        d = smin(d, kapsel(p, V3(0, .955, .045), V3(-.015, .760, .075), .036, .022) - .004 * straehne(p[:, 0] * 160 + 6 * np.sin(p[:, 1] * 40)), .012)
        P = [(.010, .985, .045), (-.080, .982, .078), (-.170, .985, .074), (-.255, .965, .055), (-.325, .920, .036), (-.365, .855, .022), (-.362, .785, .015), (-.330, .745, .012)]
        d = smin(d, band(p, P, [.030, .046, .058, .060, .056, .050, .040, .018], .0085, .6, .0115), .006)
        # Ende über der linken Schulter
        return smin(d, band(p, [(-.020, .965, .058), (-.075, .880, .070), (-.110, .780, .062), (-.120, .640, .066)], [.030, .038, .042, .030], .008, 2.1, .006), .008)


class Gross:
    """Figur der Körperhöhe 1 auf s Meter gebracht, um gier gedreht und auf den Punkt o gestellt"""

    def __init__(self, fn, s, o, gier=0.0):
        self.fn, self.s, self.o, self.g = fn, s, V3(*o), gier
        E = np.array([[x, y, z] for x in (fn.lo[0], fn.hi[0]) for y in (fn.lo[1], fn.hi[1]) for z in (fn.lo[2], fn.hi[2])]) * s
        E = rot_y(E, -gier) + self.o
        self.lo, self.hi = E.min(0), E.max(0)

    def __call__(self, p):
        return self.fn(rot_y(p - self.o, self.g) / self.s) * self.s


class Fries:
    """ein Feld des Tambourfrieses, abgewickelt: x Bogenlänge, y Höhe, -z nach außen. Maske in der Mitte, zu beiden Seiten halbe Girlanden"""

    def __init__(self, feld, hoch, art, grund=True):
        self.f, self.h, self.art, self.grund = feld, hoch, art, grund
        self.lo, self.hi = V3(-feld / 2, 0, -.27), V3(feld / 2, hoch, .02)

    def __call__(self, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        d = -z if self.grund else np.full(len(p), 1.0)
        H, F = self.h, self.f / 2
        c = V3(0, H * .56, -.035)
        q = p - c
        g = gesicht(np.stack([q[:, 0], q[:, 1], q[:, 2] - .01], 1) / 3.0, 'apostel' if self.art else 'nymphe', 1.0 + self.art) * 3.0
        d = smin(d, g, .015)
        # Laub um die Maske
        w = np.arctan2(q[:, 0], q[:, 1])
        r = np.hypot(q[:, 0] / 1.0, q[:, 1] / 1.15)
        d = smin(d, np.hypot(r - .215, z + .02) - .045 - .024 * np.abs(np.sin(w * 6.5)), .015)
        # Rebgirlande hängt von Maske zu Maske, in der Mitte am dicksten
        t = np.clip(x / F, 0, 1)
        yg = H * .60 - H * .40 * np.sin(t * math.pi / 2) ** .9
        st = np.sqrt(1 + (.75 * H * .40 * math.pi / 2 / F * np.cos(t * math.pi / 2)) ** 2)
        rg = .060 + .060 * t
        gi = np.hypot((y - yg) / st, (z + .045) * .85) - rg
        gi = gi - .026 * np.abs(np.sin(x * 31) * np.sin(y * 31 + 1)) - .012 * np.sin(x * 70) * np.sin(y * 66)
        d = smin(d, gi, .012)
        if self.grund:
            # Laub füllt den Grund zwischen den Girlanden
            d = smin(d, -z - .055 * np.clip(np.sin(x * 23 + 2 * np.sin(y * 8)) * np.sin(y * 21 + 2 * np.cos(x * 7)), 0, 1) ** .6, .008)
        # flatternde Bänder über der Girlande
        yb = H * (.80 + .07 * np.sin(t * 9.0))
        d = smin(d, np.maximum(np.hypot((y - yb) * .55, z + .02) - .026, .16 - t), .010)
        yb = H * (.62 + .10 * np.sin(t * 7.0 + 2))
        return smin(d, np.maximum(np.hypot((y - yb) * .55, z + .02) - .022, .45 - t), .010)


class Zapfen:
    """Pinienzapfen auf reich beschnitztem Baluster, Fuß bei 0, Höhe 2,95"""

    lo, hi = V3(-.76, -.02, -.76), V3(.76, 3.0, .76)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        r, w = np.hypot(x, z), np.arctan2(x, -z)
        Y = np.array([0, .10, .16, .55, .72, .86, .98, 1.12, 1.24, 1.36, 1.62, 1.84, 1.96, 2.06, 2.14])
        R = np.array([.66, .66, .68, .56, .50, .42, .52, .56, .50, .40, .42, .45, .38, .28, .20])
        d = (r - np.interp(y, Y, R)) * .72
        d = d - .030 * np.abs(np.sin(w * 4)) * np.exp(-((y - .40) / .20) ** 2)                                     # Voluten am Fuß
        d = d - .016 * np.abs(np.sin(w * 11)) * np.exp(-((y - 1.13) / .07) ** 2)                                   # Eierstab
        d = d - .034 * np.abs(np.sin(w * 3 + 6 * y) * np.sin(w * 6 - 24 * y)) * np.exp(-((y - 1.62) / .17) ** 2)  # Laubband
        d = np.maximum(np.maximum(d, y - 2.14), -y)
        c = p - V3(0, 2.52, 0)
        a = np.arctan2(c[:, 0], c[:, 2])
        k = ell(c, V3(0, 0, 0), V3(.27, .43, .27)) - .035 * np.sqrt(np.abs(np.sin(a * 5 + 11 * c[:, 1]) * np.sin(a * 5 - 11 * c[:, 1])))
        return smin(d, k, .02)


class Korinth:
    """korinthisches Kapitell, Fuß bei 0: Kelch, zwei Kränze zu acht Akanthusblättern, Eckvoluten, eingezogener Abakus mit Rosette"""

    H = .76
    lo, hi = V3(-.46, -.02, -.46), V3(.46, .77, .46)

    @staticmethod
    def blatt(q, y0, hl, wd, bo):
        """q: tangential, Höhe, radial. Blatt aus Rippe, Fläche und eingerollten Fingern, die Spitze hängt über"""
        rb = lambda y: .238 + .05 * np.clip(y / .66, 0, 1) ** 3
        R = lambda t: V3(0, y0 + hl * (t - .75 * max(0, t - .88)), rb(y0 + hl * t) + .012 + bo * t ** 3)
        T = [0, .3, .55, .78, .92, 1.0]
        P = [R(t) for t in T] + [R(1.0) + V3(0, -.055, .010)]
        d = kette(kapsel(q, P[0], P[1], .022, .020), q, P[1:], [.020, .018, .018, .024, .026, .014], .01)
        t = np.clip((q[:, 1] - y0) / hl, 0, 1)
        ab = np.abs(q[:, 0])
        breite = wd * np.sin(np.clip(t * .95 + .22, 0, 1) * math.pi) ** .55
        fl = q[:, 2] - (rb(q[:, 1]) + .010 + bo * t ** 3 - .9 * ab ** 2)
        d = smin(d, np.maximum(np.maximum(ab - breite * .72, np.abs(fl) - .009), np.abs(q[:, 1] - y0 - .46 * hl) - .47 * hl) * .8, .010)
        m = np.stack([ab, q[:, 1], q[:, 2]], 1)
        for u, l in ((.10, .55), (.28, .70), (.46, .72), (.64, .62), (.80, .46)):
            a = R(u)
            b = a + V3(wd * l * .75, hl * .13, -.004)
            c = a + V3(wd * l * 1.25, hl * .19, .012)
            e = c + V3(.008, -.018, .014)
            d = smin(d, kette(kapsel(m, a, b, .010, .015), m, [b, c, e], [.015, .014, .008], .006), .008)
        return d

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        w, r = np.arctan2(x, -z), np.hypot(x, z)

        def sektor(n, a0):
            b = 2 * math.pi / n
            u = (w - a0 + b / 2) % b - b / 2
            return np.stack([r * np.sin(u), y, r * np.cos(u)], 1)
        d = np.maximum(r - (.238 + .05 * np.clip(y / .66, 0, 1) ** 3), np.maximum(-y, y - .67)) * .9
        d = smin(d, np.hypot(r - .262, y - .012) - .020, .004)
        d = smin(d, self.blatt(sektor(8, math.pi / 8), .03, .235, .105, .060), .006)
        d = smin(d, self.blatt(sektor(8, 0), .10, .345, .105, .085), .006)
        # Eckvoluten auf Stängeln, dazwischen die kleinen Schnecken der Mitte
        e = sektor(4, math.pi / 4)
        e = np.stack([np.abs(e[:, 0]), e[:, 1], e[:, 2]], 1)
        d = smin(d, kette(kapsel(e, V3(.085, .33, .27), V3(.075, .45, .315), .017, .021), e, [V3(.075, .45, .315), V3(.040, .575, .40), V3(.022, .632, .485)], [.021, .024, .022], .008), .006)
        u, v = e[:, 2] - .490, e[:, 1] - .570
        rr, an = np.hypot(u, v), np.arctan2(v, u)
        d = smin(d, np.maximum(rr - .068, e[:, 0] - .034 - .010 * np.cos(2 * math.pi * rr / .030 - an)) * .8, .005)
        f = sektor(4, 0)
        f = np.stack([np.abs(f[:, 0]), f[:, 1], f[:, 2]], 1)
        d = smin(d, kette(kapsel(f, V3(.120, .33, .265), V3(.112, .46, .295), .015, .017), f, [V3(.112, .46, .295), V3(.075, .575, .318)], [.017, .015], .008), .006)
        u, v = f[:, 0] - .058, f[:, 1] - .555
        rr, an = np.hypot(u, v), np.arctan2(v, u)
        d = smin(d, np.maximum(rr - .042, np.abs(f[:, 2] - .312) - .022 - .008 * np.cos(2 * math.pi * rr / .022 - an)) * .8, .005)
        # Abakus: vier eingezogene Seiten, gestutzte Ecken, zwei Stufen
        ein = np.interp(y, [.640, .652, .690, .694, .706, .710, .76], [.030, .018, .022, .040, .036, .006, .0])
        a = .857 - np.hypot(f[:, 2] - 1.167, f[:, 0]) + ein
        a = np.maximum(a, (f[:, 2] + f[:, 0]) / math.sqrt(2) - .575 + ein)
        d = np.minimum(d, np.maximum(a, np.abs(y - .70) - .060) * .9)
        q = f - V3(0, .700, .322)
        an = np.arctan2(q[:, 1], q[:, 0])
        return smin(d, ell(q, V3(0, 0, 0), V3(.052, .056, .036)) - .010 * np.abs(np.cos(an * 2.5)), .005)


def kapitell_fern(g, ab, age):
    """ab einigen Metern Abstand: Kelch und Abakus als achteckige Stufen, in der Weitstufe vierkantig"""
    n = 4 if lmlib.FLACH else 8
    k = math.sqrt(2) if n == 4 else 1.06
    R = [(0, .255), (.36, .33), (.63, .40), (.64, .45), (.76, .46)] if n == 8 else [(0, .25), (.60, .33), (.76, .40)]
    V, N, F = [], [], []
    for i in range(n):
        a0, a1 = 2 * math.pi * (i - .5) / n, 2 * math.pi * (i + .5) / n
        for (y0, r0), (y1, r1) in zip(R, R[1:]):
            P = [V3(r * k * math.sin(a), y, -r * k * math.cos(a)) for r, y, a in ((r0, y0, a0), (r0, y0, a1), (r1, y1, a1), (r1, y1, a0))]
            m = einheit(V3(math.sin((a0 + a1) / 2) * (y1 - y0 + .01), -(r1 - r0), -math.cos((a0 + a1) / 2) * (y1 - y0 + .01)))
            j = len(V)
            V += P
            N += [m] * 4
            F += [(j, j + 1, j + 2), (j, j + 2, j + 3)]
    Q, M = ab(np.array(V), np.array(N))
    F = np.array(F)
    c = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]])
    F = np.where(((c * M[F[:, 0]]).sum(1) < 0)[:, None], F[:, ::-1], F)
    g.add('Stone', Q, M, np.zeros((len(Q), 2)), F, age=age, ash=0)


def kapitelle(g):
    """Kapitelle der sechs Säulen am Obergeschoss der Exedra und der gekuppelten Säulen der Bogenfront"""
    def lage(x, y, z, a, m=1.0):
        c, s = math.cos(a), math.sin(a)
        return lambda V, N: (np.stack([x + m * (V[:, 0] * c + V[:, 2] * s), y + V[:, 1], z + m * (-V[:, 0] * s + V[:, 2] * c)], 1), np.stack([N[:, 0] * c + N[:, 2] * s, N[:, 1], -N[:, 0] * s + N[:, 2] * c], 1))
    y = 14.9 - Korinth.H
    vorn = [lage(s * c, y, ZF - d, 0.0) for s in (-1, 1) for c, d in ((2.98, .38), (4.15, 1.36), (5.20, .35))]
    import semperoper as haus
    w = Wand(bogen(0, haus.ZC, haus.R, -39.6, -140.4, 72), True, .5)
    orte = []
    for i in range(5):
        for sg in (-1, 1):
            m = w.L / 2 - haus.R * math.radians(sg * min(haus.BAY[0] - 4.1 + 8.2 * (i + 1), 48.6))
            for ab in (-.56, .56):
                p, n = w.at(np.array([m + ab], float))
                x, z = w.xz(m + ab, .24)
                orte.append(lage(x, y, z, math.atan2(-n[0][0], -n[0][1]), 1.02))
    if lmlib.GROB:
        for ab in vorn + orte:
            kapitell_fern(g, ab, .22)
        return
    koerper(g, 'korinth', Korinth(), .0095, 5200, 'Stone', .15, 0, vorn)
    koerper(g, 'korinth', Korinth(), .0095, 2200, 'Stone', .24, 0, orte)


NETZE = {}


def koerper(g, name, fn, zelle, ziel, mat=BRONZE, age=.4, ash=0, orte=None):
    """Netz einmal rechnen, in jeder Stufe passend ausdünnen und an die Orte setzen: Liste von Abbildungen (V, N) -> (V, N)"""
    try:
        from stufen import ausduennen
    except ImportError:
        ausduennen = None
    if name not in NETZE:
        NETZE[name] = netz(fn, zelle if ausduennen else zelle * 2.0)
    V, N, F = NETZE[name]
    if ausduennen:
        V, F = ausduennen(V, F, max(60, ziel // 55) if lmlib.FLACH else max(200, ziel // 9) if lmlib.GROB else ziel)
        N = figuren.normalen(fn, V)
    for ab in orte or [lambda V, N: (V + V3(0, YQ, MZ), N)]:
        Q, M = ab(V, N)
        # gespiegelte Lagen kehren den Umlaufsinn der Dreiecke um
        k = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]])
        um = (k * M[F].sum(1)).sum() < 0
        g.add(mat, Q, M, np.zeros((len(Q), 2)), F[:, ::-1] if um else F, age=age, ash=ash)


class Sphinx:
    """geflügelte Sphinx im Bogenzwickel als kräftiges Relief: x nach außen ab der vorderen Pranke, y Höhe über Grund, -z aus der Wand heraus"""

    lo, hi = V3(-.12, 17.74, -.30), V3(1.46, 19.44, .03)

    def __call__(self, p):
        P = lambda x, y, z: V3(x, y, -z)
        ko = lambda d, a, b, ra, rb, k=.04: smin(d, kapsel(p, a, b, ra, rb), k)
        # Rumpf von der Brust zur Kruppe
        d = kapsel(p, P(.56, 18.80, .06), P(.74, 18.60, .06), .135, .115)
        d = ko(d, P(.74, 18.60, .06), P(1.10, 18.44, .05), .110, .125, .06)
        d = ko(d, P(.60, 18.92, .06), P(.58, 19.05, .08), .085, .055, .05)
        # Vorderläufe
        for a, b, c, z in ((P(.50, 18.80, .09), P(.28, 18.90, .11), P(.07, 18.985, .09), 1.0), (P(.52, 18.70, .05), P(.30, 18.76, .07), P(.12, 18.86, .06), .9)):
            d = ko(ko(d, a, b, .080 * z, .056 * z, .05), b, c, .052 * z, .040 * z, .02)
            d = smin(d, pfote(p, c, V3(-.9, .25, -.05), V3(.1, .4, -1.0), .86), .012)
        # Hinterläufe
        d = ko(d, P(1.09, 18.44, .07), P(1.13, 18.20, .09), .125, .080, .06)
        d = ko(ko(d, P(1.13, 18.20, .09), P(1.31, 18.00, .07), .070, .042, .03), P(1.31, 18.00, .07), P(1.30, 17.90, .07), .042, .040, .02)
        d = smin(d, pfote(p, P(1.28, 17.88, .07), V3(-.95, -.2, -.05), V3(0, .4, -1.0), .86), .015)
        d = ko(ko(d, P(1.05, 18.36, .02), P(1.02, 18.10, .02), .090, .055, .05), P(1.02, 18.10, .02), P(.72, 18.21, .04), .050, .036, .02)
        d = smin(d, pfote(p, P(.68, 18.22, .04), V3(-.95, .25, -.05), V3(.1, .4, -1.0), .86), .012)
        # Schweif mit Quaste
        T = runden([(1.20, 18.42, -.03), (1.31, 18.45, -.04), (1.28, 18.57, -.04), (1.18, 18.72, -.04), (1.16, 18.83, -.04), (1.21, 18.92, -.04)], 3)
        d = kette(d, p, [V3(*t) for t in T], [.026] * len(T), .012)
        d = smin(d, ell(p - P(1.23, 18.94, .04), V3(0, 0, 0), V3(.050, .085, .035)) - .004 * straehne(p[:, 0] * 150 + p[:, 1] * 40), .015)
        # Schwingen: Handschwingen als Fächer, darüber zwei Reihen Deckfedern
        def schwinge(d, w, fern):
            for i in range(8):
                t = i / 7
                a = P(w[0] + .06 * t, w[1] - .17 * t, .055)
                e = P(w[0] + (.56 - .30 * t ** 1.5) * fern, w[1] + .10 - .40 * t, .035)
                d = np.minimum(d, kapsel(p * V3(1, 1, 1.6), a * V3(1, 1, 1.6), e * V3(1, 1, 1.6), .036, .024) / 1.25)
            for r, l, n in ((.30, .035, 7), (.17, .058, 6)):
                for i in range(n):
                    t = i / (n - 1)
                    c = P(w[0] + r * fern * (1 - .28 * t), w[1] + .075 - .33 * t, l + .035)
                    d = smin(d, ell(p, c, V3(.075, .036, .026)), .006)
            return smin(d, kapsel(p, P(w[0] - .02, w[1] - .12, .08), P(w[0] + .10 * fern, w[1] + .10, .08), .060, .045), .03)
        d = schwinge(d, (.76, 19.12), 1.0)
        for i in range(5):
            d = np.minimum(d, kapsel(p, P(.48, 19.00 - .012 * i, .02), P(.36 - .012 * i, 19.17 - .055 * i, .02), .030, .018))
        # Mähnenkragen vor der Brust, Kopf im Halbprofil zur Bogenmitte
        q = p - P(.63, 18.93, .13)
        d = smin(d, ell(q, V3(0, 0, 0), V3(.120, .100, .060)) - .012 * np.abs(np.sin(q[:, 0] * 55 + 2 * np.sin(q[:, 1] * 40)) * np.sin(q[:, 1] * 50)), .02)
        h = rot_y(p - P(.565, 19.165, .135), .62) / 1.75
        return smin(d, gesicht(h, 'nymphe', 1.1) * 1.75, .012)


class Kartusche:
    """Schild mit Rollwerk über der Prunktür: x quer, y über der Schildmitte, -z aus der Wand; dazu die Girlanden auf dem Segmentgiebel"""

    lo, hi = V3(-1.72, -.90, -.36), V3(1.72, .98, .06)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], -p[:, 2]
        m = np.stack([np.abs(x), y, p[:, 2]], 1)
        ax = m[:, 0]
        r = np.hypot(x / .30, y / .43)
        o = (r - 1) * .30
        d = np.maximum(o - .015, np.abs(z - .10 - .05 * np.sqrt(np.clip(1 - r * r, 0, 1))) - .06)                  # gewölbter Schild
        d = smin(d, np.hypot(o - .05, z - .14) - .045, .012)                                                          # Wulst
        # Rollwerk: vier Ohren, unten ein Blattfuß
        for cx, cy, rr, dr in ((.40, .40, .125, 1), (.43, -.36, .135, -1), (.47, .06, .085, 1)):
            u, v = ax - cx, y - cy
            q, a = np.hypot(u, v), np.arctan2(v * dr, u)
            sp = rr * (1 - .10 * ((a + math.pi) % (2 * math.pi)))
            sp = np.minimum(np.abs(q - sp), np.abs(q - sp + .62 * rr))
            d = smin(d, np.maximum(np.hypot(sp, (z - .13) * .55) - .030, z - .23), .015)
        d = smin(d, kapsel(m, V3(.36, .28, -.10), V3(.44, -.24, -.10), .050, .050), .03)
        f = np.arctan2(x, -(y + .52))
        d = smin(d, ell(m, V3(0, -.58, -.12), V3(.30, .17, .085)) - .018 * np.abs(np.sin(f * 5)), .03)
        d = smin(d, kapsel(m, V3(0, .50, -.10), V3(0, .60, -.12), .16, .12), .03)
        # Fruchtgirlande folgt dem Giebelbogen nach außen und fällt an der Ecke ab
        G = runden([(.52, .22, -.10), (.80, .10, -.14), (1.12, -.12, -.15), (1.42, -.42, -.15), (1.60, -.66, -.12)], 4)
        k = kette(np.full(len(p), 1e9), m, [V3(*t) for t in G], list(np.linspace(.060, .105, len(G))), .03)
        k = k - .030 * np.abs(np.sin(ax * 34 + y * 9) * np.sin(y * 36 - ax * 11)) - .012 * np.sin(ax * 83) * np.sin(y * 77)
        return smin(d, k, .02)


class Krone:
    """königliche Krone, Fuß bei 0, Höhe 0,42"""

    lo, hi = V3(-.24, -.03, -.24), V3(.24, .46, .24)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        r, w = np.hypot(x, z), np.arctan2(x, -z)
        d = np.hypot(r - .150, (y - .03) * .8) - .028
        d = smin(d, np.maximum(np.abs(r - .155 - .12 * y) - .012, np.maximum(-y, y - .095 - .055 * np.abs(np.cos(w * 4)) ** 1.5)), .008)
        a = (np.abs(w) % (math.pi / 4)) - math.pi / 8
        b = np.hypot(np.hypot(r - .115, y - .175) - .085, r * np.minimum(np.abs(np.sin(w * 2)), 1) * .5) - .018              # vier Bügel
        d = smin(d, np.maximum(b, .10 - y), .010)
        d = smin(d, ell(p, V3(0, .295, 0), V3(.048, .048, .048)), .012)
        d = smin(d, kasten(p, V3(0, .375, 0), (.012, .050, .012), .004), .006)
        return smin(d, kasten(p, V3(0, .380, 0), (.036, .012, .012), .004), .004)


def nische(g):
    """Zwickel, Kartusche und Girlandenband im Obergeschoss der Exedra"""
    def zwickel(sg):
        # etwas über Lebensgröße, damit das Relief den Zwickel füllt
        return lambda V, N: (np.stack([sg * (1.96 + 1.12 * V[:, 0]), 18.60 + 1.12 * (V[:, 1] - 18.55), ZF + 1.12 * V[:, 2]], 1), N * V3(sg, 1, 1))
    koerper(g, 'sphinx', Sphinx(), .0115, 4800, 'Stone', .42, 0, [zwickel(s) for s in (-1, 1)])
    zt = ZF + 3.32                                              # Vorderkante der Prunktür
    koerper(g, 'kartusche', Kartusche(), .0115, 5000, 'Stone', .15, 0, [lambda V, N: (V + V3(0, 14.07, zt), N)])
    koerper(g, 'krone', Krone(), .008, 1100, 'Gold', 0, 0, [lambda V, N: (V * 1.12 + V3(0, 14.86, zt - .12), N)])
    # goldenes A auf dem Schild, dazu der Goldrand
    if not lmlib.GROB:
        w = Wand([(.4, zt - .165), (-.4, zt - .165)])
        for a, b in (((.4 - .125, 13.86), (.4, 14.31)), ((.4 + .125, 13.86), (.4, 14.31)), ((.4 - .075, 14.02), (.4 + .075, 14.02))):
            g.tube('Gold', [w.xz(a[0], 0)[:1] + (a[1],) + w.xz(a[0], 0)[1:], w.xz(b[0], 0)[:1] + (b[1],) + w.xz(b[0], 0)[1:]], .020, 6, ash=0, age=0)
        g.tube('Gold', [(.25 * math.cos(t), 14.07 + .37 * math.sin(t), zt - .145) for t in np.linspace(0, 2 * math.pi, 29)], .014, 5, ash=0, age=0)
    # Girlandenband vor Goldgrund: je drei Felder links und rechts der Prunktür
    F = Fries(1.21, .78, 0, False)

    def feld(az):
        def f(V, N):
            a = math.radians(90 + az) + V[:, 0] / 3.11
            c, s, t = np.cos(a), np.sin(a), -V[:, 2] + .01
            return np.stack([(RN - t) * c, V[:, 1] + 13.60, ZF + (3.9 - t) * s], 1), np.stack([-N[:, 0] * s + N[:, 2] * c, N[:, 1], N[:, 0] * c + N[:, 2] * s], 1)
        return f
    koerper(g, 'fries_nische', F, .0125, 1400, 'Stone', .15, 0, [feld(sg * (33.6 + 22.7 * i)) for sg in (-1, 1) for i in range(3)])


def tambour(g):
    """gemauerte Trommel mit Fries und Gesims, dahinter der Block, auf dem der Wagen steht"""
    P = bogen(0, MZ, 1.95, 90, 450, 36, 2.05)[::-1][:-1]
    g.age, g.ash = .62, 0.0
    y = Y2
    g.sweep('Stone', P, [(.40, y), (.40, y + .40), (.33, y + .70), (.24, y + 1.0), (.21, y + 1.16), (.24, y + 1.24), (.32, y + 1.28), (.34, y + 1.36), (.32, y + 1.44), (.14, y + 1.48), (.12, y + 1.55), (.03, y + 1.60), (.02, y + 1.64), (.02, y + 2.82)], closed=True, ash=1)
    g.sweep('Stone', P, [(.02, y + 2.80), (.07, y + 2.82), (.07, y + 2.88), (.10, y + 2.90), (.10, y + 2.98), (.17, y + 3.02), (.29, y + 3.16), (.31, y + 3.26), (.27, y + 3.31)], closed=True, ash=0, age=.75)
    g.sweep('Zink', P, [(.30, y + 3.28), (.30, y + 3.33), (.06, y + 3.42), (.02, YQ - .03), (-.06, YQ)], closed=True, ash=0, age=.5)
    g.poly('Zink', [(x, YQ, z) for x, z in P[::-1]], n=(0, 1, 0), age=.5, ash=0)
    # Zahnschnitt
    if not lmlib.GROB:
        for i in range(72):
            a = 2 * math.pi * i / 72
            c, s = math.cos(a), math.sin(a)
            w = Wand([(2.05 * c - .05 * s, MZ + 2.05 * s + .05 * c), (2.05 * c + .05 * s, MZ + 2.05 * s - .05 * c)])
            g.box(w, 0, w.L, y + 2.885, y + 2.98, -.03, .06, 'Stone', faces='flrb', age=.7, ash=0)
    # Fries: neun Felder, abwechselnd bärtige und jugendliche Masken
    n = 9
    R = 1.985
    feld, hoch = 2 * math.pi * R / n, .86
    for art in (0, 1):
        def ab(i):
            def f(V, N):
                a = 2 * math.pi * i / n - math.pi / 2 + V[:, 0] / R
                r = R - V[:, 2]
                c, s = np.cos(a), np.sin(a)
                Q = np.stack([r * c, 1.42 * V[:, 1] + y + 1.60, MZ + r * s], 1)
                M = np.stack([-N[:, 0] * s - N[:, 2] * c, N[:, 1], N[:, 0] * c - N[:, 2] * s], 1)
                return Q, M
            return f
        koerper(g, 'fries%d' % art, Fries(feld, hoch, art), .011, 2400, 'Stone', .66, 0, [ab(i) for i in range(n) if i % 2 == art])
    # Block hinter der Trommel mit Blechabdeckung
    b = Wand([(1.62, -24.75), (1.62, MZ)]), Wand([(-1.62, MZ), (-1.62, -24.75)]), Wand([(-1.62, -24.75), (1.62, -24.75)])
    for w in b:
        g.rect(w, 0, w.L, Y2, YQ - .22, 0, 'Stone', age=.6, ash=1)
    g.sweep('Zink', [(-1.62, MZ), (-1.62, -24.75), (1.62, -24.75), (1.62, MZ)], [(.0, YQ - .30), (.12, YQ - .28), (.12, YQ - .20), (-.15, YQ - .015), (-1.62, YQ - .01)], ash=0, age=.5)


def wagen(g):
    """zweirädriger Wagen: Radachse hinter der Trommelmitte, Brüstung mit Spiralranken, hohe Griffbügel, Deichsel mit Joch"""
    o = V3(0, YQ, MZ)
    g.age = .4
    zr, yr, r = 1.62, .92, .90
    for sg in (-1, 1):
        w = Wand([(sg * 1.16, MZ + zr + 1.2), (sg * 1.16, MZ + zr - 1.2)]) if sg > 0 else Wand([(sg * 1.16, MZ + zr - 1.2), (sg * 1.16, MZ + zr + 1.2)])
        g.scheibe(w, 1.2, YQ + yr, [(r - .15, -.07), (r - .15, .05), (r - .11, .07), (r - .02, .07), (r, .05), (r, -.07), (r - .15, -.07)], 32, BRONZE, ash=0)
        g.scheibe(w, 1.2, YQ + yr, [(.19, -.12), (.19, .08), (.15, .12), (.10, .14), (.10, .22), (.14, .25), (.15, .30), (.11, .37), (0, .42)], 14, BRONZE, ash=0)
        for i in range(8):
            t = math.pi * (i + .5) / 4
            a, b = V3(0, math.sin(t), math.cos(t)), V3(0, -math.cos(t), math.sin(t))
            m = o + V3(sg * 1.16, yr, zr)
            q = [m + a * .14 + b * .075, m + a * (r - .13) + b * .050, m + a * (r - .13) - b * .050, m + a * .14 - b * .075]
            for d, nn in ((.035, 1), (-.035, -1)):
                g.poly(BRONZE, [tuple(v + V3(d, 0, 0)) for v in q], n=(nn, 0, 0), ash=0)
            for u, v, nn in ((q[0], q[1], b), (q[2], q[3], -b)):
                g.poly(BRONZE, [tuple(u + V3(.035, 0, 0)), tuple(v + V3(.035, 0, 0)), tuple(v - V3(.035, 0, 0)), tuple(u - V3(.035, 0, 0))], n=tuple(nn), ash=0)
    koerper(g, 'wagen', Kasten(), .012, 7500)


class Kasten:
    """Wagenkorb mit Bügeln, Gänsehals und Deichsel als ein Gusskörper"""

    lo, hi = V3(-1.75, .70, -1.05), V3(1.75, 3.30, 3.05)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        ax = m[:, 0]
        # Boden und Wände: im Grundriss vorn gerundet, hinten offen
        zz = np.minimum(z - 1.15, 0)
        r = np.hypot(ax, zz * 1.05)
        wand = np.abs(r - .74) - .035
        ob = 1.62 + .62 * glatt(1.15, .45, z) - .10 * glatt(1.3, 2.1, z)
        wand = np.maximum(np.maximum(wand, np.maximum(1.12 - y, y - ob)), z - 2.12)
        # Randwulst und Ranken auf der Außenseite
        rand = np.maximum(np.hypot(r - .75, y - ob) - .055, z - 2.12)
        s = np.where(z > 1.15, z - 1.15, -.74 * np.arctan2(np.maximum(-zz, 0), np.maximum(ax, 1e-6)))
        rank = np.full(len(p), 1e9)
        for c, h, rr, dr in ((.55, 1.36, .17, 1), (.12, 1.42, .20, -1), (-.42, 1.62, .24, 1), (-.95, 1.72, .20, -1)):
            u, v = s - c, y - h
            q, a = np.hypot(u, v), np.arctan2(v, u) * dr
            k = q - rr * (1 - .13 * ((a + 2 * math.pi) % (2 * math.pi)))
            k = np.minimum(np.abs(k), np.abs(k + rr * .55))
            rank = np.minimum(rank, np.maximum(k, q - rr))
        rank = np.hypot(np.maximum(rank, 0), r - .775) - .022
        rank = np.maximum(rank, np.maximum(np.maximum(1.12 - y, y - ob), z - 2.1))
        d = smin(smin(wand, rand, .02), rank, .008)
        boden = np.maximum(np.maximum(r - .74, np.abs(y - 1.13) - .045), z - 2.15)
        d = smin(d, boden, .02)
        d = smin(d, kapsel(m, V3(0, .92, 1.62), V3(1.10, .92, 1.62), .075, .075), .02)                              # Achse
        d = smin(d, kasten(m, V3(.45, 1.02, 1.62), (.06, .12, .22), .02), .02)
        # Griffbügel: vom vorderen Rand geschwungen nach hinten hoch und als Schlaufe zurück
        B = [V3(.74, 1.56, 1.25), V3(.75, 1.78, 1.62), V3(.76, 2.20, 1.92), V3(.76, 2.68, 2.12), V3(.76, 3.02, 2.24), V3(.76, 3.14, 2.34), V3(.76, 3.08, 2.45), V3(.76, 2.82, 2.46), V3(.76, 2.30, 2.30), V3(.76, 1.80, 2.16), V3(.76, 1.30, 2.06)]
        d = kette(d, m, B, [.060, .055, .050, .046, .044, .046, .046, .046, .050, .055, .060], .015)
        # Haltebügel vorn für Ariadne und Dionysos
        d = kette(d, m, [V3(.60, 2.18, .72), V3(.62, 2.52, .62), V3(.60, 2.72, .60), V3(.52, 2.78, .58), V3(.44, 2.70, .54), V3(.42, 2.20, .50)], [.036] * 6, .012)
        # Gänsehälse am Heck
        d = kette(d, m, [V3(.62, 1.10, 1.95), V3(.70, 1.18, 2.35), V3(.76, 1.50, 2.62), V3(.80, 1.92, 2.70), V3(.82, 2.16, 2.80), V3(.83, 2.20, 2.93)], [.095, .100, .090, .072, .060, .070], .03)
        # Deichsel, Joch und Zapfenknäufe
        d = kette(d, p, [V3(0, 1.02, 1.0), V3(0, 1.00, .3), V3(0, 1.22, -.40), V3(0, 1.40, -.86)], [.075, .070, .062, .050], .02)
        d = smin(d, kapsel(m, V3(0, 1.46, -.52), V3(1.52, 1.50, -.30), .045, .040), .02)
        for q in (.0, .92, 1.56):
            c = m - V3(q, 1.50, -.62 if q < .5 else -.44 if q < 1 else -.30)
            w = np.arctan2(c[:, 0], c[:, 1])
            d = smin(d, ell(c, V3(0, 0, 0), V3(.080, .080, .115)) - .012 * np.abs(np.sin(w * 4 + 40 * c[:, 2]) * np.sin(w * 4 - 40 * c[:, 2])), .012)
        return d


def zuegel(g):
    """Zügel von der linken Hand des Dionysos zu den Riemen der vier Tiere"""
    h = np.array([.45 - .080 * 3.72, 1.15 + .590 * 3.72, 1.30 - .150 * 3.72])
    for J in TIERE:
        e = np.array(J['brust']) * .45 + np.array(J['nacken']) * .55 + V3(-math.copysign(.20, J['kopf'][0]), .04, .06)
        t = np.linspace(0, 1, 7)[:, None]
        P = h + (e - h) * t - V3(0, .16, 0) * (4 * t * (1 - t))
        g.tube(BRONZE, [tuple(q + V3(0, YQ, MZ)) for q in P], .016, 5, ash=0, age=.4)


def bau():
    g = Geo()
    tambour(g)
    for i, J in enumerate(TIERE):
        # die äußeren Tiere überragen die inneren deutlich
        k = 1.12 if i in (0, 3) else 1.0
        koerper(g, 'panther%d' % i, Panther(J), .0115, 5500, orte=[lambda V, N, k=k: (V * k + V3((1 - k) * 1.0 * (1 if V[:, 0].mean() > 0 else -1), YQ, MZ), N)])
    koerper(g, 'dionysos', Gross(Dionysos(), 3.72, (.45, 1.15, 1.30), .10), .0125, 8000)
    koerper(g, 'ariadne', Gross(Ariadne(), 3.52, (-.45, 1.15, 1.38), -.06), .0125, 8000)
    wagen(g)
    if not lmlib.GROB:
        zuegel(g)
    nische(g)
    kapitelle(g)
    koerper(g, 'zapfen', Zapfen(), .014, 3000, 'Stone', .45, 0, [lambda V, N, s=s: (V * .66 + V3(s * 4.2, Y2 + 1.64, ZF + .55), N) for s in (-1, 1)])
    return g


def strahler():
    """dieselben Strahler wie am Haus, damit die Bildhauerarbeiten nachts zur Wand passen"""
    import semperoper
    return semperoper.strahler()
