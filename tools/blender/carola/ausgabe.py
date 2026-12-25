"""Stufen rechnen und Dateien schreiben: godot/assets/models/carola/*.glb und godot/assets/bruecken/carola.json.

Bauwerk: je Teil Zonen von 24 m, Netze heißen <Teil>_<Stufe>_<Stoff>_<Zone>. Wiederholteile ebenso mit Zone +00.
Stufen: n nah, m mittel, f fern, w weit. Eine Zone wechselt mit allen Teilen bei derselben Entfernung.
"""
import json
import math
import os
import time

import numpy as np

import bau as C
import schmuck
import strahl
import stufen
from kit import Kit

ZONE = 24.0
UEBER = .06                                          # so weit greift jede Zone in die nächste
SPALTEN = ("p", "n", "uv", "uv2", "c")
# Dreiecke je Stufe (nah, mittel, fern)
ZIEL = {"BALU": (984, 200, 36), "STAB": (144, 44, 12), "PFO": (474, 120, 24), "PFOG": (898, 160, 24), "ZPFO": (368, 60, 12), "ENDP": (1800, 400, 60), "MODI": (1100, 260, 40), "SCHL": (3600, 900, 120), "MUSCH": (2400, 600, 90),
        "KON1": (1014, 280, 44), "KON2": (1014, 240, 30), "KON3": (1014, 260, 36), "LAMPE": (6000, 1300, 200), "PAV": (36000, 9000, 2000), "MAST": (24000, 6000, 1300), "TURM": (20000, 5000, 1100), "UHR": (8124, 1500, 120), "WETTER": (5730, 1200, 120),
        "FELD": (5200, 1700, 0), "KART": (5000, 1200, 160), "GKAR": (3800, 900, 120), "GKON": (578, 110, 20), "NIET": (21, 0, 0), "ZSTD": (400, 0, 0), "ZMIN": (400, 0, 0)}
KON = (1500, 380, 64)
TOL = {"n": .03, "m": .08, "f": .4, "w": .8}
WERK_ = {"n": (1.0, 0.0), "m": (.32, .10), "f": (.085, .34), "w": (.02, .62)}      # Anteil der Dreiecke, kleinstes Einzelteil in m


def _halb(b, x, davor):
    """Dreiecke an der Ebene Längsmaß = x abschneiden: davor behält den Teil mit kleinerem Maß, sonst den mit größerem"""
    v = np.concatenate([np.asarray(b[q], float).reshape(-1, 3, np.shape(b[q])[-1]) for q in SPALTEN], 2)
    d = (x - v[:, :, 0]) if davor else (v[:, :, 0] - x)
    n = (d > 0).sum(1)
    aus = [v[n == 3]]
    for zahl in (1, 2):
        w, e = v[n == zahl], d[n == zahl]
        if not len(w):
            continue
        # die einzelne Ecke nach vorn drehen, der Umlauf bleibt erhalten
        i = np.argmax((e > 0) == (zahl == 1), 1)
        o = (i[:, None] + np.arange(3)) % 3
        w, e = np.take_along_axis(w, o[:, :, None], 1), np.take_along_axis(e, o, 1)
        s = [w[:, 0] + (w[:, k] - w[:, 0]) * (e[:, 0] / (e[:, 0] - e[:, k]))[:, None] for k in (1, 2)]
        if zahl == 1:
            aus.append(np.stack([w[:, 0], s[0], s[1]], 1))
        else:
            z = np.concatenate([np.stack([s[0], w[:, 1], w[:, 2]], 1), np.stack([s[0], w[:, 2], s[1]], 1)])
            aus.append(z[np.linalg.norm(np.cross(z[:, 1, :3] - z[:, 0, :3], z[:, 2, :3] - z[:, 0, :3]), axis=1) > 1e-8])
    v = np.concatenate(aus).reshape(-1, v.shape[2])
    m = np.cumsum([0] + [np.shape(b[q])[-1] for q in SPALTEN])
    return {q: v[:, m[i]:m[i + 1]].astype(np.float32) for i, q in enumerate(SPALTEN)}


def zonen(k, schneiden=True):
    """Netze nach Stoff und Zone trennen. An der Zonengrenze werden die Dreiecke geschnitten: Nur nach dem Schwerpunkt verteilt griffen
    lange Dreiecke je Stufe verschieden weit in die Nachbarzone, und wo zwei Zonen verschiedene Stufen zeigen, fehlten Stücke des Belags.
    Jede Zone reicht UEBER hinter die Grenze, damit auch die Stufe zwischen zwei Fassungen keinen Spalt zeigt"""
    o = Kit(ZONE)
    for (m, _), b in k.b.items():
        p = np.asarray(b["p"]).reshape(-1, 3, 3)[:, :, 0]
        if schneiden:
            lo, hi = np.floor(p.min(1) / ZONE + .5 - UEBER / ZONE).astype(int), np.floor(p.max(1) / ZONE + .5 + UEBER / ZONE).astype(int)
        else:
            lo = hi = np.floor(p.mean(1) / ZONE + .5).astype(int)
        for i in range(lo.min(), hi.max() + 1):
            w = np.repeat((lo <= i) & (hi >= i), 3)
            if not w.any():
                continue
            t = {s: np.asarray(b[s])[w] for s in SPALTEN}
            if schneiden:
                t = _halb(_halb(t, (i - .5) * ZONE - UEBER, False), (i + .5) * ZONE + UEBER, True)
            if len(t["p"]):
                q = o._bucket(m, i * ZONE)
                for s in q:
                    q[s] = t[s]
    return o


def heller(k, f, stoffe=None):
    """Verdeckung anheben: 0 wird f, 1 bleibt 1"""
    for (m, _), b in k.b.items():
        if stoffe is None or m in stoffe:
            c = np.asarray(b["c"], np.float32)
            c[:, 0] = f + (1 - f) * c[:, 0]
            b["c"] = c


def einzelstufen(S, t0):
    """Verdeckung und drei Stufen je Wiederholteil"""
    r = {}
    for n, k in S.items():
        ohne = ("laternenglas", "opalglas")
        g = max(float(np.ptp(np.concatenate([np.asarray(b["p"]) for b in k.b.values()]), 0).max()), .05)
        a, m, f = ZIEL.get(n, KON)
        if n != "NIET":
            strahl.verdeckung(k, 14, min(.35 * g + .1, 1.6), ohne=ohne)
        if n in ("PFO", "PFOG", "ZPFO", "ENDP"):                # flache Felder: volle Verdeckung zöge schwarze Kruste über die ganze Tafel
            heller(k, .55)
        w = [k if k.tris() <= a * 1.05 else stufen.verringern(k, a, 65)]
        w.append(stufen.verringern(k, m, 75) if m else None)
        fern = {"laternenglas": None}
        w.append(stufen.verringern(k, f, 80, name=fern) if f else None)
        if n == "FELD":
            w[2] = Kit(1000.0)
            schmuck.feld_fern(w[2])
        r[n] = [stufen.ein_stein(x) if x and not n in ("MAST", "TURM", "PAV") else x for x in w]
    print("Wiederholteile, Dreiecke:", {n: [x.tris() if x else 0 for x in w] for n, w in r.items()}, "%.0f s" % (time.time() - t0), flush=True)
    return r


def alles(TT, S, ziel, t0, bruecke_plaetze):
    os.makedirs(ziel, exist_ok=True)
    E = einzelstufen(S, t0)
    grob = {n: strahl.felder(w[1] or w[0]) for n, w in E.items() if n not in ("NIET", "FELD", "BALU", "STAB", "PAV", "MAST", "UHR", "WETTER")}
    J = {"x": C.MX, "z": C.MZ, "yaw_deg": -math.degrees(C.MA), "teile": {}}
    netze = {"strom": [], "flut": []}
    for T in TT:
        dazu = [strahl.stellen(grob[n], p) for n, p in T.e.items() if p and n in grob]
        if T.halb:                                             # Spiegelbild verdeckt an der Schnittfläche mit
            sp = np.array([1, -1, 1], np.float32)
            dazu += [{**f, "p": f["p"] * sp, "n": f["n"] * sp} for f in dazu + [strahl.felder(T.k)]]
        strahl.verdeckung(T.k, 14, 5.0, dazu=dazu)
        heller(T.k, .5, ("bord", "gehwegplatten"))
        voll = T.k.tris()
        # Kollision: grobe Fassung ohne Fahrbahn und Innenteile
        kol = stufen.verringern(T.k, int(voll * .06), 40, klein=.45, rand=8.0, name={m: None for m in ("eisen", "schiene", "asphaltplatten", "gussasphalt", "gehwegplatten", "bord", "bronze")})
        netze["strom" if T.name == "strom" else "flut"].append((T.name + "_k_", zonen(kol, False)))
        zahl, kasten = {}, {}
        for st, (anteil, klein) in WERK_.items():
            k = T.k if st == "n" else stufen.verringern(T.k, int(voll * anteil), 40, klein=klein, immer=("elbstein_gesims", "asphaltplatten", "gussasphalt", "gehwegplatten"), rand=6.0)
            k = zonen(k)
            zahl[st] = k.tris()
            netze["strom" if T.name == "strom" else "flut"].append(("%s_%s_" % (T.name, st), k))
            for (_, i), b in k.b.items():
                lo, hi = b["p"].min(0), b["p"].max(0)
                a = kasten.setdefault(i, [lo, hi])
                a[0], a[1] = np.minimum(a[0], lo), np.maximum(a[1], hi)
        J["teile"][T.name] = {"lagen": T.lagen, "zonen": {str(i): [round(float(v), 2) for v in np.concatenate(a)] for i, a in sorted(kasten.items())}}
        print("%-8s Dreiecke je Stufe %s, %.0f s" % (T.name, zahl, time.time() - t0), flush=True)
    J["plaetze"] = {n: [v for p in L for v in p] for n, L in bruecke_plaetze(TT).items()}
    import gruppen
    J["plaetze"].update(gruppen.plaetze())
    J["uhren"] = [[round(float(v), 4) for x in schmuck.uhrlage(e) for v in x] for e in (60, 180, 300)]      # Mitte, Querachse, Hochachse, Normale
    import mats
    for n, L in netze.items():
        if L:
            strahl.glb(os.path.join(ziel, n + ".glb"), L, mats.MATS, TOL)
    strahl.glb(os.path.join(ziel, "schmuck.glb"), [("%s_%s_" % (n, st), k) for n, w in E.items() for st, k in zip("nmf", w) if k], mats.MATS, TOL)
    json.dump(J, open(os.path.join(ziel, "carola.json"), "w"), separators=(",", ":"))
    print("Dateien:", {f: round(os.path.getsize(os.path.join(ziel, f)) / 1e6, 2) for f in sorted(os.listdir(ziel)) if f.endswith((".glb", ".json"))}, "%.0f s" % (time.time() - t0), flush=True)
