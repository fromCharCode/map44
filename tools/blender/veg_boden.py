"""Bodenpflanzen mit einzelnen Blättern: Brennnessel, Ampfer, Efeuteppich und Efeu am Baumstamm (reines numpy).

Hohe Pflanzen aus stehenden Karten wirken aus Augenhöhe wie schräg in den Boden gesteckte Tafeln. Hier ist jedes Blatt ein
eigenes, gefaltetes und gewölbtes Netz mit einem fotografierten Blatt darauf (Poly Haven nettle_plant und weed_plant_02,
ambientCG LeafSet017 und LeafSet029; alles CC0).

Aufruf:  python tools/blender/veg_boden.py atlas <quellen> <ausgabe>            -> veg_boden_col.png, veg_boden_nrm.png
         python tools/blender/veg_boden.py modelle <ausgabe>                    -> nessel_a.glb, ampfer_a.glb, efeu_a.glb, efeu_stamm.glb
         python tools/blender/veg_boden.py ansicht <ordner mit atlas> <bild>    -> Blick aus 1,7 m Höhe, ohne Spiel

Je Datei drei Netze L0/L1/L2 (Entfernungen: tree_models.gd, BODEN). COLOR_0: R Himmelssicht, G Zufall je Blatt,
B Windphase, A Windauslenkung. TEXCOORD_0: Atlas 4 x 4. Material: godot/shaders/bodenpflanze.gdshader.
"""
from __future__ import annotations

import glob
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veg_sprays as VS  # noqa: E402
import veg_trees as VT  # noqa: E402

ZELLE = 256
FUSS = .14                      # Blattgrund über dem unteren Rand der Zelle (Efeu hat Lappen hinter dem Stielansatz)
UP = np.array([0., 1., 0.])

# Name -> (Quelle, Blattgrund, Blattspitze in Anteilen des Bilds, Zielfarbe linear)
NESSEL, TRIEB, AMPFER = (.038, .068, .018), (.055, .090, .025), (.048, .085, .023)
EFEU, JUNG = (.027, .049, .017), (.045, .082, .020)
BLATT = {
    "nessel1": ("nettle_plant", (.487, .832), (.489, .627), NESSEL),
    "nessel2": ("nettle_plant", (.528, .218), (.347, .285), NESSEL),
    "nessel3": ("nettle_plant", (.218, .372), (.036, .402), NESSEL),
    "nessel4": ("nettle_plant", (.820, .620), (.983, .700), NESSEL),
    "trieb":   ("nettle_plant", (.430, .537), (.283, .522), TRIEB),
    "ampfer1": ("weed_plant_02", (.655, .622), (.142, .708), AMPFER),
    "ampfer2": ("weed_plant_02", (.885, .872), (.340, .950), AMPFER),
    "ampfer3": ("weed_plant_02", (.655, .357), (.264, .383), AMPFER),
    "efeu1":   ("LeafSet017", (.227, .322), (.239, .019), EFEU),
    "efeu2":   ("LeafSet017", (.752, .300), (.739, .055), EFEU),
    "efeu3":   ("LeafSet017", (.230, .636), (.217, .370), EFEU),
    "efeu4":   ("LeafSet017", (.777, .603), (.747, .395), EFEU),
    "jung1":   ("LeafSet029", (.078, .172), (.298, .164), JUNG),
    "jung2":   ("LeafSet029", (.388, .167), (.647, .144), JUNG),
    "samen":   None,
    "stiel":   None,            # linke Hälfte grüner Stängel, rechte Hälfte brauner Trieb
}
NR = {n: i for i, n in enumerate(BLATT)}
# halbe Blattbreite in der Zelle (misst atlas() nach): schmale Blätter bekommen schmale Netze
HALB = {"nessel1": .44, "nessel2": .44, "nessel3": .42, "nessel4": .40, "trieb": .50, "ampfer1": .23, "ampfer2": .23, "ampfer3": .17,
        "efeu1": .49, "efeu2": .42, "efeu3": .49, "efeu4": .50, "jung1": .46, "jung2": .42, "samen": .30, "stiel": .20}


# ------------------------------------------------------------------ Atlas
def quelle(root, n):
    d = VS.fetch(root, n) if n.startswith("LeafSet") else f"{root}/{n}"
    if n.startswith("LeafSet"):
        p = glob.glob(f"{d}/{n}_*_Color.png")[0].replace("_Color.png", "_")
        f = [p + "Color.png", p + "Opacity.png", p + "NormalGL.png"]
    else:
        f = [f"{d}/Diffuse.png", f"{d}/Alpha.png", f"{d}/nor_gl.png"]
    return VS.srgb2lin(VS.read(f[0], "RGB")), VS.read(f[1], "L"), VS.read(f[2], "RGB") * 2 - 1


def atlas(root, out):
    n, ss = ZELLE, 3
    col, nrm = np.zeros((4 * n, 4 * n, 4), np.float32), np.zeros((4 * n, 4 * n, 3), np.float32)
    nrm[..., 2] = 1
    bild = {}
    for name, spec in BLATT.items():
        i = NR[name]
        sl = np.s_[(i // 4) * n:(i // 4 + 1) * n, (i % 4) * n:(i % 4 + 1) * n]
        if spec is None:
            c, a, m = samen(n * ss) if name == "samen" else stiel(n * ss)
        else:
            q, b, t, ziel = spec
            if q not in bild:
                bild[q] = quelle(root, q)
            rgb, al, nn = bild[q]
            s = al.shape[0]
            b, t = np.array(b) * s, np.array(t) * s
            # Atlasreste (Streifen, Stiele fremder Blätter) abtrennen: nur das Stück, in dem die Blattmitte liegt
            kern = ndimage.binary_opening(al > .5, iterations=int(s * .004))
            lab, _ = ndimage.label(kern)
            mm = ((b + t) / 2).astype(int)
            um = lab[mm[1] - 8:mm[1] + 9, mm[0] - 8:mm[0] + 9]
            al = al * ndimage.binary_dilation(lab == np.bincount(um[um > 0]).argmax(), iterations=int(s * .0045))
            # der Rand trägt noch Licht vom Fotohintergrund und gäbe helle Säume
            al = al * ndimage.binary_erosion(al > .5, iterations=2 if q.startswith("LeafSet") else 1)
            ax = t - b
            L = np.linalg.norm(ax)
            ax /= L
            qu = np.array([-ax[1], ax[0]])                          # nach rechts, wenn die Spitze oben liegt
            y, x = (np.mgrid[0:n * ss, 0:n * ss] + .5) / (n * ss)
            u, v = (x - .5) / (.97 - FUSS) * L, ((1 - y) - FUSS) / (.97 - FUSS) * L
            px, py = b[0] + qu[0] * u + ax[0] * v, b[1] + qu[1] * u + ax[1] * v
            hol = lambda z: ndimage.map_coordinates(z, [py - .5, px - .5], order=1, mode="constant")
            a = hol(al)
            c = np.stack([hol(rgb[..., k]) for k in range(3)], -1)
            w = a > .6
            c = c * (np.array(ziel) / c[w].mean(0))
            g = np.stack([hol(nn[..., k]) for k in range(3)], -1)
            # Bild-y zeigt nach unten, die Normale der Quelle nach oben: in das gedrehte Blatt umrechnen
            m = np.stack([g[..., 0] * qu[0] - g[..., 1] * qu[1], g[..., 0] * ax[0] - g[..., 1] * ax[1], np.maximum(g[..., 2], .2)], -1)
            halb = np.abs(np.nonzero(w.any(0))[0] / (n * ss) - .5).max()
            print(f"{name}: halbe Breite {halb:.2f} (Netz {HALB[name]})")
        cv = VS.Plain(a[..., None], c * a[..., None], m * a[..., None])
        alt = VS.CELL, VS.OUT_CELL
        VS.CELL, VS.OUT_CELL = n * ss, n
        cc, aa, nn2 = VS.finish(cv)
        VS.CELL, VS.OUT_CELL = alt
        col[sl] = np.dstack([VS.lin2srgb(cc), aa])
        nrm[sl] = nn2
    os.makedirs(out, exist_ok=True)
    Image.fromarray((np.clip(col, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/veg_boden_col.png")
    Image.fromarray(((nrm * .5 + .5) * 255 + .5).astype(np.uint8)).save(f"{out}/veg_boden_nrm.png")


def samen(n):
    """Fruchtstand des Ampfers: dichte grünbraune Knäuel um die Achse, nach oben schmaler"""
    rng = np.random.default_rng(4)
    c, a, m = np.zeros((n, n, 3)), np.zeros((n, n)), np.zeros((n, n, 3)) + [0, 0, 1]
    yy, xx = np.mgrid[0:n, 0:n]
    for _ in range(520):
        t = rng.uniform(.02, .98)
        x, y = .5 + rng.normal(0, .115) * (1 - t * .8), 1 - t
        r = rng.uniform(.012, .022)
        k = np.s_[max(int((y - r) * n), 0):int((y + r) * n) + 1, max(int((x - r) * n), 0):int((x + r) * n) + 1]
        dx, dy = (xx[k] / n - x) / r, (yy[k] / n - y) / r
        ok = dx * dx + dy * dy < 1
        ton = np.array([.075, .070, .026]) * rng.uniform(.6, 1.35) * [rng.uniform(.8, 1.5), 1, 1]
        c[k][ok] = (ton * (1 - .3 * dy[..., None]))[ok]
        a[k][ok] = 1
        m[k][ok] = np.dstack([dx * .6, -dy * .6, np.ones_like(dx)])[ok]
    return c, a, m


def stiel(n):
    x = (np.arange(n) + .5) / n
    gruen, braun = np.array([.060, .082, .028]), np.array([.060, .042, .026])
    rng = np.random.default_rng(5)
    riefe = ndimage.gaussian_filter1d(rng.normal(0, 1, n), n * .008)
    lang = ndimage.gaussian_filter(rng.normal(0, 1, (n, n)), (n * .05, n * .006))
    c = np.where((x < .5)[None, :, None], gruen, braun) * (1 + .18 * riefe / riefe.std() + .15 * lang / lang.std())[..., None]
    return np.clip(c, .01, .3), np.ones((n, n)), np.zeros((n, n, 3)) + [0, 0, 1]


# ------------------------------------------------------------------ Netze
def blatt(mesh, rng, name, p, d, n, laenge, kruemmung=.3, falte=.18, grid=(2, 2), sky=1.0, flex=(.2, .5), phase=None, breit=1.0):
    """Ein Blatt: Grund p, Richtung d, Oberseite n. Es fällt zur Spitze ab (kruemmung) und ist an der Mittelrippe gefaltet"""
    nu, nv = grid
    d = VT.norm(np.asarray(d, float))
    s = VT.norm(np.cross(d, np.asarray(n, float)))
    n = np.cross(s, d)
    h = HALB[name]
    u, v = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1))
    u, v = u.ravel(), v.ravel()
    vv = v * .97                                                    # Höhe in der Zelle; Fuß der Zelle liegt hinter dem Blattgrund
    lang = (vv - FUSS) / (.97 - FUSS) * laenge
    w = u * h / (.97 - FUSS) * laenge * breit
    t = np.maximum(lang / laenge, 0)
    pos = p + np.outer(w, s) + np.outer(lang, d) + np.outer(np.abs(w) * falte - kruemmung * laenge * t * t, n)
    no = VT.norm(n - np.outer(np.sign(np.round(u, 3)) * falte, s) + np.outer(2 * kruemmung * t, d))
    i = NR[name]
    spiegel = 1 if rng.uniform() < .5 else -1
    uv = np.column_stack([(i % 4 + .5 + spiegel * u * h) / 4, (i // 4 + 1 - vv - .012) / 4])
    f = np.interp(t, [0, 1], flex)
    ph = rng.uniform() if phase is None else phase
    c = np.column_stack([np.full(len(u), sky), np.full(len(u), rng.uniform()), np.full(len(u), ph), f])
    idx = []
    for j in range(nv):
        for k in range(nu):
            q = j * (nu + 1) + k
            idx += [q, q + 1, q + nu + 2, q, q + nu + 2, q + nu + 1]
    mesh.add(pos, no, uv, np.zeros((len(u), 2)), np.clip(c, 0, 1), idx)


def rohr(mesh, pts, r0, r1, braun, sky, phase, flex, seiten=3):
    """dünner Stängel als Prisma"""
    pts = np.asarray(pts, float)
    m = len(pts)
    t = np.linspace(0, 1, m)
    a = np.arange(seiten + 1) / seiten * 2 * np.pi
    ri = np.column_stack([np.cos(a), np.zeros(seiten + 1), np.sin(a)])
    pos = (pts[:, None] + ri[None] * (r0 + (r1 - r0) * t)[:, None, None]).reshape(-1, 3)
    k = NR["stiel"]
    u = (k % 4 + (.55 if braun else .08) + .36 * np.tile(np.arange(seiten + 1) / seiten, m)) / 4
    v = (k // 4 + 1 - (.05 + .9 * np.repeat(t, seiten + 1))) / 4
    c = np.column_stack([np.full(len(pos), sky), np.full(len(pos), .5), np.full(len(pos), phase), np.repeat(t * flex, seiten + 1)])
    idx = []
    for j in range(m - 1):
        for i in range(seiten):
            q = j * (seiten + 1) + i
            idx += [q, q + seiten + 1, q + 1, q + 1, q + seiten + 1, q + seiten + 2]
    mesh.add(pos, np.tile(ri, (m, 1)), np.column_stack([u, v]), np.zeros((len(pos), 2)), np.clip(c, 0, 1), idx)


def nessel(lod):
    """Brennnessel, 0,85 m: Gruppe aufrechter Stängel, Blattpaare je Knoten um 90° versetzt, nach oben kleiner und steiler"""
    rng = np.random.default_rng(3)
    mesh = VT.Mesh()
    stiele = [5, 5, 4][lod]
    for s in range(stiele):
        az = s * 2.4 + rng.uniform(-.4, .4)
        aus = np.array([math.cos(az), 0, math.sin(az)])
        fuss = aus * rng.uniform(.03, .16)
        H = [.86, .74, .80, .58, .66][s]
        neig, bogen = rng.uniform(.06, .20), rng.uniform(.02, .12)
        bahn = lambda t: fuss + UP * H * t * (1 - .06 * t) + aus * H * (neig * t + bogen * t * t)
        ph = rng.uniform()
        rohr(mesh, [bahn(t) for t in np.linspace(0, .97, [5, 3, 2][lod])], .0045, .0020, False, .55, ph, .5)
        dreh = rng.uniform(0, 3.1)
        knoten = [9, 5, 3][lod]
        for k in range(knoten):
            t = .16 + .78 * (k / (knoten - 1)) ** .88
            g = np.interp(t, [.1, .35, .65, .95], [.085, .125, .115, .062]) * [1, 1.32, 1.85][lod]
            el = np.interp(t, [.1, .6, .95], [-.05, .25, .75]) + rng.normal(0, .12)
            for q in range(2):
                if lod == 0 and t < .3 and rng.uniform() < .35:
                    continue                                        # unten fallen die Blätter zuerst
                a = dreh + k * math.pi / 2 + q * math.pi + rng.normal(0, .15)
                r = np.array([math.cos(a), 0, math.sin(a)])
                d = r * math.cos(el) + UP * math.sin(el)
                p = bahn(t) + r * g * .16
                name = f"nessel{1 + rng.integers(4)}"
                blatt(mesh, rng, name, p, d, UP * math.cos(el) - r * math.sin(el) + rng.normal(0, .12, 3), g * rng.uniform(.88, 1.12),
                      rng.uniform(.30, .55), .16, [(2, 2), (2, 1), (1, 1)][lod], .30 + .70 * t, (.35 * t, .35 * t + .25), ph)
        if lod < 2:
            for q in range(2 if lod == 0 else 1):
                a = dreh + q * 1.5
                r = np.array([math.cos(a), 0, math.sin(a)])
                blatt(mesh, rng, "trieb", bahn(.95), UP + r * .5, r, .075, .3, .1, (2, 1), 1.0, (.5, .7), ph)
    return mesh.arrays()


def ampfer(lod):
    """Stumpfblättriger Ampfer: Rosette aus großen, überhängenden Blättern, dazu ein Blütenstängel mit braunen Knäueln"""
    rng = np.random.default_rng(11)
    mesh = VT.Mesh()
    zahl = [12, 9, 6][lod]
    for k in range(zahl):
        a = k * 2.39996 + rng.normal(0, .2)
        innen = k / (zahl - 1)
        r = np.array([math.cos(a), 0, math.sin(a)])
        el = math.radians(32 + 42 * innen + rng.normal(0, 7))
        d = r * math.cos(el) + UP * math.sin(el)
        g = (.34 - .12 * innen) * rng.uniform(.85, 1.12) * [1, 1.08, 1.3][lod]
        stiel_l = g * .34
        p0 = r * .015
        p1 = p0 + d * stiel_l
        if lod == 0:
            rohr(mesh, [p0, p1], .0035, .0025, True, .4, .5, .1)
        blatt(mesh, rng, f"ampfer{1 + rng.integers(3)}", p1, d, UP * math.cos(el) - r * math.sin(el) + rng.normal(0, .14, 3), g,
              rng.uniform(.45, .85), .22, [(2, 4), (2, 2), (1, 2)][lod], .45 + .4 * innen, (.08, .32), rng.uniform())
    for s in range([2, 1, 1][lod]):
        a = 1.1 + s * 2.6
        aus = np.array([math.cos(a), 0, math.sin(a)])
        H = [.82, .60][s]
        bahn = lambda t: aus * (.02 + H * .16 * t * t) + UP * H * t
        ph = rng.uniform()
        rohr(mesh, [bahn(t) for t in np.linspace(0, 1, [4, 3, 2][lod])], .005, .002, True, .7, ph, .45)
        for k in range([3, 2, 0][lod]):
            t = .18 + .16 * k
            r = np.array([math.cos(a + k * 2.4), .55, math.sin(a + k * 2.4)])
            blatt(mesh, rng, "ampfer3", bahn(t), r, UP - r * .4, .17 - .03 * k, .5, .2, (2, 2), .75, (.2, .45), ph)
        for k in range([7, 4, 2][lod]):
            t = .52 + .46 * k / [6, 3, 1][lod]
            b = a + k * 2.4
            r = np.array([math.cos(b), 0, math.sin(b)])
            blatt(mesh, rng, "samen", bahn(t), UP + r * (.42 if k % 2 else .15), r, (.17 - .06 * t) * [1, 1.35, 2.0][lod], .1, .5, (2, 1), .95, (.45, .6), ph)
    return mesh.arrays()


def efeu(lod):
    """Efeuteppich, rund 1,2 m: kriechende Triebe, Blätter flach auf kurzen Stielen, Umriss durch die Triebe unregelmäßig"""
    rng = np.random.default_rng(8)
    mesh = VT.Mesh()
    orte = []
    for k in range(11):
        a = k * 2.39996 + rng.normal(0, .3)
        p = np.array([rng.normal(0, .10), rng.normal(0, .10)])
        weit = 0
        ende = rng.uniform(.42, .78)
        seite = 1
        while weit < ende:
            a += rng.normal(0, .22)
            st = rng.uniform(.030, .048)
            p = p + st * np.array([math.cos(a), math.sin(a)])
            weit += st
            seite = -seite
            orte.append((p, a + seite * rng.uniform(.35, 1.2), weit / ende))
    orte = [orte[i] for i in rng.permutation(len(orte))][:[150, 52, 15][lod]]
    for p, a, t in orte:
        r = np.array([math.cos(a), 0, math.sin(a)])
        g = rng.uniform(.050, .085) * (1 - .35 * t) * [1, 1.55, 2.7][lod]
        hoch = rng.uniform(.022, .075) * (1 - .45 * t)
        name = f"jung{1 + rng.integers(2)}" if t > .85 and lod < 2 else f"efeu{1 + rng.integers(4)}"
        blatt(mesh, rng, name, np.array([p[0], hoch, p[1]]), r + UP * rng.uniform(-.15, .30), UP + rng.normal(0, .26, 3), g,
              rng.uniform(.10, .30), .14, [(2, 1), (1, 1), (1, 1)][lod], np.clip(.45 + hoch * 8, 0, 1), (.05, .15))
    return mesh.arrays()


def stammradius(y):
    """Halbmesser der Baumstämme aus veg_trees.py samt Wurzelanlauf, an den fertigen Netzen gemessen"""
    return STAMM * (1 + .68 * math.exp(-max(y, 0) / .42))


STAMM = .30                     # Stammhalbmesser, für den efeu_stamm gebaut ist (Maßstab in der Breite: ground_cover.gd)


def efeu_stamm(lod):
    """Efeu am Stamm: Triebe klettern vom Boden aus verschieden hoch, die Blätter liegen wie Schindeln übereinander"""
    rng = np.random.default_rng(19)
    mesh = VT.Mesh()
    orte = []
    # Bewachsen ist vor allem eine Seite (Mitte bei a = 0), dort reicht der Efeu am höchsten
    for k in range(10):
        a = rng.normal(0, .25) + (k - 4.5) * .46
        y, ende = 0.0, (2.7 * math.exp(-(a / 1.5) ** 2) + .35) * rng.uniform(.7, 1.15)
        while y < ende:
            a += rng.normal(0, .07)
            y += rng.uniform(.040, .075)
            orte.append((a + rng.normal(0, .10), y + rng.normal(0, .03), y / ende))
    orte = [orte[i] for i in rng.permutation(len(orte))][:[190, 80, 32][lod]]
    for a, y, t in orte:
        r = np.array([math.cos(a), 0, math.sin(a)])
        q = np.array([-r[2], 0, r[0]])
        rad = stammradius(y) + rng.uniform(.012, .055) * (1.2 - .7 * t)
        d = -UP * rng.uniform(.25, 1.0) + q * rng.normal(0, .55) + r * rng.uniform(.10, .55)
        g = rng.uniform(.105, .160) * (1 - .40 * t) * [1, 1.45, 2.2][lod]
        blatt(mesh, rng, f"efeu{1 + rng.integers(4)}", r * rad + UP * max(y, .03), d, r + UP * .35 + rng.normal(0, .18, 3), g,
              rng.uniform(.05, .25), .14, [(2, 1), (1, 1), (1, 1)][lod], np.clip(.55 + .35 * t + rng.uniform(-.15, .1), 0, 1), (.03, .10))
    if lod == 0:
        for k in range(3):
            a = (k - 1) * .7
            w = [(a + .10 * math.sin(y * 3 + k), y) for y in np.linspace(0, 1.9 - .3 * k, 5)]
            rohr(mesh, [[math.cos(b) * (stammradius(y) + .006), y,
                         math.sin(b) * (stammradius(y) + .006)] for b, y in w], .009, .005, True, .5, .5, 0)
    return mesh.arrays()


MODELLE = {"nessel_a": nessel, "ampfer_a": ampfer, "efeu_a": efeu, "efeu_stamm": efeu_stamm}


# ------------------------------------------------------------------ Ansicht ohne Spiel
def zeichne(teile, atl, auge, ziel, fov, groesse, stamm=()):
    """Perspektivisches Bild mit Tiefenpuffer. teile = [(v, n, uv, c)] je Dreieck: Felder (m, 3, k)"""
    W, H = groesse
    f = VT.norm(np.array(ziel, float) - auge)
    s = VT.norm(np.cross(f, UP))
    o = np.cross(s, f)
    k = H / 2 / math.tan(math.radians(fov) / 2)
    yy, xx = np.mgrid[0:H, 0:W] + .5
    strahl = f + ((xx - W / 2) / k)[..., None] * s - ((yy - H / 2) / k)[..., None] * o
    tb = np.where(strahl[..., 1] < -1e-4, -auge[1] / np.minimum(strahl[..., 1], -1e-4), 1e9)
    bild = np.zeros((H, W, 3)) + [.40, .47, .52]
    boden = auge + strahl * np.minimum(tb, 60)[..., None]
    rau = np.random.default_rng(1).normal(0, 1, (512, 512))
    rau = ndimage.gaussian_filter(rau, 1.2, mode="wrap") * 2.2
    g = np.array([.085, .062, .042]) * (1 + .35 * rau[(boden[..., 2] * 60).astype(int) % 512, (boden[..., 0] * 60).astype(int) % 512])[..., None]
    bild = np.where((tb < 60)[..., None], g * 1.0, bild)
    tief = np.where(tb < 60, tb, 1e9)
    sonne = VT.norm(np.array([.45, .8, .35]))
    col, nm = atl
    A = col.shape[0]
    for v, n, uv, c in teile:
        r = v - auge
        z = r @ f
        if (z < .15).any():
            continue
        X, Y = W / 2 + (r @ s) / z * k, H / 2 - (r @ o) / z * k
        x0, x1, y0, y1 = int(max(X.min(), 0)), int(min(X.max() + 1, W)), int(max(Y.min(), 0)), int(min(Y.max() + 1, H))
        if x1 <= x0 or y1 <= y0:
            continue
        px, py = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
        den = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        if abs(den) < 1e-6:
            continue
        a = ((Y[1] - Y[2]) * (px - X[2]) + (X[2] - X[1]) * (py - Y[2])) / den
        b = ((Y[2] - Y[0]) * (px - X[2]) + (X[0] - X[2]) * (py - Y[2])) / den
        g3 = np.stack([a, b, 1 - a - b], -1)
        iz = g3 @ (1 / z)
        ok = (g3 >= 0).all(-1) & (1 / np.maximum(iz, 1e-6) < tief[y0:y1, x0:x1])
        if not ok.any():
            continue
        w = g3 / z / iz[..., None]
        t = w @ uv
        q = col[np.clip((t[..., 1] * A).astype(int), 0, A - 1), np.clip((t[..., 0] * A).astype(int), 0, A - 1)]
        ok &= q[..., 3] > .5
        no = VT.norm(w @ n)
        ndl = np.abs(no @ sonne) * .55 + np.maximum(no @ sonne, 0) * .45
        sky = (w @ c[:, 0])
        L = 1.9 * ndl * (.35 + .65 * sky) + .75 * (.6 + .4 * no[..., 1]) * (.34 + .66 * sky)
        bild[y0:y1, x0:x1][ok] = ((q[..., :3] ** 2.2) * L[..., None] * (.86 + .28 * c[0, 1]))[ok]
        tief[y0:y1, x0:x1][ok] = (1 / np.maximum(iz, 1e-6))[ok]
    return np.clip(1.9 * bild / (1 + .6 * bild), 0, 1) ** (1 / 2.2)


def lage(arr, x, z, yaw, s, b=None):
    v, n, uv, _, c, i = arr
    ca, sa = math.cos(yaw), math.sin(yaw)
    R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    b = s if b is None else b
    v, n = (v * [b, s, b]) @ R.T + [x, 0, z], n @ R.T
    t = i.reshape(-1, 3)
    return list(zip(v[t], n[t], uv[t], c[t]))


def ansicht(ordner, ziel):
    col = np.asarray(Image.open(f"{ordner}/veg_boden_col.png"), np.float32) / 255
    atl = col, None
    lods = {n: [f(l) for l in range(3)] for n, f in MODELLE.items()}
    rng = np.random.default_rng(2)
    auge = np.array([0, 1.7, 0.])
    teile = []
    # Efeu links, Nesseln in der Mitte, Ampfer rechts, 2 bis 14 m vor dem Auge, dazu ein bewachsener Stamm
    for name, zahl, cx, breit in (("efeu_a", 60, -2.4, 2.0), ("nessel_a", 26, .8, 1.6), ("ampfer_a", 9, 3.0, 1.0)):
        for _ in range(zahl):
            z = -rng.uniform(1.9, 14)
            x = cx * (-z / 4.5) ** .8 + rng.normal(0, breit * .5) * (-z / 4)
            d = math.hypot(x, z)
            teile += lage(lods[name][0 if d < 6.5 else 1 if d < 14 else 2], x, z, rng.uniform(0, 6.3), rng.uniform(.75, 1.2))
    teile += lage(lods["efeu_stamm"][0], -1.3, -5.2, -1.1, 1.0)
    st = VT.Mesh()
    y = np.linspace(0, 5, 14)
    rohr(st, np.column_stack([np.full(14, -1.3), y, np.full(14, -5.2)]), .31, .26, True, .8, 0, 0, 14)
    teile += lage(st.arrays(), 0, 0, 0, 1)
    bild = zeichne(teile, atl, auge, (0, .55, -4.5), 52, (1500, 850))
    Image.fromarray((bild * 255).astype(np.uint8)).save(ziel, quality=90)
    # Einzelstücke in allen drei Stufen
    reihe = []
    for i, n in enumerate(MODELLE):
        t = []
        for l in range(3):
            t += lage(lods[n][l], (l - 1) * (1.5 if n != "efeu_stamm" else 1.2), 0, .4 if n != "efeu_stamm" else -1.4, 1)
        h = 1.4 if n == "efeu_stamm" else .3
        reihe.append(zeichne(t, atl, np.array([0, 1.7 if h < 1 else 1.6, 3.4 if h < 1 else 5.0]), (0, h, 0), 40, (750, 430)))
    o = np.concatenate([np.concatenate(reihe[:2], 1), np.concatenate(reihe[2:], 1)], 0)
    Image.fromarray((o * 255).astype(np.uint8)).save(ziel.replace(".jpg", "_stufen.jpg"), quality=90)


def main():
    art = sys.argv[1]
    if art == "atlas":
        atlas(sys.argv[2], sys.argv[3])
    elif art == "modelle":
        for n, f in MODELLE.items():
            lods = [f(l) for l in range(3)]
            VT.write_glb(f"{sys.argv[2]}/{n}.glb", n, lods)
            v = lods[0][0]
            print(n, [len(a[5]) // 3 for a in lods], "Dreiecke, Kasten", v.min(0).round(2), v.max(0).round(2))
    else:
        ansicht(sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
