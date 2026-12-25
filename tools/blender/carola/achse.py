"""Achse, Höhen und Bauteilfolge der Königin-Carola-Brücke in Spielkoordinaten (x Ost, z Süd, y über 112,77 m NHN).
s läuft ab dem Mittelpunkt zwischen den beiden Sandsteingruppen am Altstädter Rampenkopf nach Norden, t quer (Ost +)."""
import math

X0, Z0, AZ0 = 1203.8, -136.4, 1.55                # Mitte der Gruppen, Azimut der Rampe in Grad (Ost +)
BOEGEN = [(163.5, 211.5, -200.0), (399.35, 493.35, 650.0)]      # von, bis, Halbmesser (rechts +)
MITTE = 305.4                                     # Brückenmitte
H0 = 4.90                                         # Fahrbahn in Brückenmitte
WASSER = -7.57
TEILE = [                                         # Name, von, bis
    ("Widerlager Altstadt", 160.0, 163.5), ("Flutöffnung A1", 163.5, 184.98), ("Zwischenpfeiler A", 184.98, 189.74),
    ("Flutöffnung A2", 189.74, 211.5), ("Uferpfeiler A", 211.5, 219.5), ("Stromöffnung Altstadt", 219.5, 271.75),
    ("Strompfeiler A", 271.75, 277.55), ("Mittelöffnung", 277.55, 333.3), ("Strompfeiler N", 333.3, 339.1),
    ("Stromöffnung Neustadt", 339.1, 391.35), ("Uferpfeiler N", 391.35, 399.35), ("Flutöffnung N1", 399.35, 419.68),
    ("Zwischenpfeiler N1", 419.68, 422.68), ("Flutöffnung N2", 422.68, 442.88), ("Gruppenpfeiler", 442.88, 447.88),
    ("Flutöffnung N3", 447.88, 467.63), ("Zwischenpfeiler N2", 467.63, 470.63), ("Flutöffnung N4", 470.63, 490.38),
    ("Widerlager Neustadt", 490.38, 493.35)]


def _k(s):
    for a, b, r in BOEGEN:
        if a <= s < b:
            return 1.0 / r
    return 0.0


def _tab(n=6400, ds=0.1, s0=-20.0):
    a = math.radians(AZ0)
    x, z = X0 + math.sin(a) * s0, Z0 - math.cos(a) * s0
    res = []
    for i in range(n):
        res.append((x, z, a))
        a2 = a + _k(s0 + (i + 0.5) * ds) * ds
        m = (a + a2) / 2
        x, z, a = x + math.sin(m) * ds, z - math.cos(m) * ds, a2
    return res


TAB = _tab()


def ort(s, t=0.0):
    """Lage (x, z) und Azimut an der Station s, t Meter rechts der Achse"""
    f = max(0.0, min((s + 20.0) / 0.1, len(TAB) - 1.001))
    i = int(f)
    k = f - i
    x, z, a = (TAB[i][j] * (1 - k) + TAB[i + 1][j] * k for j in range(3))
    return x + math.cos(a) * t, z + math.sin(a) * t, a


def fahrbahn(s):
    """Höhe der Fahrbahn in der Achse: Parabel auf 120 m, 1:72, an beiden Enden ausgerundet bis zum heutigen Platz"""
    d = abs(s - MITTE)
    if d <= 60.0:
        return H0 - d * d / 8640.0
    y = lambda q: H0 - 60.0 ** 2 / 8640.0 - (q - 60.0) / 72.0
    if s < MITTE:                                 # Altstadt: 1:72 bis zum Widerlager, 30 m Ausrundung, Rampe bis 2,40 an den Gruppen
        a, b = 163.5, 133.5
        n = (y(MITTE - a) - (a - b) * (1 / 72.0) / 2 - 2.40 + 0) / (b + (a - b) / 2)
        if s >= a:
            return y(d)
        if s >= b:
            u = a - s
            return y(MITTE - a) - u / 72.0 + (1 / 72.0 - n) * u * u / (2 * (a - b))
        yb = y(MITTE - a) - (a - b) / 72.0 + (1 / 72.0 - n) * (a - b) / 2
        return max(yb - n * (b - s), 2.30)
    a, b, n = 493.35, 513.35, 0.0045              # Neustadt: dahinter flach zum Carolaplatz
    if s <= a:
        return y(d)
    if s <= b:
        u = s - a
        return y(a - MITTE) - u / 72.0 + (1 / 72.0 - n) * u * u / (2 * (b - a))
    return y(a - MITTE) - (b - a) / 72.0 + (1 / 72.0 - n) * (b - a) / 2 - n * (s - b)


if __name__ == "__main__":
    for n, a, b in TEILE:
        x, z, w = ort((a + b) / 2)
        print("%-24s s %6.2f bis %6.2f  Weite %5.2f  Mitte (%7.1f; %7.1f)  Azimut %5.1f  Fahrbahn %5.2f" % (n, a, b, b - a, x, z, math.degrees(w), fahrbahn((a + b) / 2)))
    print("Höhen:", ", ".join("s %d: %.2f" % (s, fahrbahn(s)) for s in (-17, 0, 50, 100, 133, 163, 211, 305, 400, 493, 515, 560, 600)))
    print("größte Neigung %.4f" % max(abs(fahrbahn(s + 1) - fahrbahn(s)) for s in range(-17, 610)))
