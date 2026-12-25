"""Bauplastik der Sächsischen Staatskanzlei als Abstandsfelder: Portallöwen, Wappen, Kartuschen, Masken, Giebelrelief, Kronen und Kupferaufsätze.

Bauweise wie figuren_dk.py: Maße in Metern, Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0.
Vorbild sind die Fotos des Portals, des Giebels und der Nordrisalite; was dort nur als Umriss erkennbar ist, ist frei ergänzt.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, rot_x, rot_y, rot_z, grat, Heiliger
from figuren_alt import Loewenmaske
from figuren_nm import linie, spirale, R_, Frucht
from figuren_co import glatt, blatt, traube, laub, bogen
from figuren_ku import _teil, _tuch
from figuren_jp import Relief, _muschel, _m, _krone_
from figuren_dk import cherub
import figuren_fein  # noqa: F401  (meldet die Königskrone des Kronentors an)
from figuren import FIGUREN

PI = math.pi


# ---------------------------------------------------------------- Bausteine
def gesicht(p, h, frau=False):
    """überlebensgroßes Gesicht ohne Haar: Kinn bei .16 h, Scheitel bei .90 h; für Untersicht kräftig modelliert"""
    g = p / h
    m = np.stack([np.abs(g[:, 0]), g[:, 1], g[:, 2]], 1)
    k = ell(g, V3(0, .53, -.12), V3(.232, .37, .28) if frau else V3(.255, .37, .29))
    k = smin(k, ell(g, V3(0, .235, -.30), V3(.085, .070, .080)), .05)                                   # Kinn
    k = smin(k, kapsel(g, V3(0, .640, -.375), V3(0, .465, -.445), .030, .046 if frau else .054), .03)       # Nase
    k = smin(k, ell(m, V3(.042, .455, -.415), V3(.030, .024, .034)), .015)
    k = smin(k, kapsel(m, V3(.035, .660, -.385), V3(.200, .690, -.275), .026 if frau else .038, .020), .028)  # Brauen
    k = smin(k, ell(m, V3(.135, .455, -.295), V3(.080, .075, .060)), .035)                                # Wangen
    k = smax(k, -ell(m, V3(.108, .590, -.385), V3(.060, .036, .050)), .014)
    k = np.minimum(k, ell(m, V3(.106, .588, -.342), V3(.040, .030, .034)))
    k = smin(k, np.maximum(np.abs(np.hypot((m[:, 0] - .106) / .060, (m[:, 1] - .588) / .034) - 1) * .036 - .008, np.abs(m[:, 2] + .345 - .5 * np.abs(m[:, 0] - .09)) - .030), .008)
    k = smin(k, ell(g, V3(0, .368, -.385), V3(.080, .019, .036)), .010)                                   # Lippen
    k = smin(k, ell(g, V3(0, .328, -.380), V3(.064, .023, .038)), .010)
    k = smax(k, -kapsel(m, V3(0, .349, -.425), V3(.080, .347, -.380), .0075), .006)
    return k * h


def straehnen(m, L, k=58, tief=.014):
    """Bündel gewellter Haarsträhnen L = [(a, e, r0, r1)] in den gespiegelten Koordinaten m"""
    d = np.full(len(m), 9.0)
    st = np.sin(m[:, 0] * k + 2.4 * np.sin(m[:, 1] * k * .27)) * tief
    for a, e, r0, r1 in L:
        d = smin(d, kapsel(m, V3(*a), V3(*e), r0, r1) - st, .02)
    return d


def rolle(m, P, r0, r1, z, fl=1.0, ende=None, kerbe=.0):
    """Rollwerkband entlang P, am Ende auf Wunsch zur Schnecke ende = (cx, cy, r, a0, dreh) eingerollt"""
    d = linie(m, glatt(P), r0, r1, z, fl)
    if kerbe:
        d = smax(d, -linie(m, glatt(P), r0 * .34, r1 * .34, z - r0 * fl * 1.05, fl), .008)
    if ende:
        cx, cy, r, a0, dr = ende
        d = smin(d, linie(m, spirale(cx, cy, r, a0, dr, 18), r1 * .9, r1 * .42, z - r0 * .12, fl), .010)
        d = smin(d, ell(m, V3(cx, cy, z), V3(r * .55, r * .55, r0 * fl * .9)), .015)
        d = smin(d, ell(m, V3(cx, cy, z - r0 * fl * .8), V3(r * .24, r * .24, r * .24)), .008)
    return d


def oval(p, cy, a, b, z, dick, cx=0.0):
    """gewölbter ovaler Schildkörper"""
    x, y = (p[:, 0] - cx) / a, (p[:, 1] - cy) / b
    r = np.hypot(x, y)
    return np.maximum((r - 1) * min(a, b) * .85, np.abs(p[:, 2] - z + dick * .9 * (1 - np.clip(r, 0, 1) ** 2)) - dick * .55)


# ---------------------------------------------------------------- Portal
_LM = Loewenmaske()


def _loewe(p):
    """Löwenkopf vor dem Pfeiler, die Mähne fällt bis auf das Zahngesims"""
    m = _m(p)
    g = .92
    q = (p - V3(0, .30, -.05)) / g
    d = np.full(len(p), 9.0)
    nah = np.all((q > _LM.lo - .06) & (q < _LM.hi + .06), 1)
    d[nah] = _LM(q[nah]) * g
    qm = _m(q)
    d = smin(d, kapsel(qm, V3(.030, .735, -.330), V3(.060, .860, -.240), .024, .020) * g, .02)                # Stirnfalten
    d = smin(d, ell(qm, V3(.106, .628, -.318), V3(.030, .021, .024)) * g, .004)                              # Augäpfel
    d = smin(d, kapsel(qm, V3(.02, .29, -.33), V3(.02, .20, -.27), .040, .020) * g, .02)                       # Kinnbart
    L = [((x0, y0, -.12), (x1, .06 + .05 * (i % 2), -.10 - .02 * (i % 3)), .085, .050) for i, (x0, y0, x1) in enumerate(((.38, .62, .35), (.30, .48, .25), (.20, .40, .15), (.10, .36, .05)))]
    d = smin(d, straehnen(m, L, 62, .016), .03)
    d = smin(d, kasten(p, V3(0, .72, .0), (.41, .70, .05), .01), .02)
    d = smin(d, kasten(p, V3(0, 1.38, -.06), (.43, .05, .10), .015), .01)
    d = smin(d, linie(m, [(.0, 1.26), (.40, 1.26)], .035, .035, -.07), .015)
    d = np.maximum(d, np.abs(p[:, 0]) - .475)
    return np.maximum(d, p[:, 2] - .02)


def _wappen(p):
    """ovales sächsisches Wappen in Rollwerk über der Tür"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    d = oval(p, .64, .285, .375, -.17, .12)
    vorn = z + .17 + .108 * (1 - np.clip(np.hypot(x / .285, (y - .64) / .375), 0, 1) ** 2) + .066
    innen = np.hypot(x / .255, (y - .64) / .345) - 1
    # Balken und schräger Rautenkranz
    d = np.minimum(d, np.maximum(np.maximum(innen * .25, np.abs(vorn) - .013), np.abs(np.arcsin(np.sin((y - .64) * PI / .078))) * .078 / PI - .020))
    t = (x + (y - .64) * .85) / 1.31
    l = (-(x * .85) + (y - .64)) / 1.31
    d = smin(d, np.maximum(np.maximum(innen * .25, np.abs(vorn + .010) - .020), np.abs(t) - .040 - .022 * np.abs(np.sin(l * PI / .125))), .005)
    d = smin(d, np.maximum(np.abs(np.hypot(x / .300, (y - .64) / .392) - 1) * .30 - .028, np.abs(z + .17) - .060), .01)
    d = smin(d, rolle(m, [(.0, 1.10), (.16, 1.15), (.30, 1.10), (.36, .96)], .060, .052, -.15, 1.0, (.33, .88, .095, 1.2, -6.5), .5), .012)
    d = smin(d, rolle(m, [(.36, .92), (.40, .74), (.37, .54), (.30, .36), (.18, .22)], .055, .050, -.12, 1.0, (.27, .20, .085, 2.6, 6.5), .5), .012)
    d = smin(d, rolle(m, [(.0, .13), (.12, .16), (.20, .22)], .060, .045, -.14), .012)
    d = smin(d, _muschel(p, (0, 1.06), .19, -.20, 7, 1), .010)
    d = smin(d, blatt(m, (.0, .22), (.02, .0), .07, -.18, .035, 3), .012)
    d = smin(d, np.maximum(np.hypot(x / .37, (y - .62) / .50) - 1, np.abs(z) - .07) * .5, .02)
    return np.maximum(d, z - .02)


def _torfeld(p):
    """getriebenes Zierfeld der Metalltür: drei gerahmte Felder mit Rankenwerk"""
    m = _m(p)
    d = np.full(len(p), 9.0)
    M = [(0, .08), (.40, .08), (.40, .50), (.24, .56), (0, .58)]
    d = np.minimum(d, linie(m, M, .017, .017, -.012, .9))
    S = [(.50, .08), (.72, .08), (.72, .36), (.62, .46), (.50, .49), (.50, .08)]
    d = np.minimum(d, linie(m, S, .017, .017, -.012, .9))
    for c, r, a, w in (((.10, .22), .085, -1.6, 7.0), ((.27, .20), .075, 2.6, -6.5), ((.28, .40), .070, .4, 6.5), ((.61, .19), .070, -1.4, 6.5), ((.61, .35), .055, 1.4, -6.0)):
        d = smin(d, linie(m, spirale(*c, r, a, w, 14), .017, .008, -.018, .9), .006)
    for a, e, b in (((.02, .10), (.02, .30), .045), ((.05, .36), (.16, .50), .040), ((.02, .32), (.02, .53), .050), ((.18, .30), (.34, .30), .035), ((.55, .27), (.68, .27), .032)):
        d = smin(d, blatt(m, a, e, b, -.014, .014, 4), .006)
    d = smin(d, _muschel(p, (0, .26), .12, -.03, 7, 1, .2, .012), .006)
    return np.maximum(d, p[:, 2] - .015)


# ---------------------------------------------------------------- Kartuschen und Gehänge
def _kartusche(p):
    """Rollwerkkartusche im Giebel der Mittelachse, Fruchtgehänge beiderseits des Fensterbogens"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    d = oval(p, 1.02, .50, .40, -.24, .20)
    d = smin(d, kapsel(p, V3(-.40, 1.03, -.36), V3(.40, 1.03, -.36), .030), .03)
    d = smin(d, np.maximum(np.abs(np.hypot(x / .53, (y - 1.02) / .43) - 1) * .45 - .045, np.abs(z + .20) - .11), .015)
    d = smin(d, rolle(m, [(.0, 1.52), (.18, 1.56), (.34, 1.50)], .085, .075, -.24, 1.0, (.40, 1.40, .15, 1.6, -6.8), .5), .015)
    d = smin(d, rolle(m, [(.50, 1.40), (.66, 1.26), (.70, 1.02), (.62, .78)], .080, .070, -.18, 1.0, (.55, .70, .13, .5, -6.6), .5), .015)
    d = smin(d, rolle(m, [(.0, .50), (.20, .52), (.42, .62)], .080, .060, -.22, 1.0), .015)
    d = smin(d, ell(p, V3(0, 1.52, -.30), V3(.13, .11, .13)), .03)
    d = smin(d, _muschel(p, (0, 1.50), .24, -.24, 7, 1), .012)
    for i, (cx, cy, r) in enumerate(((.68, .50, .22), (.88, .32, .19), (1.02, .14, .14))):
        f = Frucht(40 + i, (cx, cy, .0), r, 9, 5)
        d = _teil(d, m, (cx - r * 1.5, cy - r * 1.5, -.34), (cx + r * 1.5, cy + r * 1.5, .05), f, .012)
    d = smin(d, laub(m, [(.56, .66), (.80, .46), (1.06, .10)], .30, .085, 5, -.10, 11), .010)
    d = smin(d, np.maximum(np.hypot(x / .66, (y - 1.03) / .56) - 1, np.abs(z) - .12) * .5, .02)
    return np.maximum(d, z - .02)


def _fensterkart(p):
    """liegende Kartusche über den Fenstern der Flügel: Schild, Voluten und Lorbeerzweige"""
    m = _m(p)
    d = oval(p, .46, .21, .25, -.12, .10)
    d = smin(d, np.maximum(np.abs(np.hypot(p[:, 0] / .235, (p[:, 1] - .46) / .275) - 1) * .23 - .026, np.abs(p[:, 2] + .10) - .055), .01)
    d = smin(d, rolle(m, [(.0, .80), (.12, .83), (.22, .78)], .048, .044, -.12, 1.0, (.27, .70, .082, 1.5, -6.6), .5), .010)
    d = smin(d, rolle(m, [(.30, .62), (.33, .44), (.27, .26)], .044, .040, -.09, 1.0, (.33, .20, .078, 2.4, 6.6), .5), .010)
    d = smin(d, rolle(m, [(.0, .13), (.14, .14), (.26, .20)], .046, .040, -.11), .010)
    d = smin(d, _muschel(p, (0, .77), .125, -.14, 7, 1), .008)
    d = smin(d, linie(m, glatt([(.32, .38), (.48, .40), (.62, .30), (.72, .12)]), .026, .014, -.05), .008)
    d = smin(d, laub(m, glatt([(.34, .38), (.48, .40), (.62, .30), (.72, .12)]), .19, .048, 9, -.06, 11), .008)
    for c in ((.47, .33), (.60, .24), (.52, .44)):
        d = np.minimum(d, ell(m, V3(*c, -.10), V3(.028, .028, .028)))
    d = smin(d, np.maximum(np.hypot(p[:, 0] / .31, (p[:, 1] - .46) / .36) - 1, np.abs(p[:, 2]) - .05) * .3, .015)
    return np.maximum(d, p[:, 2] - .02)


def _gehaenge(p):
    """senkrechtes Fruchtgehänge, Kachel von 1,42 m: oben und unten läuft der Stiel durch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = kapsel(p, V3(0, -.2, -.03), V3(0, 1.62, -.03), .070) - .010 * np.sin(y * 2 * PI * 9 / 1.42 + x * 30)
    for i, (cx, cy, r) in enumerate(((.02, .20, .23), (-.03, .56, .21), (.03, .92, .23), (-.02, 1.22, .19))):
        d = _teil(d, p, (-.32, cy - r * 1.4, -.30), (.32, cy + r * 1.4, .05), Frucht(70 + i, (cx, cy, .0), r, 11, 6), .010)
    for i in range(22):
        s = 1 if i % 2 else -1
        y0 = -.02 + 1.40 * i / 22
        d = smin(d, blatt(p, (s * .04, y0), (s * (.27 - .04 * (i % 3)), y0 + .15 + .04 * (i % 4)), .066, -.06 - .03 * (i % 3), .024, 4), .008)
    return np.maximum(np.maximum(d, z - .02), np.maximum(-y, y - 1.42))


# ---------------------------------------------------------------- Masken
def _greis(p):
    """bärtige Maske am Schlussstein der Erdgeschossfenster"""
    h = .94
    q = p - V3(0, .035, -.02)
    m = _m(q) / h
    d = gesicht(q, h)
    B = [((.045, .415, -.41), (.165, .335, -.33), .036, .030), ((.05, .30, -.36), (.035, .02, -.30), .062, .030), ((.11, .29, -.33), (.12, .0, -.25), .062, .034), ((.18, .36, -.27), (.20, .05, -.20), .070, .034),
         ((.225, .52, -.19), (.27, .20, -.15), .060, .040), ((.235, .72, -.17), (.285, .46, -.13), .055, .045)]
    d = smin(d, straehnen(m, B, 66, .015) * h, .018)
    K = [((.03, .86, -.30), (.16, .80, -.29), .050, .040), ((.14, .87, -.24), (.25, .72, -.19), .055, .040), ((.02, .95, -.20), (.20, .92, -.14), .065, .050)]
    d = smin(d, straehnen(m, K, 70, .014) * h, .018)
    d = smin(d, np.maximum(np.abs(p[:, 0]) - .31 - .04 * np.clip(p[:, 1], 0, 1), np.maximum(-p[:, 1], p[:, 1] - .99)) * .8 + np.maximum(0, -.05 - p[:, 2]), .02)
    return np.maximum(d, p[:, 2] - .02)


def _laubmann(p):
    """jugendliche Maske in Blattwerk"""
    h = .90
    q = p - V3(0, .06, -.02)
    d = gesicht(q, h)
    for i, (a, l, b) in enumerate(((1.57, .30, .10), (1.10, .33, .11), (.62, .30, .10), (.10, .28, .09), (-.45, .27, .09), (-1.05, .26, .09), (-1.57, .20, .08))):
        m = _m(p)
        o = np.array([.17 * math.cos(a), .50 + .27 * math.sin(a)])
        d = smin(d, blatt(m, o, o + l * np.array([math.cos(a) * .78, math.sin(a)]), b, -.17 + .02 * (i % 2), .035, 5), .012)
    m = _m(q) / h
    d = smin(d, straehnen(m, [((.02, .86, -.30), (.19, .76, -.27), .050, .040), ((.21, .74, -.22), (.25, .42, -.17), .050, .038)], 64, .014) * h, .018)
    d = smin(d, np.maximum(np.abs(p[:, 0]) - .31 - .04 * np.clip(p[:, 1], 0, 1), np.maximum(-p[:, 1], p[:, 1] - .99)) * .8 + np.maximum(0, -.05 - p[:, 2]), .02)
    return np.maximum(d, p[:, 2] - .02)


def _schlusskopf(p):
    """gekrönter Frauenkopf am Scheitel des Bogenfensters, das Haar fällt in Locken auf den Schlussstein"""
    h = 1.06
    q = p - V3(0, .16, -.12)
    m = _m(p)
    d = gesicht(q, h, True)
    H = [((.03, 1.13, -.36), (.24, .98, -.32), .070, .065), ((.24, .98, -.31), (.32, .70, -.24), .080, .075), ((.32, .70, -.22), (.29, .42, -.20), .080, .070), ((.29, .42, -.20), (.36, .18, -.16), .070, .055),
         ((.36, .90, -.20), (.44, .56, -.15), .070, .070), ((.44, .56, -.14), (.42, .22, -.12), .070, .045)]
    d = smin(d, straehnen(m, H, 44, .018), .022)
    for c, r, a, w in (((.38, .16, -.18), .10, 2.2, 6.4), ((.47, .30, -.13), .08, 1.0, -6.2)):
        d = smin(d, linie(m, spirale(c[0], c[1], r, a, w, 14), .036, .016, c[2]), .012)
    for a, e, b in (((.16, 1.10), (.42, 1.30), .09), ((.26, 1.00), (.54, 1.08), .085), ((.30, .84), (.55, .84), .075)):
        d = smin(d, blatt(m, a, e, b, -.24, .034, 5), .012)
    d = np.minimum(d, _krone_(p, V3(0, 1.10, -.27), .29, .66, .40, .125))
    b = .42 + .13 * np.clip(p[:, 1] / 1.6, 0, 1)
    d = smin(d, np.maximum(np.maximum(np.abs(p[:, 0]) - b, np.maximum(-p[:, 1], p[:, 1] - 1.62)), np.abs(p[:, 2]) - .10) * .9, .02)
    d = smin(d, kapsel(p, V3(0, .02, -.10), V3(0, .34, -.16), .13, .15), .05)
    d = smin(d, blatt(m, (.0, .20), (.24, .02), .09, -.22, .04, 4), .015)
    return np.maximum(d, p[:, 2] - .02)


# ---------------------------------------------------------------- Reliefs
def _giebelgrund(p):
    """Laubwerk über und unter dem Ovalfenster, wehende Mäntel an den Rändern"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = np.full(len(p), 9.0)
    for s in (1, -1):
        m = p * V3(s, 1, 1)
        A = glatt([(2.10, 2.86), (1.55, 3.22), (.90, 3.42), (.0, 3.50)])
        d = _teil(d, m, (-.10, 2.75, -.36), (2.35, 3.80, .05), lambda q, s=s: smin(linie(q, A, .05, .05, -.10), laub(q, A, .46, .150, 21 + s, -.13, 21), .012), .01)
        for j, (Q, l, n) in enumerate((([(2.45, 2.62), (2.15, 3.02), (1.60, 3.44), (1.00, 3.62)], .40, 13), ([(2.05, 2.92), (1.40, 3.14), (.70, 3.24), (.0, 3.24)], .36, 14), ([(1.20, 3.60), (.60, 3.68), (.0, 3.70)], .30, 9))):
            d = _teil(d, m, (-.10, 2.45, -.32), (2.75, 3.84, .05), lambda q, Q=Q, l=l, n=n, j=j, s=s: laub(q, glatt(Q), l, l * .33, 121 + 7 * j + s, -.07, n), .012)
        d = _teil(d, m, (-.10, 2.75, -.50), (2.35, 3.80, .05), lambda q, s=s: np.minimum(np.minimum(Frucht(31 + s, (.42, 3.44, -.14), .24, 9, 0)(q), Frucht(33 + s, (1.18, 3.32, -.14), .24, 9, 0)(q)), Frucht(35 + s, (1.82, 3.05, -.12), .20, 8, 0)(q)), .01)
        B = glatt([(2.30, .10), (1.75, .16), (1.25, .10)])
        d = _teil(d, m, (.70, .0, -.30), (2.60, .70, .05), lambda q, s=s: laub(q, B, .40, .11, 25 + s, -.10, 9), .01)
        # hinter der Schulter aufgewehter Mantel, außen lang herabfallend
        for P, r0, r1, zz in (([(2.75, 2.62), (3.02, 2.95), (3.34, 3.02), (3.46, 2.70)], .10, .07, -.12), ([(2.80, 2.45), (3.10, 2.68), (3.36, 2.55), (3.42, 2.05)], .10, .08, -.13), ([(3.40, 2.75), (3.45, 1.90), (3.36, 1.00), (3.42, .15)], .09, .08, -.09),
                              ([(3.22, 2.40), (3.28, 1.60), (3.20, .80), (3.26, .10)], .09, .07, -.11)):
            d = smin(d, linie(m, glatt(P), r0, r1, zz), .02)
    return d


def _bote(seed, s):
    """stehende Gewandfigur, die einen Zweig zum Fenster hin hebt"""
    if s > 0:
        return Heiliger(seed, 1, kopf='locken', mantel=1, armr=(V3(.17, .61, -.05), V3(.09, .52, -.15)), arml=(V3(-.185, .70, -.10), V3(-.225, .86, -.17)), schritt=.10, dreh=-.12)
    return Heiliger(seed, -1, kopf='locken', mantel=-1, armr=(V3(.185, .68, -.10), V3(.235, .80, -.17)), arml=(V3(-.17, .61, -.05), V3(-.09, .54, -.15)), schritt=.10, dreh=.12)


def _giebelfeld(p):
    d = _giebelgrund(p)
    x, y = np.abs(p[:, 0]), p[:, 1]
    d = np.maximum(d, y - np.interp(x, [0, 3.1, 3.5], [3.84, 3.52, 2.84]))
    return np.maximum(d, x - 3.48)


class Giebelrelief(Relief):
    def __call__(self, p):
        d = super().__call__(p)                              # das Fenster samt Rahmen bleibt frei
        return np.maximum(d, (1 - np.hypot(p[:, 0] / 2.27, (p[:, 1] - 1.58) / 1.46)) * 1.3)


def _fensterrelief(p):
    """Relief um das kleine Fenster über den Seitenachsen: zwei Kinderköpfe mit Fruchtgehängen, darunter Rollwerk"""
    m = _m(p)
    d = np.full(len(p), 9.0)
    for s in (1, -1):
        q = p * V3(s, 1, 1)
        d = _teil(d, q, (.62, 1.25, -.36), (1.32, 1.96, .05), lambda r, s=s: cherub(r, (.93, 1.62, -.14), 2.15, .05, .35 * s, .06, 1.0 + s), .01)
        d = _teil(d, q, (.60, .10, -.32), (1.34, 1.40, .05), lambda r, s=s: np.minimum(np.minimum(Frucht(51 + s, (.93, 1.08, 0), .23, 10, 5)(r), Frucht(54 + s, (.88, .70, 0), .20, 9, 5)(r)), Frucht(57 + s, (.82, .38, 0), .16, 8, 4)(r)), .012)
    d = smin(d, rolle(m, [(.70, 1.84), (.92, 1.93), (1.14, 1.86)], .050, .045, -.09, 1.0, (1.19, 1.74, .085, 1.4, -6.4), .4), .012)
    d = smin(d, rolle(m, [(.0, .74), (.26, .78), (.50, .68)], .055, .050, -.11, 1.0, (.52, .56, .10, 1.4, -6.5), .5), .012)
    d = smin(d, rolle(m, [(.0, .16), (.28, .14), (.50, .24)], .055, .050, -.10, 1.0, (.50, .36, .10, -1.2, 6.5), .5), .012)
    d = smin(d, np.maximum(np.maximum(np.abs(p[:, 0]) - .44, np.abs(p[:, 1] - .45) - .25), np.abs(p[:, 2]) - .07 - .03 * np.cos(p[:, 0] * 3)) * .9, .02)
    d = smin(d, laub(m, [(.62, .30), (.80, .16), (1.10, .10)], .24, .065, 61, -.06, 6), .01)
    d = smin(d, laub(m, [(.98, 1.44), (.94, .90), (.86, .30)], .30, .085, 62, -.06, 13), .01)
    # gemeinsamer Reliefgrund, am Rand unregelmäßig ausgekehlt
    gr = np.maximum(np.abs(p[:, 0]) - 1.27 + .035 * np.sin(p[:, 1] * 14), np.maximum(.06 - p[:, 1], p[:, 1] - 1.90 + .03 * np.sin(p[:, 0] * 11)))
    d = smin(d, np.maximum(gr, np.abs(p[:, 2]) - .045) * .9, .015)
    d = np.maximum(d, np.minimum(.60 - np.abs(p[:, 0]), .49 - np.abs(p[:, 1] - 1.36)))
    return np.maximum(d, p[:, 2] - .02)


def _namensfeld(p):
    """flaches Laubwerk hinter dem vergoldeten Namenszug"""
    m = _m(p)
    d = np.full(len(p), 9.0)
    for i, (P, l, b, n) in enumerate((([(.10, .10), (.70, .14), (1.25, .12), (1.62, .07)], .30, .085, 11), ([(.12, .38), (.60, .42), (1.02, .34), (1.30, .22)], .30, .085, 9), ([(.10, .70), (.48, .78), (.80, .62)], .30, .085, 7),
                                      ([(.08, 1.05), (.40, 1.16), (.62, 1.02)], .28, .080, 6), ([(.05, 1.35), (.30, 1.40), (.50, 1.36)], .22, .070, 4))):
        d = smin(d, linie(m, glatt(P), .024, .014, -.025), .008)
        d = smin(d, laub(m, glatt(P), l, b, 81 + i, -.035, n), .008)
    x, y = np.abs(p[:, 0]), p[:, 1]
    d = np.maximum(d, x - np.interp(y, [0, .28, .62, 1.05, 1.5], [1.86, 1.72, 1.28, .82, .74]))
    return np.maximum(np.maximum(d, p[:, 2] - .02), y - 1.52)


def _bogenstab(p):
    """Lorbeerstab auf der Archivolte der Mittelachse; Nullpunkt ist die Mitte des Bogens in Kämpferhöhe"""
    m = _m(p)
    P = np.array(bogen(0, 0, 3.30, 3.24, 14, 75, 30))
    d = linie(m, P, .085, .085, .0)
    d = d - .010 * np.sin(np.arctan2(m[:, 1], m[:, 0]) * 60)
    for i in range(6):
        k = P[i * 5:(i + 1) * 5 + 1]
        lo, hi = k.min(0) - .16, k.max(0) + .16
        d = _teil(d, m, (lo[0], lo[1], -.26), (hi[0], hi[1], .05), lambda q, k=k, i=i: laub(q, k, .20, .055, 90 + i, -.07, 11), .010)
        c = P[min(29, i * 5 + 2)]
        for e in (-.07, .0, .07):
            d = _teil(d, m, (c[0] - .2, c[1] - .2, -.26), (c[0] + .2, c[1] + .2, .05), lambda q, c=c, e=e: ell(q, V3(c[0] + e, c[1] - e * .8, -.115 - .02 * (e == 0)), V3(.045, .045, .045)), .006)
        c = P[i * 5]
        t = np.array([-c[1], c[0]]) / np.linalg.norm(c)
        s = np.abs((m[:, 0] - c[0]) * t[0] + (m[:, 1] - c[1]) * t[1]) - .035
        d = np.minimum(d, np.maximum(s, linie(m, P[max(0, i * 5 - 1):i * 5 + 2], .112, .112, .0)))
    return np.maximum(d, p[:, 2] - .02)


# ---------------------------------------------------------------- Ostgiebel, Kronen, Kupfer
def _ovalkranz(p):
    """Laub- und Fruchtkranz um das Ovalfenster des Ostgiebels; Mitte bei 0"""
    q = np.stack([np.abs(p[:, 0]), np.abs(p[:, 1]), p[:, 2]], 1)
    P = np.array(bogen(0, 0, 1.74, 1.20, -4, 94, 26))
    d = linie(q, P, .10, .10, -.02)
    d = smin(d, laub(q, P, .36, .110, 14, -.10, 22), .010)
    for i, k in enumerate((2, 8, 14, 20)):
        c = P[k]
        d = _teil(d, q, (c[0] - .28, c[1] - .28, -.28), (c[0] + .28, c[1] + .28, .05), Frucht(15 + i, (c[0], c[1], .0), .17, 8, 0), .01)
    m = _m(p)
    d = smin(d, rolle(m, [(.0, 1.26), (.26, 1.32), (.50, 1.22)], .080, .065, -.13, 1.0, (.54, 1.10, .12, 1.3, -6.5), .5), .012)
    d = smin(d, _muschel(p, (0, 1.12), .30, -.16, 9, 1), .012)
    d = np.maximum(d, (1 - np.hypot(p[:, 0] / 1.52, p[:, 1] / .97)) * .9)
    return np.maximum(d, p[:, 2] - .02)


def _giebelrolle(p):
    """Voluten, die vom Kronensockel auf den geschweiften Ostgiebel herablaufen"""
    m = _m(p)
    d = rolle(m, [(.66, .82), (.86, .56), (1.12, .22), (1.46, -.10), (1.80, -.30)], .150, .120, -.12, 1.3, (1.86, -.50, .23, 1.5, -7.0), .5)
    d = smin(d, rolle(m, [(.70, .80), (.88, .88), (1.02, .78)], .090, .070, -.14, 1.3, (.98, .68, .12, .8, -6.4), .5), .02)
    d = smin(d, blatt(m, (1.00, .42), (1.62, .20), .13, -.24, .045, 5), .015)
    d = smin(d, blatt(m, (.78, .62), (1.24, .62), .11, -.24, .045, 5), .015)
    d = smin(d, linie(m, glatt([(.70, .10), (.40, -.02), (.0, -.06)]), .09, .11, -.20), .02)
    d = smin(d, laub(m, glatt([(.70, .10), (.40, -.02), (.0, -.06)]), .22, .07, 16, -.26, 6), .012)
    return np.maximum(d, p[:, 2] - .30)


def _krone(p):
    """steinerne Königskrone auf Kissen, für die Untersicht kräftig"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = _krone_(p, V3(0, .10, 0), .43, 1.16, .42, .125)
    r = np.hypot(x, z)
    a = np.arctan2(x, z)
    k = np.maximum(np.maximum(np.abs(x), np.abs(z)) - .47, np.abs(y - .07) - .075) - .02 - .012 * np.sin(a * 16)
    d = smin(d, k * .8, .02)
    for sx in (-1, 1):
        for sz in (-1, 1):
            d = smin(d, ell(p, V3(sx * .46, .05, sz * .46), V3(.075, .085, .075)), .02)
    return d


def _medaillon(p):
    """ovales Schild aus Kupferblech mit seitlichen Schnecken"""
    m = _m(p)
    d = oval(p, .40, .24, .30, -.13, .14)
    d = smin(d, np.maximum(np.abs(np.hypot(p[:, 0] / .27, (p[:, 1] - .40) / .33) - 1) * .27 - .030, np.abs(p[:, 2] + .10) - .070), .01)
    d = smin(d, rolle(m, [(.0, .77), (.16, .78), (.30, .70)], .055, .050, -.08, 1.3, (.35, .60, .10, 1.4, -6.5), .5), .012)
    d = smin(d, rolle(m, [(.36, .50), (.33, .32), (.36, .18)], .055, .050, -.06, 1.3, (.41, .12, .095, 2.6, 6.5), .5), .012)
    d = smin(d, rolle(m, [(.0, .05), (.20, .05), (.34, .08)], .055, .050, -.08, 1.3), .012)
    d = smin(d, np.maximum(np.hypot(p[:, 0] / .38, (p[:, 1] - .38) / .40) - 1, np.abs(p[:, 2] - .02) - .09) * .35, .02)
    return np.maximum(d, p[:, 2] - .10)


def _aufsatz(p):
    """gedrungener Kupferaufsatz der Attika: vier Schnecken um eine Muschel, oben Blattwerk; beidseitig, Mitte bei z = .33"""
    q = np.stack([np.abs(p[:, 0]), p[:, 1], -np.abs(p[:, 2] - .33)], 1)
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    d = kasten(q, V3(0, .46, 0), (.42, .40, .27), .06)
    for cx, cy, r, b, a, w in ((.44, .80, .25, .33, .6, -9.0), (.42, .22, .21, .34, -.6, 9.0)):
        h = np.hypot(x - cx, y - cy)
        t = np.arctan2(y - cy, x - cx)
        d = smin(d, np.maximum(h - r, -z - b - .045 * np.cos(h / r * 9.5 - t * np.sign(w))) * .85, .02)
        d = smin(d, ell(q, V3(cx, cy, -b - .02), V3(.055, .055, .06)), .01)
    d = smin(d, _muschel(q, (0, .30), .42, -.30, 9, 1, .22, .05), .015)
    d = smin(d, kapsel(q, V3(0, 1.00, 0), V3(.34, .98, 0), .13, .11) - .012 * np.sin(x * 60), .03)
    for a, e in (((.0, .92), (.0, 1.20)), ((.12, .94), (.28, 1.17))):
        d = smin(d, blatt(q, a, e, .10, -.10, .10, 4), .02)
    d = smin(d, kasten(q, V3(0, .04, 0), (.56, .05, .38), .015), .01)
    return d


class Gestreckt:
    """vorhandene Figur mit eigenen Maßstäben in Breite, Höhe und Tiefe"""

    def __init__(self, f, m, tris=None, nz=None):
        self.f, self.m = f, V3(*m)
        self.lo, self.hi = f.lo * self.m, f.hi * self.m
        if tris:
            self.tris, self.nz = tris, nz

    def __call__(self, p):
        return self.f(p / self.m) * self.m.min()


FIG = {'sk_giebelrelief': Giebelrelief((-3.52, .0, -.66), (3.52, 3.88, .03), [(Gestreckt(_bote(41, 1), (1.24, 1, 1.05)), (2.76, .10, -.42), .35, 2.78), (Gestreckt(_bote(42, -1), (1.24, 1, 1.05)), (-2.76, .10, -.42), -.35, 2.78)], _giebelfeld, .50, 34000, 230)}
FIG['sk_turmkrone'] = Gestreckt(FIGUREN['goldkrone'], (.90, 1.22, .90), 14000, 150)
for _n, (_f, _t, _z) in {
    'sk_loewe': (R_((-.52, .0, -.56), (.52, 1.46, .03), _loewe), 9000, 130),
    'sk_wappen': (R_((-.52, -.03, -.42), (.52, 1.30, .03), _wappen), 9000, 150),
    'sk_torfeld': (R_((-.80, .0, -.09), (.80, .66, .02), _torfeld), 5000, 190),
    'sk_kartusche': (R_((-1.40, -.06, -.52), (1.40, 1.80, .03), _kartusche), 14000, 180),
    'sk_fensterkart': (R_((-.94, -.08, -.26), (.94, .93, .03), _fensterkart), 5000, 160),
    'sk_gehaenge': (R_((-.34, .0, -.24), (.34, 1.42, .03), _gehaenge), 3200, 120),
    'sk_maske_a': (R_((-.42, .0, -.50), (.42, 1.02, .03), _greis), 7000, 120),
    'sk_maske_b': (R_((-.44, .0, -.50), (.44, 1.06, .03), _laubmann), 7000, 120),
    'sk_schlusskopf': (R_((-.64, .0, -.66), (.64, 2.04, .03), _schlusskopf), 14000, 160),
    'sk_relief': (R_((-1.34, .0, -.36), (1.34, 1.98, .03), _fensterrelief), 14000, 190),
    'sk_namensfeld': (R_((-1.88, .0, -.12), (1.88, 1.54, .03), _namensfeld), 9000, 200),
    'sk_bogenstab': (R_((-3.56, .60, -.24), (3.56, 3.46, .03), _bogenstab), 16000, 300),
    'sk_ovalkranz': (R_((-2.08, -1.52, -.34), (2.08, 1.56, .03), _ovalkranz), 16000, 200),
    'sk_giebelrolle': (R_((-2.16, -.82, -.42), (2.16, 1.02, .32), _giebelrolle), 10000, 170),
    'sk_krone': (R_((-.70, -.05, -.70), (.70, 1.30, .70), _krone), 9000, 110),
    'sk_medaillon': (R_((-.56, -.02, -.38), (.56, .86, .12), _medaillon), 2600, 120),
    'sk_aufsatz': (R_((-.74, -.03, -.12), (.74, 1.24, .78), _aufsatz), 4500, 110),
}.items():
    _f.tris, _f.nz = _t, _z
    FIG[_n] = _f
