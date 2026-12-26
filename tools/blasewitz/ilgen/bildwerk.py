"""Bildwerk der Villa Ilgen zusammensetzen: Giebelfelder, Krönungen, Greifen und Fensterpalmetten an ihre Plätze, dazu die gemeinsame Karte.

Die Karte (relief.png) hält je Bildpunkt die Normale in den Achsen des Modells und die Verschattung der Falten, wie fig_tex in landmark_stone.gdshader sie liest.
Aufteilung von oben: Relief der Gartenseite, Relief der Prellerstraße, zwei Reihen mit den Greifen (je Greif Schauseite und Rückseite),
eine Reihe mit den Innenseiten ihrer Flügel. Krönung und
Fensterpalmette liegen in den Ecken der Relieffelder, die das Giebeldreieck frei lässt."""
import math
import os

import numpy as np

import relief
import kroenung
from figur import setzen
from netz import Netz, UP, WURZEL, st, v

KARTE = os.path.join(WURZEL, "godot", "assets", "models", "blasewitz", "ilgen", "relief.png")
UNTEN = 2 * relief.KARTE[1] + 2 * kroenung.FELD[1]
BREIT, HOCH = 2048, UNTEN + kroenung.INNEN[1]
ZINK = "Glatt#70736f"


class Bildwerk:
    def __init__(self, drehung):
        """drehung: 3 x 3 vom Hausraster in die Achsen des Modells"""
        self.D = drehung
        self.bild = np.zeros((HOCH, BREIT, 4), np.uint8)
        self.bild[...] = (128, 128, 255, 255)
        self.r = {"S": relief.garten(), "W": relief.preller()}
        self.ecke = {}
        for i, (w, (k, _)) in enumerate(self.r.items()):
            for z in ("krone", "palmette", "stele"):
                self.ecke[w, z] = kroenung.stempeln(k, z)
        self.krone, self.palme = kroenung.giebelkrone((0, 1, 2)), kroenung.fensterpalmette((0, 1))
        self.ei = kroenung.stele((0, 1))
        self.greif = [kroenung.greif(False, (0, 1, 2)), kroenung.greif(True, (0, 1, 2))]
        self.fertig = set()

    def achsen(self, R, spiegel=False, rueck=False):
        """Spalten: rechts, hoch, vor im Modell"""
        A = np.array([R.u * (-1 if spiegel else 1), UP, R.a], float).T
        return self.D @ A @ (np.diag([-1.0, 1, -1]) if rueck else np.eye(3))

    def eintragen(self, k, ox, oy, A):
        if (ox, oy) in self.fertig:
            return
        self.fertig.add((ox, oy))
        b = k.bild(A)
        self.bild[oy:oy + b.shape[0], ox:ox + b.shape[1]] = b

    def giebelfeld(self, n, R, w, x, fw, spitze, t, s):
        k, A = self.r[w]
        reihe = "SW".index(w)
        self.eintragen(k, 0, reihe * relief.KARTE[1], self.achsen(R))
        alter = 0.45 if w == "S" else 0.52
        relief.feld(n, R, x, fw, 5.20, spitze, t, k, reihe, HOCH, alter if s == 0 or w == "S" else 0.60, "IlgenRelief" if w == "S" else "IlgenReliefW")
        if w == "W":                                        # schwarze Kruste, wo Regen und Ruß liegen bleiben: Schoß, Arme, Faltenrücken (Foto 1615)
            hell = max(float(np.percentile(np.concatenate([P[:, 2] for _, _, P, _ in A[s]]), 55)), 1e-3) if s == 0 else 1.0

            def alter(P, N):
                h = np.maximum((spitze - 5.20) * (1 - np.abs(P[:, 0]) / fw), 0.12)
                schoss = np.clip((P[:, 2] / hell - 0.75) / 0.5, 0, 1) * np.clip((0.56 - P[:, 1] / h) / 0.10, 0, 1)
                fleck = 0.5 + 0.5 * np.sin(P[:, 0] * 11.0 + 5.0 * P[:, 1]) * np.sin(P[:, 1] * 15.0 + 3.0 * P[:, 0])
                return np.clip(0.40 + schoss * (0.35 + 0.45 * fleck) + 0.5 * np.clip(N[:, 1] - 0.1, 0, 1), 0.2, 1.0)
        if s == 0:                                           # ab der mittleren Stufe trägt die Karte allein
            teile = A[s] if w == "S" else [("IlgenReliefW" if q[0] == "IlgenRelief" else q[0], *q[1:]) for q in A[s]]
            setzen(n, teile, R, x, 5.20, t, uv=relief.uv(k, reihe, HOCH), alter=alter)

    def stempel(self, n, R, w, z, teile, x, y, t, mass, alter, stein, haut="IlgenRelief"):
        """Zierteil, dessen Vorderseite in der Ecke des Relieffelds liegt. w None: ohne Karte, reine Geometrie"""
        if w is None:
            return setzen(n, [(stein, st(alter, 0.0), P, N) for _, _, P, N in teile], R, x, y, t, mass)
        k = self.r[w][0]
        dx, dy = self.ecke[w, z]
        u = relief.uv(k, "SW".index(w), HOCH)
        setzen(n, kroenung.aufteilen(teile, stein, alter, haut), R, x, y, t, mass, uv=lambda P: u(P + [dx, dy, 0]))

    def giebelkrone(self, n, R, w, x, y, t, s, alter, stein, haut):
        self.stempel(n, R, w, "krone", self.krone[s], x, y, t, 1.08, alter, stein, haut)

    def fensterpalmette(self, n, R, w, x, y, t, mass, s, alter=0.4, stein="Stein#c2b59f"):
        self.stempel(n, R, w if s == 0 else None, "palmette", self.palme[s], x, y, t, mass, alter, stein)

    def stele(self, n, R, w, x, y, t, s, alter=0.4, stein="Stein#c2b59f"):
        self.stempel(n, R, w if s == 0 else None, "stele", self.ei[s], x, y, t, 1 / 2.3, alter, stein)

    def greifen(self, n, R, w, x, ab, y, t, s):
        """zwei Greifen, die nach außen blicken"""
        kk, A = self.greif["SW".index(w)]
        for i, spiegel in enumerate((False, True)):
            sg = -1 if spiegel else 1
            sp = 2 * "SW".index(w) + i
            uvs = []
            for r in range(4):
                ox, oy = (sp * 2 + r) % 4 * kroenung.FELD[0], 2 * relief.KARTE[1] + (sp * 2 + r) // 4 * kroenung.FELD[1]
                if r > 1:
                    ox, oy = (sp * 2 + r - 2) * kroenung.INNEN[0], UNTEN
                k, hinten, _ = kk[r]
                self.eintragen(k, ox, oy, self.achsen(R, spiegel, hinten))
                uvs.append(lambda P, k=k, ox=ox, oy=oy: np.c_[((P[:, 0] - k.x0) / k.d + ox) / BREIT, ((k.y1 - P[:, 1]) / k.d + oy) / HOCH])
            um = np.array([-1.0, 1, -1])
            for mat, farbe, P, N in A[s]:
                q = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3])
                q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12)
                vorn, hint = q[:, 2] > .12, q[:, 2] < -.12
                i0, i1 = np.zeros((2, len(q)), bool)
                if s < 2:
                    v0, v1 = kk[0][0].sichtbar(P), kk[1][0].sichtbar(P * um)
                    z = P[:, 2].reshape(-1, 3).mean(1)
                    i0 = vorn & ~v0 & (z < -.05) & kk[2][0].drin(P) & kk[2][0].sichtbar(P)
                    i1 = hint & ~v1 & (z > .05) & kk[3][0].drin(P * um) & kk[3][0].sichtbar(P * um)
                    vorn, hint = vorn & v0, hint & v1
                rest = ~(vorn | hint | i0 | i1)
                for m, u in ((vorn, uvs[0]), (hint, lambda P: uvs[1](P * um)), (i0, uvs[2]), (i1, lambda P: uvs[3](P * um)), (rest, None)):
                    m = np.repeat(m, 3)
                    if m.any():
                        setzen(n, [("IlgenGreif" if u else mat, farbe, P[m], N[m])], R, x + sg * ab, y, t, 1.0, spiegel, u)

    def schreiben(self, datei=KARTE):
        from figur import png
        png(datei, self.bild)
