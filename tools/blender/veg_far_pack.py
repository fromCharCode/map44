"""Fernbaum-Ansichten (godot/scripts/dev/veg_impostor.gd) verkleinern, Farben über den Rand fortsetzen und als
Mip-Ketten für veg_pack.gd ablegen.

Aufruf:  python tools/blender/veg_far_pack.py <aufnahmen> <ausgabe>
Ergebnis: veg_far_col (Farbe + Alpha), veg_far_nrm (Normale oktaedrisch in RG, Himmelssicht B, Tiefe A)
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veg_sprays as VS  # noqa: E402


def half(x):
    h, w = x.shape[:2]
    if h == 1:
        return x
    x = x[:h // 2 * 2, :w // 2 * 2]
    return x.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))


def chain(col, nrm):
    a = col[..., 3:4].copy()
    cov = (a > .5).mean()
    w = np.maximum(a, .004)
    c, n, wa = col[..., :3] * w, nrm * w, w
    oc, on = [], []
    while True:
        s = a[..., 0]
        if len(oc) and s.shape[0] > 12:
            lo, hi = 1.0, 8.0
            for _ in range(18):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if (s * m > .5).mean() < cov else (lo, m)
            s = s * hi
        oc.append((np.clip(np.dstack([VS.lin2srgb(c / wa), s]), 0, 1) * 255 + .5).astype(np.uint8))
        on.append((np.clip(n / wa, 0, 1) * 255 + .5).astype(np.uint8))
        if a.shape[0] == 1:
            return oc, on
        c, n, wa, a = half(c), half(n), half(wa), half(a)


def main():
    src, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    info = json.load(open(f"{src}/far.json"))
    N, F, SS = int(info["grid"]), int(info["frame"]), int(info["ss"])
    full = N * F * SS
    pack = dict(veg_far_col=dict(size=N * F, kind="bc7", layers=[]), veg_far_nrm=dict(size=N * F, kind="bc7", layers=[]))
    for i, nm in enumerate(info["order"]):          # Reihenfolge = TreeModels.TREES
        if nm not in info["models"]:                # nicht neu aufgenommen: veg_pack.gd behält die vorhandene Schicht
            for arr in pack:
                pack[arr]["layers"].append("")
            continue
        p = [np.fromfile(f"{src}/{nm}_{k}.f16", np.float16).reshape(full, full, 4).astype(np.float32) for k in range(3)]
        a = (p[0][..., 3] > .5).astype(np.float32)[..., None]
        dat = np.dstack([p[0][..., :3] * a, p[1][..., :3] * a, p[2][..., :1] * a, a])
        for _ in range(int(np.log2(SS))):
            dat = half(dat)
        al = dat[..., 7:8]
        val = dat[..., :7] / np.maximum(al, 1e-4)
        # je Ansicht den nächsten belegten Bildpunkt in die Leere fortsetzen
        for y in range(N):
            for x in range(N):
                w_ = (slice(y * F, (y + 1) * F), slice(x * F, (x + 1) * F))
                hole = al[w_][..., 0] < .3
                if hole.all():
                    continue
                idx = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
                v = val[w_][idx[0], idx[1]]
                v[..., 6] = np.where(hole, np.where(v[..., 6] > 0, v[..., 6], .5), v[..., 6])
                val[w_] = v
        oc, on = chain(np.dstack([val[..., :3], al]), val[..., 3:7])
        for arr, m in (("veg_far_col", oc), ("veg_far_nrm", on)):
            fn = f"{arr}_{i}.raw"
            open(f"{out}/{fn}", "wb").write(b"".join(q.tobytes() for q in m))
            pack[arr]["layers"].append(fn)
        print(nm, "Deckung", round(float((al > .5).mean()), 3), "Farbe", np.round((val[..., :3] * al).sum((0, 1)) / al.sum(), 3), flush=True)
    pack["veg_far_col"]["meta"] = dict(dims=[[info["models"][k]["cy"], info["models"][k]["rad"]] if k in info["models"] else None for k in info["order"]])
    json.dump(pack, open(f"{out}/pack.json", "w"), indent=1)


if __name__ == "__main__":
    main()
