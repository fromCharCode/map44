"""Fahrzeuge und Ausstattung: Absetzkipper, Radlader, Pkw-Anhänger, Bürocontainer, Tafeln, Weißgeräte.

Fahrerhaus, Fahrgestell und Räder des Absetzkippers stammen aus dem eigenen Lkw des Spiels (assets/models/cars/lkw_koffer_12t.glb), hier ohne Koffer und
mit Aufbau. Farben der Kleinteile wie in shaders/car_detail.gdshader."""
import json
import os
import struct

import numpy as np

from satz import BILD, FEST, GUMMI, LACK, MATT, ROH, SCHWARZ, STAHL, TAFEL, WEISS, Teil, eins, farbe, v

HIER = os.path.dirname(os.path.abspath(__file__))
LKW = os.path.join(HIER, "..", "..", "..", "godot", "assets", "models", "cars", "lkw_koffer_12t.glb")
ALB = [(.022, .022, .023), (.008, .008, .009), (.62, .62, .63), (.72, .72, .69), (.02, .06, .30), (.016, .016, .017), (.048, .049, .053), (.50, .51, .53), (.34, .33, .32), (.018, .018, .018),
       (.012, .012, .012), (.80, .80, .80), (.24, .01, .01), (.42, .43, .44), (.20, .195, .185), (.72, .74, .76), (.16, .16, .17), (.01, .01, .011), (.035, .036, .04), (.45, .44, .43),
       (.014, .014, .0145), (.004, .004, .005), (.004, .004, .005), (.017, .017, .018), (.60, .60, .58), (.62, .62, .61), (.034, .035, .037), (.30, .31, .32), (.33, .185, .085)]


def _lies(datei):
    b = open(datei, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, o = json.loads(b[20:20 + n]), 28 + n

    def feld(i):
        a = j["accessors"][i]
        s = j["bufferViews"][a["bufferView"]]
        art = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        x = np.frombuffer(b, art, a["count"] * k, o + s.get("byteOffset", 0) + a.get("byteOffset", 0))
        return x.reshape(-1, k) if k > 1 else x
    out = {}
    for n_ in j["nodes"]:
        if "mesh" in n_:
            netze = []
            for p in j["meshes"][n_["mesh"]]["primitives"]:
                w = p["attributes"]
                P = feld(w["POSITION"])
                leer = np.ones((len(P), 2), np.float32)          # Netze ohne UV: unverdeckt
                netze.append((j["materials"][p["material"]]["name"], P, feld(w["NORMAL"]), feld(w["TEXCOORD_0"]) if "TEXCOORD_0" in w else leer,
                              feld(w["TEXCOORD_1"]) if "TEXCOORD_1" in w else leer, feld(p["indices"]).astype(int)))
            out[n_["name"]] = netze
    return out


def _fahrgestell(t, fein):
    teile = _lies(LKW)
    f = 1.06
    for nm in (["Body", "Glass", "Lights"] if fein else ["Far"]):
        for mat, P, N, U, U2, I in teile[nm]:
            m = P[I].reshape(-1, 3, 3).mean(1)
            # Kabine ganz, dahinter nur, was unter der Ladefläche sitzt: Der Koffer beginnt bei z = -1,8 und y = 1,02
            hint = P[I].reshape(-1, 3, 3)[:, :, 2].max(1)                       # hinterste Ecke: Rahmenträger und Dachspoiler sind lange Dreiecke
            gut = ((m[:, 2] < (-1.90 if mat == "CarPaint" else -2.02)) & (hint < -1.55)) | ((m[:, 1] < .98) & (m[:, 2] < 3.05) & (hint < 3.70))
            i = I.reshape(-1, 3)[gut].ravel()
            if not len(i):
                continue
            ao = np.clip(U2[i, :1], .25, 1) if mat == "CarDetail" else np.ones((len(i), 1))
            if mat == "CarPaint":
                c, art = np.ones((len(i), 3)), LACK
            elif mat == "Glass":
                c, art = np.full((len(i), 3), .012), FEST
            elif mat == "LampEmit":
                c, art = np.where(P[i][:, 2:3] < 0, .62, 1.0) * np.where(P[i][:, 2:3] < 0, [[1, 1, .96]], [[.30, .02, .02]]), FEST
            else:
                c, art = np.array(ALB)[np.clip(np.floor(U[i, 0] + .01).astype(int), 0, 28)], FEST
            C = np.c_[np.sqrt(np.clip(c * ao, 0, 1)), np.full(len(i), art / 15.0)]
            t._rein("Satz", P[i] * f, N[i], P[i][:, [2, 1]] * f, C)
            if mat == "CarPaint":                                                 # der Dachspoiler ist hinten offen, seine Innenseite fehlt im Modell
                j = i.reshape(-1, 3)
                j = j[P[j][:, :, 1].min(1) > 2.62][:, ::-1].ravel()
                if len(j):
                    t._rein("Satz", P[j] * f, -N[j], P[j][:, [2, 1]] * f, np.c_[np.full((len(j), 3), .45), np.full(len(j), art / 15.0)])
    if fein:
        for nm, x, z in (("FL", -.9875, -2.5), ("FR", .9875, -2.5), ("RL", -.9, 2.5), ("RR", .9, 2.5)):
            s = -1 if "L" in nm else 1
            t.rad((s * 1.02, .47, z * f), .47, .30, s, n=20)
            if z > 0:
                t.rad((s * .70, .47, z * f), .47, .28, s, n=14)
    else:
        for z in (-2.5, 2.5):
            for s in (-1, 1):
                t.walze((s * .80, .47, z * f), (s * 1.16, .47, z * f), .47, farbe(GUMMI, FEST), 8)


def absetzkipper(fein=True):
    """Absetzkipper in der Farbe der Instanz, Mulde steht gesondert auf der Ladefläche (y = 1,12)"""
    t = Teil()
    _fahrgestell(t, fein)
    lk, st = farbe(WEISS, LACK), farbe(STAHL, ROH)
    t.kiste((0, 1.04, .95), (2.30, .14, 5.10), farbe((.10, .10, .105), FEST))
    for s in (-1, 1):
        x = s * 1.16
        # Hubarm in Fahrstellung: Fuß am Heck, Teleskop nach vorn geneigt
        a, k, e = v(x, 1.22, 2.75), v(x, 2.15, 2.20), v(x, 3.05, .55)
        t.kiste((a + k) / 2, (.15, np.linalg.norm(k - a) + .1, .30), lk, (1, 0, 0), eins(k - a))
        t.kiste((k + e) / 2, (.14, np.linalg.norm(e - k) + .1, .24), lk, (1, 0, 0), eins(e - k))
        if fein:
            t.walze(v(x - s * .17, 1.25, .35), v(x - s * .17, 1.95, 2.05), .07, farbe(WEISS, LACK, .8), 10)
            t.walze(v(x - s * .17, 1.95, 2.05), v(x - s * .17, 2.25, 2.35), .04, st, 8)
            for z in (-.98, .98):                               # Ketten zu den Zapfen
                n = 9
                p = [v(x, 2.95, .62 + .1 * z) + (v(s * 1.0, 2.18, .85 + z) - v(x, 2.95, .62 + .1 * z)) * i / n for i in range(n + 1)]
                for i in range(n):
                    t.kiste((p[i] + p[i + 1]) / 2, (.03 if i % 2 else .014, np.linalg.norm(p[i + 1] - p[i]) * 1.15, .014 if i % 2 else .03), st, (1, 0, 0), eins(p[i] - p[i + 1]))
            t.kiste((s * 1.10, .72, .4), (.30, .42, .95), lk)          # Werkzeugkasten
            t.kiste((s * 1.18, .80, -.75), (.12, .30, .60), farbe((.08, .08, .08), FEST))
            t.walze((s * .95, .35, 3.45), (s * .95, 1.05, 3.45), .06, st, 10)          # Abstützung
            t.kiste((s * .95, .32, 3.45), (.24, .05, .24), st)
            t.bild((s * 1.243, .74, .4), .70, .14, "warn", (0, 0, -s), rand=40)
            t.bild((s * .86, .98, 3.515), .46, .12, "warn", (1, 0, 0), rand=40)
            t.kiste((s * .70, .78, 3.50), (.42, .14, .05), farbe((.26, .015, .012), FEST))
    t.walze((-1.16, 3.05, .55), (1.16, 3.05, .55), .075, lk, 10 if fein else 6)
    t.kiste((0, .92, 3.48), (2.3, .16, .06), farbe((.08, .08, .08), FEST))
    if fein:
        t.kiste((0, 1.75, -1.72), (2.20, 1.25, .08), lk)        # Schutzwand hinter der Kabine
        for s in (-1, 1):
            t.walze((s * .78, 2.92, -3.10), (s * .78, 3.10, -3.10), .085, farbe((.75, .32, .02), FEST), 10)
    return t


def sammelwagen(fein=True):
    """Müllwagen mit Hecklader auf demselben Fahrgestell. Steht nur auf dem Betriebshof, deshalb auch nah mit dem einfachen Fahrerhaus"""
    t = Teil()
    _fahrgestell(t, False)
    lk, hl, dk = farbe(WEISS, LACK), farbe((.58, .58, .55), FEST), farbe((.05, .05, .055), FEST)
    t.kiste((0, .98, .70), (2.20, .16, 4.90), dk)
    # Aufbau mit gewölbtem Dach
    q = [(-1.22, 1.06), (-1.24, 3.05), (-1.05, 3.30), (-.50, 3.42), (.50, 3.42), (1.05, 3.30), (1.24, 3.05), (1.22, 1.06)]
    z0, z1 = -1.72, 2.45
    for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
        t.eck([v(x0, y0, z0), v(x0, y0, z1), v(x1, y1, z1), v(x1, y1, z0)], hl)
    t.eck([v(x, y, z0) for x, y in q], hl)
    # Heckteil: Schüttung mit schräger Rückwand
    p = [(2.45, 3.36), (3.35, 3.20), (3.95, 1.95), (3.95, 1.05), (3.60, .62), (2.45, .80)]
    for s in (-1, 1):
        e = [v(s * 1.20, y, z) for z, y in p]
        t.eck(e if s > 0 else e[::-1], lk)
    for k, ((a, ya), (b, yb)) in enumerate(zip(p, p[1:] + p[:1])):
        e = [v(-1.20, ya, a), v(1.20, ya, a), v(1.20, yb, b), v(-1.20, yb, b)]
        t.eck(e[::-1], farbe((.03, .03, .032), FEST) if k == 2 else lk)
    for z in np.linspace(z0 + .05, z1 - .05, 7 if fein else 3):
        for s in (-1, 1):
            t.kiste((s * 1.25, 2.05, z), (.05, 1.96, .09), hl)
    t.kiste((0, .42, 3.78), (2.1, .05, .36), farbe(STAHL, FEST))                       # Trittbrett
    if fein:
        for s in (-1, 1):
            t.kiste((s * 1.14, 2.0, 3.99), (.06, 1.7, .05), farbe((.75, .45, .02), FEST))
            t.bild((s * .85, 1.00, 3.975), .60, .14, "warn", (1, 0, 0), rand=40)
            t.walze((s * 1.0, 3.34, 3.05), (s * 1.0, 3.50, 3.05), .08, farbe((.75, .32, .02), FEST), 10)
            t.walze((s * .78, 2.92, -3.10), (s * .78, 3.10, -3.10), .085, farbe((.75, .32, .02), FEST), 10)
            t.kiste((s * 1.255, 1.20, .35), (.02, .10, 4.1), farbe((.42, .03, .02), FEST))
    return t


def bagger(fein=True):
    """Umschlagbagger auf Rädern mit Mehrschalengreifer, Ausleger nach -z. Oberwagen in der Farbe der Instanz"""
    t = Teil()
    lk, dk, st = farbe(WEISS, LACK), farbe((.045, .047, .05), FEST), farbe(STAHL, FEST)
    gl = farbe((.018, .024, .028), FEST)
    for z in (-1.35, 1.35):
        for s in (-1, 1):
            t.rad((s * 1.02, .52, z), .52, .46, s, (.20, .20, .21), 18 if fein else 8, fein)
        t.kiste((0, .48, z), (1.5, .26, .30), dk)
    t.kiste((0, .82, 0), (1.15, .46, 3.9), dk)
    for z in (-2.25, 2.25):
        for s in (-1, 1):                                                                     # Pratzen ausgefahren
            t.kiste((s * 1.0, .62, z), (1.0, .22, .26), dk)
            t.kiste((s * 1.45, .32, z), (.16, .56, .18), st)
            t.kiste((s * 1.45, .04, z), (.48, .07, .42), dk)
    t.walze((0, 1.05, 0), (0, 1.30, 0), .62, dk, 16 if fein else 8)
    t.kiste((.0, 1.42, .55), (2.35, .24, 3.9), dk)
    t.kiste((.0, 2.00, 1.55), (2.35, .95, 1.90), lk)
    t.kiste((.0, 2.05, 2.55), (2.25, .80, .14), dk)
    t.kiste((.70, 1.85, -.25), (.90, .62, 1.6), lk)
    # Kabine, hochgefahren
    t.kiste((-.72, 2.05, -.55), (.20, 1.10, .24), dk)
    o = v(-.72, 3.25, -.95)
    t.kiste(o + v(0, -.62, 0), (.98, .32, 1.55), lk)
    t.kiste(o + v(0, .15, 0), (.94, 1.22, 1.50), gl)
    t.kiste(o + v(0, .80, 0), (1.02, .10, 1.62), lk)
    if fein:
        for a in (-.46, .46):
            for b in (-.74, .74):
                t.kiste(o + v(a, .15, b), (.07, 1.24, .07), dk)
        for k in range(5):
            t.kiste((1.182, 1.75 + k * .11, 1.6), (.01, .05, 1.1), dk)
        t.walze((.6, 2.45, 2.0), (.6, 2.90, 2.0), .06, dk, 8)
        t.walze((-.3, 2.48, 2.2), (-.3, 2.62, 2.2), .07, farbe((.75, .32, .02), FEST), 10)
    # Ausleger, Stiel, Greifer
    a, b, c = v(.12, 1.75, -.70), v(.12, 5.60, -4.10), v(.12, 3.30, -7.30)
    for p0, p1, g in ((a, b, .46), (b, c, .34)):
        t.kiste((p0 + p1) / 2, (.34, g, np.linalg.norm(p1 - p0) + .25), lk, (1, 0, 0), eins(np.cross(p0 - p1, (1, 0, 0))))
    for s in (-1, 1):
        t.walze(v(.12 + s * .30, 1.60, -1.35), v(.12 + s * .30, 3.55, -2.50), .09, lk, 8)
        t.walze(v(.12 + s * .30, 3.55, -2.50), v(.12 + s * .30, 4.30, -2.95), .05, st, 8)
    t.walze(v(.12, 5.15, -3.10), v(.12, 5.25, -5.10), .08, lk, 8)
    t.walze(c, c - v(0, .75, 0), .09, dk, 8)
    m = c - v(0, 1.0, 0)
    t.walze(m + v(0, .28, 0), m - v(0, .12, 0), .30, dk, 10)
    for k in range(5):
        w = 2 * np.pi * k / 5
        r = v(np.cos(w), 0, np.sin(w))
        q = [m + r * .25, m + r * .72 - v(0, .35, 0), m + r * .66 - v(0, .85, 0), m + r * .22 - v(0, 1.20, 0)]
        for p0, p1 in zip(q[:-1], q[1:]):
            t.kiste((p0 + p1) / 2, (.30, np.linalg.norm(p1 - p0) + .06, .07), farbe((.15, .14, .135), FEST), np.cross((0, 1, 0), r), eins(p1 - p0))
    return t


def radlader(fein=True):
    """Kompakter Radlader mit Erdschaufel: 5,3 m lang, 2,55 m hoch, Front nach -z"""
    t = Teil()
    lk, dk = farbe(WEISS, LACK), farbe((.045, .047, .05), FEST)
    gl = farbe((.018, .024, .028), FEST)
    r = .56
    for z in (-1.05, 1.05):
        for s in (-1, 1):
            t.rad((s * .78, r, z), r, .44, s, (.55, .36, .03), 20 if fein else 8, fein)
    t.kiste((0, .74, 1.05), (.95, .42, 1.9), dk)
    t.kiste((0, .70, -.95), (.85, .40, 1.1), dk)
    # Motorhaube, hinten abgeschrägt
    p = [(.18, .92), (2.12, .92), (2.12, 1.28), (1.55, 1.58), (.18, 1.62)]
    for s in (-1, 1):
        q = [v(s * .62, y, z) for z, y in p]
        t.eck(q if s < 0 else q[::-1], lk)
    for (z0, y0), (z1, y1) in zip(p[1:], p[2:] + p[:1]):
        q = [v(-.62, y0, z0), v(.62, y0, z0), v(.62, y1, z1), v(-.62, y1, z1)]
        t.eck(q, lk)
    t.kiste((0, .95, 2.16), (1.24, .34, .10), dk)
    # Kabine
    t.kiste((0, 1.18, -.10), (1.20, .62, 1.10), lk)
    for s in (-1, 1):
        t.eck([v(s * .58, 1.49, .42), v(s * .58, 1.49, -.62), v(s * .55, 2.42, -.45), v(s * .55, 2.42, .38)][::s], gl)
    t.eck([v(.58, 1.49, -.62), v(-.58, 1.49, -.62), v(-.55, 2.42, -.45), v(.55, 2.42, -.45)], gl)
    t.eck([v(-.58, 1.62, .42), v(.58, 1.62, .42), v(.55, 2.42, .38), v(-.55, 2.42, .38)], gl)
    t.kiste((0, 2.47, -.03), (1.24, .12, 1.06), lk)
    if fein:
        for s in (-1, 1):
            for a, b in ((v(.58, 1.47, .42), v(.55, 2.43, .38)), (v(.58, 1.47, -.62), v(.55, 2.43, -.45))):
                a, b = a * v(s, 1, 1), b * v(s, 1, 1)
                t.kiste((a + b) / 2, (.07, np.linalg.norm(b - a), .07), dk, (1, 0, 0), eins(b - a))
            t.kiste((s * .55, 2.35, -.58), (.14, .10, .08), farbe((.7, .7, .66), FEST))
            t.walze((s * .50, 1.35, -.70), (s * .50, 1.35, -.76), .08, farbe((.7, .7, .66), FEST), 10)
            t.kiste((s * .50, 1.10, 2.14), (.16, .10, .04), farbe((.3, .02, .02), FEST))
            for k in range(6):
                t.kiste((s * .625, 1.10 + k * .06, 1.35), (.01, .03, .80), dk)
            t.kiste((s * .72, 1.20, 1.05), (.34, .05, 1.10), lk)
            t.kiste((s * .72, 1.20, -1.05), (.34, .05, .95), lk)
        t.walze((.3, 1.60, 1.25), (.3, 2.05, 1.25), .04, dk, 8)
        t.walze((-.35, 2.53, .2), (-.35, 2.66, .2), .07, farbe((.75, .32, .02), FEST), 10)
    # Hubgerüst und Schaufel
    for s in (-1, 1):
        a, b, c = v(s * .36, 1.35, -.72), v(s * .36, 1.05, -1.65), v(s * .36, .42, -2.15)
        for p0, p1 in ((a, b), (b, c)):
            t.kiste((p0 + p1) / 2, (.10, .22, np.linalg.norm(p1 - p0) + .12), lk, (1, 0, 0), eins(np.cross(p0 - p1, (1, 0, 0))))
        if fein:
            t.walze((s * .36, .85, -.75), (s * .36, .78, -1.45), .05, farbe(STAHL, ROH), 8)
    schaufel = [(-2.10, .78), (-2.16, .18), (-2.34, .07), (-3.00, .05)]
    for (z0, y0), (z1, y1) in zip(schaufel[:-1], schaufel[1:]):
        q = [v(-1.02, y0, z0), v(1.02, y0, z0), v(1.02, y1, z1), v(-1.02, y1, z1)]
        t.eck(q, farbe((.16, .15, .14), ROH), doppelt=True)
    for s in (-1, 1):
        q = [v(s * 1.02, y, z) for z, y in schaufel] + [v(s * 1.02, .30, -2.90)]
        t.eck(q, farbe((.16, .15, .14), ROH), doppelt=True)
    return t


def anhaenger(fein=True):
    """Einachsiger Kastenanhänger hinter einem Pkw, Deichsel nach -z: Kupplung bei z = -2,15"""
    t = Teil()
    bl, al = farbe((.20, .21, .21), ROH), farbe((.46, .47, .48), ROH)
    t.kiste((0, .53, 0), (1.24, .05, 2.10), farbe((.14, .09, .05), MATT))
    for s in (-1, 1):
        t.kiste((s * .625, .74, 0), (.03, .38, 2.10), al)
        t.kiste((0, .74, s * 1.05), (1.24, .38, .03), al)
        t.rad((s * .78, .29, .12), .29, .17, s, n=16 if fein else 8)
        t.kiste((s * .78, .62, .12), (.20, .03, .74), farbe(SCHWARZ, FEST))
        if fein:
            for dz in (-.37, .37):
                t.kiste((s * .78, .54, .12 + dz), (.20, .16, .03), farbe(SCHWARZ, FEST))
            t.kiste((s * .62, .95, 0), (.05, .035, 2.14), bl)
            t.kiste((s * .52, .46, 1.08), (.22, .10, .04), farbe((.34, .02, .015), FEST))
            a, b = v(s * .48, .47, -1.05), v(0, .47, -1.75)
            t.kiste((a + b) / 2, (.05, .06, np.linalg.norm(b - a)), bl, eins(np.cross((0, 1, 0), b - a)), (0, 1, 0))
            for z in (-.7, 0, .7):
                t.kiste((s * .645, .74, z), (.02, .36, .05), bl)
    t.kiste((0, .47, -1.85), (.06, .07, .70), bl)
    t.walze((0, .20 if fein else .3, -1.55), (0, .62, -1.55), .025, bl, 6)
    if fein:
        t.walze((-.03, .09, -1.55), (.03, .09, -1.55), .09, farbe(GUMMI, FEST), 10)
        t.kiste((0, .50, -2.12), (.09, .09, .20), farbe(SCHWARZ, FEST))
        t.bild((0, .47, 1.085), .40, .08, "etikett", (1, 0, 0))
    return t


def buero(fein=True):
    """Bürocontainer 6,06 x 2,44 x 2,80 m, Tür und Fenster nach +x"""
    t = Teil()
    w, gr = farbe((.62, .62, .59), FEST), farbe((.20, .21, .22), FEST)
    lz, lx, h = 3.03, 1.22, 2.80
    offen = [(-2.35, -1.45, .18, 2.20), (-.55, .75, 1.00, 2.10), (1.25, 2.55, 1.00, 2.10)]          # Tür, zwei Fenster (z0, z1, y0, y1)
    for s in (-1, 1):
        if s > 0 and fein:
            z = -lz
            for a, b, y0, y1 in offen + [(lz, lz, 0, 0)]:
                t.eck([v(lx, .15, a), v(lx, .15, z), v(lx, h - .12, z), v(lx, h - .12, a)], w, [.8, .8, 1, 1])
                if a < b:
                    t.eck([v(lx, y1, b), v(lx, y1, a), v(lx, h - .12, a), v(lx, h - .12, b)], w)
                    if y0 > .2:
                        t.eck([v(lx, .15, b), v(lx, .15, a), v(lx, y0, a), v(lx, y0, b)], w, [.8, .8, 1, 1])
                z = b
        else:
            t.eck([v(s * lx, .15, s * lz), v(s * lx, .15, -s * lz), v(s * lx, h - .12, -s * lz), v(s * lx, h - .12, s * lz)], w, [.8, .8, 1, 1])
        t.eck([v(-s * lx, .15, s * lz), v(s * lx, .15, s * lz), v(s * lx, h - .12, s * lz), v(-s * lx, h - .12, s * lz)], w, [.8, .8, 1, 1])
        for y, hh in ((.10, .20), (h - .08, .16)):
            t.kiste((s * (lx - .04), y, 0), (.12, hh, 2 * lz + .04), gr)
            t.kiste((0, y, s * (lz - .04)), (2 * lx, hh, .12), gr)
        for e in (-1, 1):
            t.kiste((s * (lx - .05), h / 2, e * (lz - .05)), (.14, h - .2, .14), gr)
    t.eck([v(-lx, h, lz), v(lx, h, lz), v(lx, h, -lz), v(-lx, h, -lz)], farbe((.52, .52, .50), FEST))
    if not fein:
        for a, b, y0, y1 in offen[1:]:
            t.fenster((lx, (y0 + y1) / 2, (a + b) / 2), (0, 0, -1), b - a, y1 - y0, fein=False)
        t.fenster((.63, 1.575, -lz), (-1, 0, 0), .70, 1.05, fein=False)
    if fein:
        for k in range(30):                                     # Sicken der geschlossenen Längswand und der Stirnseiten
            t.kiste((-lx - .012, 1.42, -lz + .25 + k * .192), (.025, 2.40, .09), w, ohne=("y-", "y+", "x+"))
        for s in (-1, 1):
            for k in range(11):
                t.kiste((-.96 + k * .192, 1.42, s * (lz + .012)), (.09, 2.40, .025), w, ohne=("y-", "y+", "z-" if s > 0 else "z+"))
        for a, b, y0, y1 in offen:
            rf = farbe((.66, .66, .64), FEST)
            if y0 > .5:
                t.fenster((lx - .07, (y0 + y1) / 2, (a + b) / 2), (0, 0, -1), b - a - .06, y1 - y0 - .06, 0 if a < 0 else 3)
                t.kiste((lx + .03, y1 + .09, (a + b) / 2), (.16, .18, b - a + .12), rf)          # Rollladenkasten
                continue
            t.eck([v(lx - .07, y0, b), v(lx - .07, y0, a), v(lx - .07, y1, a), v(lx - .07, y1, b)], farbe((.42, .43, .43), FEST))
            for zz in (a, b):
                t.kiste((lx - .03, (y0 + y1) / 2, zz), (.08, y1 - y0 + .06, .06), rf)
            for y in (y0, y1):
                t.kiste((lx - .03, y, (a + b) / 2), (.08, .06, b - a), rf)
            t.kiste((lx - .05, 1.15, b - .14), (.06, .03, .12), farbe(STAHL, ROH))
            t.kiste((lx + .45, .09, (a + b) / 2), (.80, .04, 1.1), farbe((.20, .205, .21), FEST))
        t.eck([v(.10, .18, -lz - .03), v(-.85, .18, -lz - .03), v(-.85, 2.20, -lz - .03), v(.10, 2.20, -lz - .03)], farbe((.40, .41, .41), FEST))
        t.fenster((.63, 1.575, -lz - .03), (-1, 0, 0), .70, 1.05, 1)
        for x0, x1, y0, y1 in ((-.85, .10, .18, 2.20),):
            for x in (x0, x1):
                t.kiste((x, (y0 + y1) / 2, -lz - .03), (.06, y1 - y0 + .06, .05), farbe((.66, .66, .64), FEST))
            for y in (y0, y1):
                t.kiste(((x0 + x1) / 2, y, -lz - .03), (x1 - x0, .06, .05), farbe((.66, .66, .64), FEST))
        t.kiste((-lx - .18, 2.0, 1.6), (.32, .56, .80), farbe((.60, .60, .57), FEST))          # Klimagerät
        t.walze((-lx - .35, 2.0, 1.5), (-lx - .345, 2.0, 1.5), .21, farbe((.05, .05, .05), FEST), 14)
    return t


def tafel(fein=True):
    """Tafel einer Abfallart auf schwarzem Fußgewicht, 2,35 m hoch. Die Instanz wählt das Feld"""
    t = Teil()
    al = farbe((.44, .45, .46), FEST)
    t.walze((0, .06, .02), (0, 2.35, .02), .03, al, 8 if fein else 4)
    t.kiste((0, .06, 0), (.80, .11, .40), farbe((.02, .02, .021), FEST))
    if fein:
        t.kiste((0, .13, 0), (.50, .06, .26), farbe((.02, .02, .021), FEST))
        for y in (1.68, 2.18):
            t.kiste((0, y, .018), (.12, .04, .07), farbe((.35, .02, .02), FEST))
    t.kiste((0, 1.93, -.025), (.60, .75, .006), al)
    t.bild((0, 1.93, -.030), .60, .75, "tafel", (-1, 0, 0), art=TAFEL)
    return t


def hoftafel(fein=True, zeit="zeit"):
    """Tafel an der Einfahrt auf zwei Pfosten: Name des Hofs, darunter die Öffnungszeiten"""
    t = Teil()
    al = farbe((.36, .37, .38), FEST)
    for s in (-1, 1):
        t.walze((s * .85, 0, .03), (s * .85, 2.55, .03), .038, al, 8 if fein else 4)
    t.kiste((0, 2.16, -.02), (2.05, .66, .012), al)
    t.bild((0, 2.16, -.028), 2.05, .66, "hof", (-1, 0, 0))
    t.kiste((0, 1.42, -.02), (.80, .68, .012), al)
    t.kiste((0, 1.42, .03), (1.75, .05, .03), al)
    t.bild((0, 1.42, -.028), .80, .68, zeit, (-1, 0, 0), art=BILD)
    return t


def hoftafel2(fein=True):
    """Dieselbe Tafel für die Höfe, die werktags erst um 12 Uhr öffnen"""
    return hoftafel(fein, "zeit2")


def weissgeraete(fein=True):
    """Gruppe ausgedienter Großgeräte: Waschmaschinen, Kühlschränke, Herd"""
    t = Teil()
    z = np.random.default_rng(3)
    for x, b, h, d, c in ((-1.55, .60, .85, .58, .60), (-.90, .60, 1.75, .62, .58), (-.22, .60, .85, .60, .52), (.42, .55, 1.25, .58, .60), (1.05, .60, .86, .60, .44), (1.70, .60, 1.60, .64, .56)):
        w = z.normal() * .12
        ux = v(np.cos(w), 0, np.sin(w))
        vz = np.cross(ux, (0, 1, 0)) * -1
        m = v(x, h / 2 + .02, z.normal() * .06)
        t.kiste(m, (b, h, d), farbe((c, c, c * .96), FEST), ux)
        if fein:
            if h < 1:
                t.scheibe(m + vz * (d / 2 + .008) + v(0, -.03, 0), vz, .19, farbe((.30, .30, .31), FEST), 18)
                t.scheibe(m + vz * (d / 2 + .012) + v(0, -.03, 0), vz, .145, farbe((.02, .02, .025), FEST), 18)
                t.kiste(m + vz * (d / 2 + .004) + v(0, h / 2 - .07, 0), (b - .04, .10, .012), farbe((.35, .35, .35), FEST), ux)
            else:
                t.kiste(m + vz * (d / 2 + .004) + v(0, h * .16, 0), (b, .012, .012), farbe((.05, .05, .05), FEST), ux)
                t.kiste(m + vz * (d / 2 + .02) + ux * (b / 2 - .06) + v(0, h * .05, 0), (.025, .30, .03), farbe((.30, .30, .30), FEST), ux)
    return t


def silo(fein=True):
    """Streusalzsilo der Stadtreinigung: 3 m Durchmesser, Trichter auf vier Stützen, 9,4 m hoch"""
    t = Teil()
    lk, st = farbe(WEISS, LACK), farbe((.34, .35, .36), ROH)
    n = 20 if fein else 10
    t.walze((0, 4.2, 0), (0, 8.9, 0), 1.48, lk, n, False)
    t.walze((0, 2.3, 0), (0, 4.2, 0), .25, lk, n, True, 1.48)
    t.walze((0, 8.9, 0), (0, 9.35, 0), 1.48, lk, n, True, .35)
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.kiste((sx * 1.12, 2.3, sz * 1.12), (.16, 4.6, .16), st)
    for y in (.9, 3.9):
        for s in (-1, 1):
            t.kiste((0, y, s * 1.12), (2.24, .10, .08), st)
            t.kiste((s * 1.12, y, 0), (.08, .10, 2.24), st)
    if fein:
        for s in (-1, 1):
            a, b = v(-1.12, .95, s * 1.12), v(1.12, 3.85, s * 1.12)
            t.kiste((a + b) / 2, (.06, np.linalg.norm(b - a), .05), st, uy=eins(b - a), ux=eins(np.cross(b - a, (0, 0, 1))))
        for s in (-.2, .2):
            t.kiste((s, 5.0, -1.62), (.04, 8.6, .04), st)
        for k in range(28):
            t.kiste((0, .8 + k * .3, -1.62), (.40, .025, .025), st, ohne=("x-", "x+"))
        for k in range(6):
            w = np.linspace(.35, 2 * np.pi - .35, 11) - np.pi / 2
            for i in range(10):
                if k % 2 == 0:
                    p, q = [v(.42 * np.cos(x), 3.4 + k * .95, -1.95 + .36 * np.sin(x)) for x in (w[i], w[i + 1])]
                    t.kiste((p + q) / 2, (np.linalg.norm(q - p), .03, .012), st, eins(q - p))
        for y in (5.4, 6.6, 7.8):
            t.walze((0, y, 0), (0, y + .05, 0), 1.495, lk, n, False)
    return t
