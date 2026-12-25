"""Absperrung gesperrter Fahrbahnen: Schranke, Leitbake und Verbotszeichen als Einzelteile, Ausgabe absperrung.glb.

Die Plätze stehen unter „sperrung“ in der JSON der Brücke. bridge_blocks.gd stellt die Teile auf, jedes einzeln umfahrbar, deshalb
gehören sie nicht zum Netz und nicht zur festen Kollision des Bauwerks.

Aufruf: blender -b -P absperrung.py -- <ausgabe.glb>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Kit, V, unit, S_RAIL

up = V(0, 0, 1)
MATS = {"schild_rot": ("#b51f28", .5, 0), "schild_weiss": ("#e4e4df", .5, 0), "schild_gelb": ("#eeb000", .5, 0), "warnlicht_rot": ("#c01008", .3, 0),
        "warnlicht_gelb": ("#e8a010", .3, 0), "rohr": ("#b9bcbc", .5, .5), "gummi": ("#151515", .9, 0)}


def leuchte_an(r, x, t, y, licht):
    """Warnleuchte: gelber Batteriekasten, darüber die runde Linse mit Licht nach beiden Seiten"""
    r.box("schild_gelb", V(x, t, y + .09), V(.085, 0, 0), V(0, .045, 0), up * .09, S_RAIL)
    n = 14
    rund = lambda q, rad, z: [V(x + math.cos(2 * math.pi * i / n) * rad, t + q, z + math.sin(2 * math.pi * i / n) * rad) for i in range(n)]
    r.sweep("schild_gelb", [rund(-.035, .105, y + .27), rund(.035, .105, y + .27)], S_RAIL)
    for e in (-1, 1):
        r.poly(licht, rund(e * .038, .09, y + .27), V(0, e, 0), V(1, 0, 0), up)


def schranke(L=2.0):
    """Absperrschranke: rot-weißes Brett auf Fußplatten, in der Mitte eine rote Warnleuchte (Vollsperrung)"""
    r = Kit(1000.0)
    n = 8
    for i in range(n):
        a, b = .05 + (L - .1) * i / n, .05 + (L - .1) * (i + 1) / n
        r.box("schild_rot" if i % 2 == 0 else "schild_weiss", V((a + b) / 2, 0, 1.0), V((b - a) / 2, 0, 0), V(0, .012, 0), V(0, 0, .125), S_RAIL, caps=(i == 0, i == n - 1))
        r.box("schild_weiss", V((a + b) / 2, 0, .22), V((b - a) / 2, 0, 0), V(0, .012, 0), V(0, 0, .075), S_RAIL, caps=(i == 0, i == n - 1))
    for x in (.22, L - .22):
        r.box("rohr", V(x, .03, .60), V(0, 0, .56), V(.02, 0, 0), V(0, .02, 0), S_RAIL)
        r.box("gummi", V(x, 0, .05), V(.20, 0, 0), V(0, .40, 0), V(0, 0, .05), S_RAIL)
    leuchte_an(r, L / 2, 0, 1.13, "warnlicht_rot")
    return r


def halb(P, a, b, c):
    """Vieleck P [(x, y)] auf die Seite a x + b y <= c beschneiden"""
    o = []
    for p, q in zip(P, P[1:] + P[:1]):
        d, e = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if d <= 0:
            o.append(p)
        if d * e < 0:
            o.append((p[0] + (q[0] - p[0]) * d / (d - e), p[1] + (q[1] - p[1]) * d / (d - e)))
    return o


def bake(B=.25, H=1.0):
    """Leitbake (Zeichen 605): schräge rot-weiße Streifen auf Fußplatte, gelbe Warnleuchte. Vorderseite nach +t"""
    r = Kit(1000.0)
    fuss, d = .12, .012
    r.box("gummi", V(0, 0, .05), V(.20, 0, 0), V(0, .40, 0), up * .05, S_RAIL)
    r.box("schild_weiss", V(0, 0, fuss + H / 2), V(B / 2, 0, 0), V(0, d, 0), up * H / 2, S_RAIL)
    w = .15 * math.sqrt(2)                                          # Streifen 15 cm breit unter 45 Grad
    for e in (-1, 1):
        for i in range(-1, 5):
            P = halb(halb([(-B / 2, 0), (B / 2, 0), (B / 2, H), (-B / 2, H)], -1, -1, -(i * 2 * w)), 1, 1, i * 2 * w + w)
            if len(P) >= 3:
                r.poly("schild_rot", [V(x, e * (d + .002), fuss + y) for x, y in P], V(0, e, 0), V(1, 0, 0), up)
    leuchte_an(r, 0, 0, fuss + H, "warnlicht_gelb")
    return r


def verbot(H=2.2, R=.30):
    """Zeichen 250, Verbot für Fahrzeuge aller Art: weiße Scheibe mit rotem Rand am Rohrpfosten. Vorderseite nach +t"""
    r = Kit(1000.0)
    n = 32
    r.tube("rohr", [V(0, 0, 0), V(0, 0, H + 2 * R)], .03, 10)
    r.box("gummi", V(0, 0, .05), V(.22, 0, 0), V(0, .40, 0), up * .05, S_RAIL)
    rund = lambda q, rad: [V(math.cos(2 * math.pi * i / n) * rad, q, H + R + math.sin(2 * math.pi * i / n) * rad) for i in range(n)]
    r.poly("rohr", rund(.034, R), V(0, -1, 0), V(1, 0, 0), up)
    a, b = rund(.040, R), rund(.040, R * .74)
    for i in range(n):
        j = (i + 1) % n
        r.quad("schild_rot", a[i], a[j], b[j], b[i], V(0, 1, 0))
        r.quad("schild_rot", rund(.034, R)[i], rund(.034, R)[j], a[j], a[i], unit(a[i] + a[j] - 2 * V(0, .040, H + R)))
    r.poly("schild_weiss", b, V(0, 1, 0), V(1, 0, 0), up)
    return r


def bauen(mats):
    """Netze SCHRANKE_, BAKE_ und VERBOT_ anlegen"""
    for name, r in (("SCHRANKE_", schranke()), ("BAKE_", bake()), ("VERBOT_", verbot())):
        r.build(mats, name)
        print(name, r.tris())


if __name__ == "__main__":
    kit.reset()
    bauen(MATS)
    kit.export(kit.args()[0])
    print("fertig", kit.args()[0], os.path.getsize(kit.args()[0]) // 1024, "kB")
