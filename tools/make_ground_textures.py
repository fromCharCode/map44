"""Bodentexturen fürs Gelände: godot/assets/textures/ground/<schicht>/{albedo,normal,rh}.jpg (2048²)

  python tools/make_ground_textures.py <ordner mit entpackten ambientCG-2K-JPG-Sätzen>

Quellen (CC0, https://ambientcg.com/view?id=<ID>): siehe SETS. Der Ordner enthält je Satz ein Unterverzeichnis mit dem
Namen der ID (Inhalt von <ID>_2K-JPG.zip). Granitplatten, Bordsteingranit und die Schadensschicht (Risse,
Fugenverguss, Flecken) entstehen hier rechnerisch.

albedo: auf realistische Reflexion eingestellt (Zielwert je Kanal, linear), Fugenverschattung eingerechnet
normal: OpenGL-Richtung (Grün nach oben)
rh:     R = Rauheit, G = Höhe 0..1 (Überblenden nach Höhe, Parallaxe, Nässe in Fugen), B = frei

Danach tools/segmentpflaster.py laufen lassen, sonst wird das Segmentbogenpflaster (setts_fan) in der Ferne fleckig.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "godot" / "assets" / "textures" / "ground"
N = 2048

# Schicht: (Quelle, Kachel in m, Ziel-Albedo linear RGB, Sättigung, Anteil Fugenschatten, Kontrast)
SETS = {
    "asphalt_a": ("Asphalt031", 2.2, (0.088, 0.087, 0.085), 0.3, 0.0, 0.85),
    "asphalt_b": ("Asphalt023S", 1.6, (0.104, 0.102, 0.097), 0.45, 0.6, 0.9),
    "setts_large": ("PavingStones070", 1.75, (0.172, 0.168, 0.162), 0.5, 1.0, 1.05),
    "setts_fan": ("PavingStones151", 5.4, (0.172, 0.165, 0.154), 0.55, 1.0, 0.9),
    "gravel": ("Gravel035", 1.9, (0.150, 0.143, 0.132), 0.7, 0.8, 1.0),
    "grass": ("Grass008", 2.0, (0.080, 0.106, 0.036), 0.6, 0.6, 1.1),
    "grass_wild": ("Grass004", 1.7, (0.088, 0.101, 0.038), 0.7, 0.6, 1.0),
    "forest_floor": ("ScatteredLeaves009", 1.7, (0.082, 0.060, 0.037), 0.55, 0.8, 1.0),
    "mud_bank": ("Ground091", 2.0, (0.170, 0.143, 0.108), 0.7, 0.5, 1.0),
    "slabs_concrete": ("PavingStones112", 2.0, (0.225, 0.223, 0.210), 0.6, 0.8, 0.9),
    "sandstone": ("Bricks084", 2.5, (0.215, 0.185, 0.135), 0.6, 0.8, 1.0),
    "mosaic": ("PavingStones147", 3.4, (0.190, 0.184, 0.173), 0.6, 1.0, 1.0),
}
# Großflächige Unterschiede (Flecken, einzelne auffällige Stellen) machen die Wiederholung der Kachel sichtbar: alles
# über dieser Größe (Streuung in m) wird um den Anteil dahinter ausgeglichen, Makrovariation liefert der Shader.
FLAT = {"asphalt_a": (0.10, 0.95), "asphalt_b": (0.09, 0.95), "grass": (0.12, 0.85), "grass_wild": (0.12, 0.8),
        "gravel": (0.12, 0.85), "forest_floor": (0.16, 0.75), "mud_bank": (0.18, 0.7), "mosaic": (0.35, 0.8),
        "setts_large": (0.35, 0.7), "setts_fan": (0.6, 0.8), "slabs_concrete": (0.5, 0.6), "sandstone": (0.6, 0.5)}
MADE = {"slabs_granite": 4.0, "damage": 8.0, "granite": 1.0}


def lin(a):
    a = np.asarray(a, dtype=np.float32) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def save(name, alb, nrm, rough, height):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(alb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(d / "albedo.jpg", quality=90, subsampling=0)
    Image.fromarray(nrm.astype(np.uint8)).save(d / "normal.jpg", quality=91, subsampling=0)
    rh = np.stack([rough, height, np.zeros_like(rough)], -1)
    Image.fromarray((np.clip(rh, 0, 1) * 255 + 0.5).astype(np.uint8)).save(d / "rh.jpg", quality=92, subsampling=0)


def normal_from(h_m, px_m):
    """Normale aus Höhe in Metern (kachelbar)"""
    gx = (np.roll(h_m, -1, 1) - np.roll(h_m, 1, 1)) / (2 * px_m)
    gy = (np.roll(h_m, -1, 0) - np.roll(h_m, 1, 0)) / (2 * px_m)
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n * 0.5 + 0.5) * 255


def noise(sigma_px, seed):
    """kachelbares weiches Rauschen, Mittel 0, Streuung 1"""
    r = np.random.default_rng(seed).standard_normal((N, N)).astype(np.float32)
    g = gaussian_filter(r, sigma_px, mode="wrap") if sigma_px > 0 else r
    return (g - g.mean()) / (g.std() + 1e-9)


def scan_set(src, name):
    sid, _tile, target, sat, ao_amt, contrast = SETS[name]
    d = src / sid

    def img(kind, mode):
        f = d / f"{sid}_2K-JPG_{kind}.jpg"
        if not f.exists():
            return None
        im = Image.open(f).convert(mode)
        if im.height * 2 == im.width:                       # halbhohe Sätze: zweimal übereinander
            im2 = Image.new(mode, (im.width, im.width))
            im2.paste(im, (0, 0))
            im2.paste(im, (0, im.height))
            im = im2
        return np.asarray(im.resize((N, N), Image.LANCZOS) if im.size != (N, N) else im)

    a = lin(img("Color", "RGB"))
    g = (a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))[..., None]
    a = g + (a - g) * sat
    m = a.mean((0, 1))
    a = a * (np.array(target, dtype=np.float32) / m)
    tm = float(np.dot(target, [0.2126, 0.7152, 0.0722]))
    lum = (a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))[..., None]
    a = a * ((np.maximum(lum, 1e-4) / tm) ** (contrast - 1.0))
    ao = img("AmbientOcclusion", "L")
    if ao is not None and ao_amt > 0:
        a = a * (1.0 - ao_amt * (1.0 - ao[..., None].astype(np.float32) / 255.0))
    h = img("Displacement", "L").astype(np.float32)
    if name in FLAT:
        sig, amt = FLAT[name]
        px = sig / _tile * N
        for c in range(3):
            low = gaussian_filter(a[..., c], px, mode="wrap")
            a[..., c] *= (float(a[..., c].mean()) / np.maximum(low, 1e-4)) ** amt
        h = h - amt * (gaussian_filter(h, px, mode="wrap") - h.mean())
    a = a * (np.array(target, dtype=np.float32) / a.mean((0, 1)))
    lo, hi = np.percentile(h, [1, 99])
    h = np.clip((h - lo) / max(hi - lo, 1), 0, 1)
    rough = img("Roughness", "L").astype(np.float32) / 255.0
    save(name, srgb(a), img("NormalGL", "RGB"), rough, h)


def granite_grain(seed, px_mm):
    """Feldspat hell, Quarz grau, Glimmer dunkel; Korn 2 bis 5 mm (Lausitzer Granit). Rückgabe: linearer Grauwert um 1"""
    k = 1.0 / px_mm
    a = noise(1.3 * k, seed)
    b = noise(0.9 * k, seed + 1)
    c = noise(2.4 * k, seed + 2)
    v = np.ones((N, N), dtype=np.float32)
    v += 0.10 * np.clip(c, -2, 2)
    v += 0.30 * np.clip((a - 0.7) * 1.6, 0, 1)
    v -= 0.20 * np.clip((-a - 0.6) * 1.6, 0, 1)
    v -= 0.52 * np.clip((b - 1.25) * 2.2, 0, 1)
    return v


def make_granite():
    """Bordstein- und Rinnengranit ohne Fugen, 1 m"""
    px = 1000.0 / N
    v = granite_grain(11, px)
    big = noise(180, 5)
    col = np.array([0.232, 0.226, 0.215], dtype=np.float32)
    a = col * (v * (1 + 0.05 * big))[..., None]
    h = 0.0006 * noise(3, 21) + 0.0008 * noise(9, 22) + 0.001 * noise(34, 23)
    save("granite", srgb(a), normal_from(h, px / 1000.0), 0.80 + 0.05 * noise(5, 31), 0.5 + 0.12 * noise(9, 22))


def make_slabs():
    """Granitplatten der Gründerzeit-Gehwege: Reihen von 0,5 m, Plattenlängen 0,55 bis 1,15 m, enge Fugen"""
    tile = MADE["slabs_granite"]
    px = tile / N
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    grain = granite_grain(41, px * 1000.0)
    grain2 = granite_grain(47, px * 1000.0)
    warm = noise(260, 7)
    wob = noise(24, 8) * 0.0022 + noise(6, 9) * 0.0009            # unregelmäßige Kanten
    rows = 8
    rh = N // rows
    alb = np.zeros((N, N, 3), np.float32)
    hgt = np.zeros((N, N), np.float32)
    rough = np.zeros((N, N), np.float32)
    joint = np.zeros((N, N), np.float32)
    for r in range(rows):
        y0 = r * rh
        n = int(rng.integers(4, 7))
        w = rng.uniform(0.7, 1.35, n)
        cuts = np.concatenate([[0], np.cumsum(w / w.sum())]) * N
        off = rng.uniform(0, N)
        xr = (xx[y0:y0 + rh] - off) % N
        idx = np.clip(np.searchsorted(cuts, xr, side="right") - 1, 0, n - 1)
        l, rgt = cuts[idx], cuts[idx + 1]
        dx = np.minimum(xr - l, rgt - xr) * px
        dy = np.minimum(yy[y0:y0 + rh] - y0, y0 + rh - yy[y0:y0 + rh]) * px
        rad = 0.018
        qx, qy = np.maximum(rad - dx, 0), np.maximum(rad - dy, 0)
        dist = np.minimum(np.minimum(dx, dy), rad) - 0.0 * qx
        both = (qx > 0) & (qy > 0)
        dist = np.where(both, rad - np.hypot(qx, qy), dist)       # abgerundete Ecken
        dist = dist + wob[y0:y0 + rh]
        tone = rng.normal(1.0, 0.085, n)[idx]
        hue = rng.normal(0.0, 0.03, n)[idx]
        pick = rng.random(n)[idx] > 0.5
        g = np.where(pick, grain[y0:y0 + rh], grain2[y0:y0 + rh])
        c = np.stack([0.262 * (1 + hue), np.full_like(hue, 0.256), 0.245 * (1 - hue)], -1)
        tilt = rng.normal(0, 0.0016, n)[idx] * (yy[y0:y0 + rh] - y0 - rh / 2) / (rh / 2) + rng.normal(0, 0.0012, n)[idx]
        edge = np.clip(dist / 0.010, 0, 1)
        j = 1.0 - np.clip((dist - 0.0035) / 0.0025, 0, 1)
        alb[y0:y0 + rh] = c * (tone * g * (0.80 + 0.20 * np.clip(dist / 0.03, 0, 1)))[..., None]
        hgt[y0:y0 + rh] = tilt - 0.0035 * (1 - edge) ** 2 - 0.009 * j
        rough[y0:y0 + rh] = 0.78
        joint[y0:y0 + rh] = j
    # Risse quer durch einzelne Platten, Laufspur-Schmutz, Kaugummi
    dirt = np.clip(0.5 + 0.5 * noise(60, 71) * 0.7 + 0.25 * noise(14, 72), 0, 1)
    alb *= (1.0 - 0.16 * dirt)[..., None]
    alb *= (1 + 0.04 * warm)[..., None]
    gum = np.zeros((N, N), np.float32)
    for _ in range(26):
        cx, cy, rr = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(5, 9)
        ddx = np.abs(xx - cx)
        ddy = np.abs(yy - cy)
        dd = np.hypot(np.minimum(ddx, N - ddx), np.minimum(ddy, N - ddy))
        gum = np.maximum(gum, np.clip((rr - dd) / 2.5, 0, 1))
    alb = alb * (1 - 0.42 * gum[..., None])
    jc = np.array([0.060, 0.055, 0.045], np.float32) * (1 + 0.35 * noise(4, 77))[..., None]
    moss = np.clip(noise(50, 78) - 0.7, 0, 1)[..., None]
    jc = jc * (1 - moss) + np.array([0.045, 0.06, 0.02], np.float32) * moss
    alb = alb * (1 - joint[..., None]) + jc * joint[..., None]
    hgt += 0.0005 * noise(2.2, 81) * (1 - joint) + 0.0006 * noise(7, 82)
    rough = rough + 0.05 * noise(6, 83) + 0.14 * joint - 0.1 * gum
    h01 = np.clip((hgt + 0.014) / 0.018, 0, 1)
    save("slabs_granite", srgb(alb), normal_from(hgt, px), rough, h01)


def voronoi(n, seed, warp, wsig):
    """Abstand zur Zellgrenze (px) und Kantenkennung; kachelbar, verwackelt"""
    rng = np.random.default_rng(seed)
    pts = rng.uniform(0, N, (n, 2))
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    qx = (xx + noise(wsig, seed + 1) * warp + noise(wsig / 5, seed + 2) * warp * 0.22 + noise(3, seed + 6) * 0.9) % N
    qy = (yy + noise(wsig, seed + 3) * warp + noise(wsig / 5, seed + 4) * warp * 0.22 + noise(3, seed + 7) * 0.9) % N
    t = cKDTree(pts, boxsize=N)
    d, i = t.query(np.stack([qx.ravel(), qy.ravel()], -1), k=2, workers=4)
    p0, p1 = pts[i[:, 0]], pts[i[:, 1]]
    dv = np.abs(p0 - p1)
    sep = np.hypot(np.minimum(dv[:, 0], N - dv[:, 0]), np.minimum(dv[:, 1], N - dv[:, 1]))
    e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.maximum(sep, 1))
    a, b = np.minimum(i[:, 0], i[:, 1]), np.maximum(i[:, 0], i[:, 1])
    kid = np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233) * 43758.5453))[0]
    return e.reshape(N, N).astype(np.float32), kid.reshape(N, N).astype(np.float32)


def make_damage():
    """Schadensschicht 8 m: albedo R = Risse, G = Fugenverguss (Bitumenband), B = Flecken (Öl, Kaugummi, Schmutz)"""
    px = MADE["damage"] / N
    e1, k1 = voronoi(20, 101, 60, 90)
    w1 = 1.1 + 0.6 * np.clip(noise(40, 111), -1.2, 2)
    c1 = np.clip(1.4 - e1 / np.maximum(w1, 0.35), 0, 1) * (k1 > 0.45)
    e2, k2 = voronoi(900, 201, 9, 24)                          # Netzrisse, nur in Nestern
    nest = np.clip((noise(130, 211) - 1.0) * 1.8, 0, 1)
    c2 = np.clip(1.5 - e2 / 0.9, 0, 1) * nest * (k2 > 0.12)
    crack = np.clip(np.maximum(c1, c2), 0, 1)
    e3, k3 = voronoi(7, 301, 90, 120)
    ws = (0.032 + 0.007 * noise(18, 311)) / px
    seal = np.clip((ws - e3) / 1.6 + 0.5, 0, 1) * (k3 > 0.62)
    seal = seal * np.clip(1.25 + 0.5 * noise(9, 312), 0, 1)
    rng = np.random.default_rng(9)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    st = np.zeros((N, N), np.float32)
    for i in range(70):
        cx, cy = rng.uniform(0, N, 2)
        r = rng.choice([5, 8, 14, 30, 60], p=[0.4, 0.28, 0.17, 0.1, 0.05]) * rng.uniform(0.7, 1.3)
        dx, dy = np.abs(xx - cx), np.abs(yy - cy)
        dx, dy = np.minimum(dx, N - dx), np.minimum(dy, N - dy)
        q = np.hypot(dx, dy * rng.uniform(0.7, 1.4)) / r
        st = np.maximum(st, np.clip(1.15 - q, 0, 1) ** 0.7 * rng.uniform(0.35, 0.95))
    st = np.clip(st * (1 + 0.35 * noise(5, 401)), 0, 1)
    h = -0.004 * crack * (1 - seal) + 0.0025 * seal
    a = np.stack([crack * (1 - seal), seal, st], -1)
    save("damage", a, normal_from(gaussian_filter(h, 0.7, mode="wrap"), px), 0.85 - 0.4 * seal, 0.7 - 0.6 * crack + 0.1 * seal)


def main():
    src = Path(sys.argv[1])
    only = set(sys.argv[2:])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ".gdignore").write_text("")
    for name in SETS:
        if not only or name in only:
            scan_set(src, name)
            print(name, flush=True)
    for name, fn in (("granite", make_granite), ("slabs_granite", make_slabs), ("damage", make_damage)):
        if not only or name in only:
            fn()
            print(name, flush=True)
    tiles = {k: v[1] for k, v in SETS.items()}
    tiles.update(MADE)
    (OUT / "ground.json").write_text(json.dumps({k: {"tile_size_m": v, "source": SETS[k][0] if k in SETS else "rechnerisch"} for k, v in tiles.items()}, indent=1))


if __name__ == "__main__":
    main()
