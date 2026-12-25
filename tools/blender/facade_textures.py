"""Materialfelder für Fassaden und Dächer bauen: je acht Oberflächen als Texturfeld (Texture2DArray, 4 x 2 Kacheln).

  Blender -b -P tools/blender/facade_textures.py -- [ordner_mit_rohbildern]

Quellen: Poly Haven (CC0, https://polyhaven.com) in 2K; fehlende Rohbilder werden in den Ordner geladen. Zwei Dach-
Oberflächen stammen aus dem vorhandenen Bestand (ambientCG, CC0, godot/assets/textures), der Biberschwanz wird gerechnet
(typische Dresdner Dachdeckung mit Segmentschnitt, dafür gibt es keine passende freie Vorlage).

Ausgabe nach godot/assets/textures/facade/:
  walls_alb.jpg, walls_nrh.jpg     Wände:  0 Rauputz, 1 alter Glattputz, 2 Sandstein, 3 Sandsteinquader verwittert,
                                           4 Verblendklinker, 5 Sichtbeton, 6 Waschbeton, 7 feinkörniger Sandstein
  roofs_alb.jpg, roofs_nrh.jpg     Dächer: 0 Biberschwanz, 1 Falzziegel, 2 Schiefer, 3 alte Hohlpfanne, 4 Kies,
                                           5 Bitumenbahn, 6 besandete Bahn, 7 Blech
Albedo ist je Kanal auf den Mittelwert normiert (Mittel = 0,4 linear): Der Shader multipliziert mit der Gebäudefarbe und
2,5 und trifft damit die gewünschte Helligkeit, egal wie hell das Foto war. nrh: R/G = Normale (OpenGL), B = Rauheit.
"""
import json
import os
import subprocess
import sys

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEX = os.path.join(ROOT, "godot", "assets", "textures")
OUT = os.path.join(TEX, "facade")
RAW = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else "/tmp/facade_raw"
N = 1024
MEAN = 0.4

# (Quelle, Glättung großer Helligkeitsflecken 0..1, Kontrast)
WALLS = [("plastered_wall", 1.0, 1.0), ("plastered_wall_03", 0.35, 0.9), ("sandstone_blocks_04", 0.6, 1.0),
         ("large_sandstone_blocks_01", 0.3, 0.8), ("red_brick", 0.5, 1.0), ("concrete_wall_008", 0.4, 1.0),
         ("gravel_embedded_concrete", 0.8, 1.0), ("gravel_concrete", 0.8, 1.0)]
ROOFS = [("#biber", 0.0, 1.0), ("roof_tiles", 0.6, 0.85), ("grey_roof_01", 0.6, 1.0), ("roof_09", 0.5, 0.85),
         ("@roof_flat", 0.6, 1.0), ("bitumen", 0.2, 1.0), ("tarred_gravel", 0.6, 1.0), ("@metal_painted", 0.6, 0.8)]


def fetch(name, kind):
    path = os.path.join(RAW, f"{name}_{kind}.jpg")
    if os.path.exists(path):
        return path
    os.makedirs(RAW, exist_ok=True)
    key = {"diff": ("Diffuse", "diff", "diffuse"), "nor": ("nor_gl",), "rough": ("Rough", "rough")}[kind]
    info = json.loads(subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", f"https://api.polyhaven.com/files/{name}"],
                                     capture_output=True, text=True, check=True).stdout)
    for k in key:
        if k in info:
            subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", info[k]["2k"]["jpg"]["url"], "-o", path], check=True)
            return path
    raise SystemExit(f"{name}: {kind} nicht gefunden")


def source(name, kind):
    if name.startswith("@"):
        return os.path.join(TEX, name[1:], {"diff": "albedo.jpg", "nor": "normal.jpg", "rough": "roughness.jpg"}[kind])
    return fetch(name, kind)


def read(path):
    buf = oiio.ImageBuf(path)
    a = np.asarray(buf.get_pixels(oiio.FLOAT), dtype=np.float32)
    if a.shape[2] < 3:
        a = np.repeat(a[:, :, :1], 3, axis=2)
    a = a[:, :, :3]
    f = a.shape[0] // N
    if f > 1:                                                # Flächenmittel statt Punktabtastung
        a = a[:N * f, :N * f].reshape(N, f, N, f, 3).mean(axis=(1, 3))
    return a


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def to_srgb(a):
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def blur(a, sigma):
    """Gauß-Weichzeichner mit Umlauf (Kachel bleibt nahtlos)."""
    fy = np.fft.fftfreq(a.shape[0])[:, None]
    fx = np.fft.rfftfreq(a.shape[1])[None, :]
    g = np.exp(-2.0 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy))
    return np.stack([np.fft.irfft2(np.fft.rfft2(a[:, :, c]) * g, s=a.shape[:2]) for c in range(3)], axis=2)


def noise(rng, sigma):
    """Nahtloses Rauschen der Körnung sigma (Pixel), auf Mittel 0 und Streuung 1 normiert."""
    a = blur(np.repeat(rng.standard_normal((N, N, 1)), 3, axis=2), sigma)[:, :, 0]
    return (a - a.mean()) / (a.std() + 1e-9)


def biber():
    """Biberschwanzdeckung: 16 Ziegel je 18 cm, 18 Reihen je 16 cm auf 2,88 m. Liefert Farbe (linear), Normale, Rauheit."""
    rng = np.random.default_rng(44)
    size, cols, rows = 2.88, 16, 18
    w, e = size / cols, size / rows
    px = size / N
    yy, xx = np.mgrid[0:N, 0:N]
    x = (xx + 0.5) * px
    y = size - (yy + 0.5) * px                               # nach oben = dachaufwärts
    rise, thick = 0.042, 0.016
    best_h = np.full((N, N), -1.0)
    tile_id = np.zeros((N, N, 2), int)
    edge = np.zeros((N, N))
    jit = rng.uniform(-1, 1, (rows, cols, 3))
    base = np.floor(y / e).astype(int)
    for dk in (0, -1, -2):                                   # oberster passender Ziegel gewinnt
        k = base + dk
        ofs = (k % 2) * 0.5
        cx = x / w + ofs
        c = np.floor(cx).astype(int)
        u = (cx - c) - 0.5
        j = jit[k % rows, c % cols]
        yb = k * e + rise * (np.abs(u) * 2.0) ** 2.6 + j[:, :, 0] * 0.0025
        gap = np.abs(u) * w > w * 0.5 - 0.0016
        ok = (y >= yb) & ~gap & (best_h < 0)
        h = thick * 2.0 - (y - yb) / (2.0 * e) * thick + j[:, :, 1] * 0.0015 + u * j[:, :, 2] * 0.0035
        best_h = np.where(ok, h, best_h)
        edge = np.where(ok, y - yb, edge)
        tile_id[ok] = np.stack([k % rows, c % cols], axis=2)[ok]
    best_h = np.where(best_h < 0, 0.002, best_h)
    # Verschattung: tiefer als das Umfeld = dunkel (unter der Ziegelkante, in den Stoßfugen)
    soft = blur(np.repeat(best_h[:, :, None], 3, axis=2), 2.2)[:, :, 0]
    ao = np.clip(1.0 - np.maximum(soft - best_h, 0.0) / thick * 1.7, 0.35, 1.0)
    grain = noise(rng, 0.8) * 0.0002 + noise(rng, 2.5) * 0.0003
    hh = best_h + grain
    gx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) / (2 * px)
    gy = (np.roll(hh, 1, 0) - np.roll(hh, -1, 0)) / (2 * px)
    gx, gy = np.clip(gx, -1.2, 1.2), np.clip(gy, -1.2, 1.2)
    n = np.stack([-gx, -gy, np.ones_like(gx)], axis=2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    # Brandfarben je Ziegel, Flechten und Regenspuren darüber
    pal = np.array([[0.30, 0.105, 0.052], [0.34, 0.13, 0.065], [0.25, 0.085, 0.045], [0.21, 0.085, 0.055], [0.29, 0.12, 0.075], [0.15, 0.075, 0.055]])
    pick = rng.choice(len(pal), (rows, cols), p=[0.3, 0.22, 0.2, 0.14, 0.09, 0.05])
    col = pal[pick] * rng.uniform(0.86, 1.14, (rows, cols, 1))
    a = col[tile_id[:, :, 0], tile_id[:, :, 1]]
    a = a * (1.0 + 0.10 * noise(rng, 1.2)[:, :, None] * 0.6 + 0.10 * noise(rng, 14.0)[:, :, None])
    lich = np.clip((noise(rng, 5.0) * 0.6 + noise(rng, 30.0) * 0.8 - 1.5) * 1.2, 0.0, 1.0)[:, :, None]
    a = a * (1 - lich * 0.55) + np.array([0.20, 0.19, 0.13]) * lich * 0.55
    low = np.clip(1.0 - edge / 0.03, 0.0, 1.0)[:, :, None]      # Schmutzkante am Ziegelfuß
    a = a * (1.0 - 0.28 * low) * ao[:, :, None]
    rough = np.clip(0.80 + 0.05 * noise(rng, 3.0) + 0.1 * lich[:, :, 0], 0.55, 1.0)
    return a.astype(np.float32), (n * 0.5 + 0.5).astype(np.float32), rough.astype(np.float32)


def sheet(entries, name):
    alb = np.zeros((2 * N, 4 * N, 3), np.float32)
    nrh = np.zeros((2 * N, 4 * N, 3), np.float32)
    for i, (src, flat, con) in enumerate(entries):
        if src == "#biber":
            lin, nor, rough = biber()
        else:
            lin, nor, rough = to_lin(read(source(src, "diff"))), read(source(src, "nor")), read(source(src, "rough"))[:, :, 0]
        low = blur(lin, 90.0)
        mean = lin.mean(axis=(0, 1), keepdims=True)
        rel = (lin / np.maximum(low, 1e-4)) * flat + (lin / np.maximum(mean, 1e-4)) * (1.0 - flat)
        rel = 1.0 + (rel - 1.0) * con
        rel /= rel.mean(axis=(0, 1), keepdims=True)
        xy = nor[:, :, :2] * 2.0 - 1.0
        xy -= xy.mean(axis=(0, 1), keepdims=True)            # Aufnahmeschräge entfernen: sonst kippt die ganze Wand
        y, x = (i // 4) * N, (i % 4) * N
        alb[y:y + N, x:x + N] = to_srgb(rel * MEAN)
        nrh[y:y + N, x:x + N, :2] = np.clip(xy * 0.5 + 0.5, 0, 1)
        nrh[y:y + N, x:x + N, 2] = rough
        print(f"{name}[{i}] {src}: Mittel {mean.ravel().round(3)} Rauheit {rough.mean():.2f} Relief {np.abs(xy).mean():.3f}")
    os.makedirs(OUT, exist_ok=True)
    for arr, suf in ((alb, "alb"), (nrh, "nrh")):
        spec = oiio.ImageSpec(arr.shape[1], arr.shape[0], 3, oiio.UINT8)
        spec.attribute("CompressionQuality", 93)
        spec.attribute("jpeg:subsampling", "4:4:4")
        out = oiio.ImageOutput.create(os.path.join(OUT, f"{name}_{suf}.jpg"))
        out.open(os.path.join(OUT, f"{name}_{suf}.jpg"), spec)
        out.write_image(np.ascontiguousarray(arr))
        out.close()


sheet(WALLS, "walls")
sheet(ROOFS, "roofs")
