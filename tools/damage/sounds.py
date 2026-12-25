"""Schleifen für Unfallfolgen selbst erzeugen: Metall auf Asphalt, Dampf aus dem Kühler, Feuer, platter Reifen, Getriebe.
Aufruf: python sounds.py <zielordner>. Alles aus Rauschen und gedämpften Schwingern, keine fremden Aufnahmen."""
import sys, wave, os
import numpy as np

R = 44100
rng = np.random.default_rng(7)


def band(x, f0, f1):
    """Bandpass im Frequenzbild: Anfang und Ende passen dadurch von selbst aneinander."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / R)
    g = 1 / (1 + (f0 / np.maximum(f, 1)) ** 4) / (1 + (f / f1) ** 4)
    return np.fft.irfft(X * g, len(x))


def norm(x, peak):
    return x / np.abs(x).max() * peak


def save(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    rms = np.sqrt(np.mean(x ** 2))
    print(f"{os.path.basename(path)}: {len(x)/R:.2f} s, Spitze {np.abs(x).max():.2f}, RMS {rms:.3f}, Nahtsprung {abs(x[0]-x[-1]):.4f}")


def ring(exc, freqs, q, gains):
    """Resonanzen des Blechs: Anregung mit abklingenden Schwingern falten (kreisförmig, also nahtlos)."""
    n = len(exc)
    t = np.arange(n) / R
    h = np.zeros(n)
    for f, qq, g in zip(freqs, q, gains):
        h += g * np.exp(-t * np.pi * f / qq) * np.sin(2 * np.pi * f * t)
    return np.fft.irfft(np.fft.rfft(exc) * np.fft.rfft(h), n)


def scrape(sec=3.0):
    n = int(sec * R)
    slow = band(rng.standard_normal(n), 3, 14)
    slow = np.clip(0.55 + 0.45 * slow / slow.std(), 0.05, 1.8)
    rough = band(rng.standard_normal(n), 60, 260)
    exc = band(rng.standard_normal(n), 500, 9000) * slow * (0.6 + 0.4 * np.abs(rough / rough.std()))
    f = np.array([410, 873, 1391, 2110, 2874, 3920, 5230])
    y = ring(exc, f, [9, 14, 22, 26, 30, 34, 30], [0.5, 0.8, 1.0, 0.9, 0.7, 0.45, 0.3])
    return norm(0.72 * norm(y, 1) + 0.28 * norm(exc, 1), 0.8)


def hiss(sec=3.0):
    n = int(sec * R)
    slow = band(rng.standard_normal(n), 0.5, 5)
    x = band(rng.standard_normal(n), 2600, 11000) * (1 + 0.25 * slow / slow.std())
    b = band(rng.standard_normal(n), 180, 700)
    gur = np.clip(band(rng.standard_normal(n), 4, 12), 0, None)
    return norm(norm(x, 0.8) + 0.35 * norm(b * gur, 1), 0.6)


def fire(sec=5.0):
    n = int(sec * R)
    slow = band(rng.standard_normal(n), 0.6, 6)
    x = norm(band(rng.standard_normal(n), 40, 420) * (1 + 0.45 * slow / slow.std()), 0.55)
    cr = np.zeros(n)
    for _ in range(int(sec * 16)):
        i = rng.integers(0, n)
        m = int(R * rng.uniform(0.002, 0.012))
        s = rng.standard_normal(m) * np.exp(-np.linspace(0, 6, m)) * rng.uniform(0.1, 1.0) ** 2
        np.add.at(cr, (i + np.arange(m)) % n, s)
    return norm(x + 0.8 * norm(band(cr, 700, 9000), 1), 0.75)


def flat(sec=1.0, beats=8):
    """Acht Umdrehungen je Schleife; das Fahrzeugskript passt die Abspielrate an die Raddrehzahl an."""
    n = int(sec * R)
    x = np.zeros(n)
    for k in range(beats):
        i = int(k * n / beats)
        m = int(R * 0.09)
        t = np.arange(m) / R
        s = np.sin(2 * np.pi * (62 + 10 * rng.random()) * t) * np.exp(-t * 42) + 0.35 * band(rng.standard_normal(m), 150, 1400) * np.exp(-t * 60)
        s *= np.minimum(t / 0.0015, 1.0)            # weicher Anlauf, sonst knackt es an der Nahtstelle
        np.add.at(x, (i + np.arange(m)) % n, s * rng.uniform(0.8, 1.0))
    return norm(x + 0.08 * band(rng.standard_normal(n), 200, 1800), 0.8)


def rattle(sec=2.4):
    """Loses Blech im Fahrtwind: unregelmäßige kurze Schläge mit Blechresonanz."""
    n = int(sec * R)
    exc = np.zeros(n)
    i = 0
    while i < n - R // 20:
        m = int(R * 0.004)
        exc[i:i + m] += rng.standard_normal(m) * np.exp(-np.linspace(0, 5, m)) * rng.uniform(0.15, 1.0) ** 1.6
        i += int(R * rng.uniform(0.035, 0.12))
    y = ring(exc, np.array([188, 342, 611, 987, 1530, 2380]), [6, 9, 11, 14, 16, 16], [0.7, 1.0, 0.8, 0.6, 0.4, 0.25])
    return norm(y, 0.7)


def exhaust(sec=1.2, rpm=2400):
    """Auspuff ohne Schalldämpfer: zwei Zündungen je Umdrehung, das Fahrzeugskript passt die Abspielrate an."""
    n = int(sec * R)
    k = int(round(sec * rpm / 60 * 2))
    x = np.zeros(n)
    for j in range(k):
        i = int(j * n / k)
        m = int(R * 0.030)
        t = np.arange(m) / R
        s = np.sin(2 * np.pi * 88 * t) * np.exp(-t * 75) + 0.55 * band(rng.standard_normal(m), 120, 900) * np.exp(-t * 110)
        np.add.at(x, (i + np.arange(m)) % n, s * np.minimum(t / 0.001, 1.0) * rng.uniform(0.75, 1.0))
    return norm(norm(x, 1) + 0.12 * norm(band(rng.standard_normal(n), 300, 2600), 1), 0.75)


def gear(sec=2.0, mesh=640, shaft=16):
    """Angeschlagenes Getriebe: singender Zahneingriff, der mit jeder Wellenumdrehung an- und abschwillt, dazu Mahlen."""
    n = int(sec * R)
    t = np.arange(n) / R
    wob = 0.35 * np.sin(2 * np.pi * shaft * t) + 0.2 * np.sin(2 * np.pi * shaft / 4 * t + 1.0)
    x = sum(g * np.sin(2 * np.pi * mesh * k * t + 0.9 * k * wob) for k, g in ((1, 1.0), (2, 0.55), (3, 0.3), (5, 0.12)))
    x *= 0.55 + 0.45 * np.clip(np.sin(2 * np.pi * shaft * t) + 0.4 * np.sin(2 * np.pi * shaft * 0.5 * t), -1, 1)
    slow = band(rng.standard_normal(n), 8, 60)
    grind = band(rng.standard_normal(n), 300, 3200) * np.clip(slow / slow.std(), 0, None)
    return norm(norm(x, 0.6) + 0.7 * norm(grind, 1), 0.7)


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for name, fn in dict(scrape_loop=scrape, hiss_loop=hiss, fire_loop=fire, flat_loop=flat, rattle_loop=rattle, exhaust_loop=exhaust, gear_loop=gear).items():
    save(os.path.join(out, name + ".wav"), fn())
