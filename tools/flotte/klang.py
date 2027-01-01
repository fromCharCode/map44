# Klänge der Weißen Flotte, vollständig berechnet (keine Aufnahmen, keine fremden Rechte).
#   python klang.py <zielordner>     braucht numpy
# Schleifen: rad 12 Schaufelschläge je Umdrehung bei 2,4 rad/s, maschine zwei Auspuffschläge je Kurbel und Umdrehung; das Spiel stellt nur die Tonhöhe.
import numpy as np, wave, sys, os
F = 44100; R = 32000; Z = sys.argv[1]; os.makedirs(Z, exist_ok=True); rng = np.random.default_rng(7)


def t(s): return np.arange(int(s * F)) / F


def filt(x, tief, hoch, ring=True):
    # Bandpass im Frequenzbereich; ringförmig gerechnet, darum schließen Schleifen nahtlos
    n = len(x) if ring else len(x) * 2; X = np.fft.rfft(x, n); f = np.fft.rfftfreq(n, 1 / F)
    X *= 1 / np.sqrt(1 + (tief / np.maximum(f, 1e-3)) ** 6) / np.sqrt(1 + (f / hoch) ** 6); return np.fft.irfft(X, n)[:len(x)]


def huelle(n, an, ab):
    e = np.ones(n); a, b = int(an * F), int(ab * F); e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2; e[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2; return e


def ab(name, x, pegel=.8):
    # 32 kHz, 16 bit, mono; Godot packt beim Einlesen selbst (QOA) und wiederholt lückenlos
    n = int(round(len(x) * R / F)); X = np.fft.rfft(x)[:n // 2 + 1]; X = np.pad(X, (0, n // 2 + 1 - len(X))); x = np.fft.irfft(X, n); x = x / np.abs(x).max() * pegel
    with wave.open(f'{Z}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, round(n / R, 2), 's')


def pfeife(s):
    # Dreiklangpfeife: drei Glocken, die beim Öffnen des Ventils hochziehen, dazu Dampfrauschen
    x = t(s); zug = 1 - .06 * np.exp(-x / .07); y = np.zeros_like(x)
    for f, a in ((392, 1), (494, .8), (587, .75)):
        ph = np.cumsum(f * zug * (1 + .003 * filt(rng.normal(size=len(x)), 2, 9) * 20)) / F * 2 * np.pi
        for h, b in ((1, 1), (2, .34), (3, .2), (4, .07), (5, .04)): y += a * b * np.sin(ph * h + h)
    r = filt(rng.normal(size=len(x)), 1400, 7000); return (y * .3 + r * .9) * huelle(len(x), .06, .28)


def mit_hall(x, s=1.1, a=.25):
    n = int(s * F); h = rng.normal(size=n) * np.exp(-np.arange(n) / F * 4.5); h = filt(h, 150, 2500); m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m); z = np.zeros(m); z[:len(x)] = x; return z + y / np.abs(y).max() * np.abs(x).max() * a


ab('pfeife', mit_hall(pfeife(1.7), 1.6)); ab('pfeife_kurz', mit_hall(pfeife(.55), 1.4))
x = t(1.6); g = np.zeros_like(x)
for s, st in ((0, 1), (.17, .9)):                                   # Telegrafenglocke: Doppelschlag
    u = np.maximum(x - s, 0); g += st * (x >= s) * sum(a * np.sin(2 * np.pi * f * u) * np.exp(-u * d) for f, a, d in ((1310, 1, 4), (2790, .6, 7), (4620, .35, 12), (6900, .2, 20)))
ab('telegraf', g * huelle(len(x), .001, .2), .6)
U = 2 * np.pi / 2.4; n = int(U * F); y = np.zeros(n)                 # Schaufelrad: 12 Schläge, jeder etwas anders
for k in range(12):
    m = int(.34 * F); u = np.arange(m) / F; st = rng.uniform(.7, 1.1)
    p = filt(rng.normal(size=m), 90, 900 + rng.uniform(0, 500), False) * np.exp(-u * 13) * np.minimum(u / .012, 1) + .5 * filt(rng.normal(size=m), 1200, 6000, False) * np.exp(-u * 9) * np.minimum(u / .05, 1)
    i = (int((k + rng.uniform(-.06, .06)) * n / 12) + np.arange(m)) % n; np.add.at(y, i, p * st)
ab('rad_schleife', y + .22 * filt(rng.normal(size=n), 300, 5000) * y.std() * 3)
y = np.zeros(n)                                                       # Maschine: weiche Dampfschläge, Klappern der Kreuzköpfe
for k in range(4):
    m = int(.5 * F); u = np.arange(m) / F; p = filt(rng.normal(size=m), 60, 700, False) * np.minimum(u / .05, 1) * np.exp(-u * 7)
    np.add.at(y, (int(k * n / 4) + np.arange(m)) % n, p)
    m = int(.12 * F); u = np.arange(m) / F; p = np.sin(2 * np.pi * 210 * u) * np.exp(-u * 45) * .5 + np.sin(2 * np.pi * 95 * u) * np.exp(-u * 30)
    np.add.at(y, (int((k + .45) * n / 4) + np.arange(m)) % n, p * y.std() * 2.2)
ab('maschine_schleife', y + .15 * filt(rng.normal(size=n), 2000, 8000) * y.std())
n = 3 * F; x = np.arange(n) / F; y = sum(a * np.sin(2 * np.pi * f * x + p) for f, a, p in ((36, 1, 0), (72, .8, 1), (108, .5, 2), (144, .35, .4), (216, .2, 1.7))) * (1 + .25 * np.sin(2 * np.pi * 12 * x))
ab('diesel_schleife', y + filt(rng.normal(size=n), 60, 500) * 1.2, .7)
n = 4 * F; y = filt(rng.normal(size=n), 250, 3500); l = filt(rng.normal(size=n), .3, 2.2); ab('wasser_schleife', y * (1 + .35 * l / l.std()).clip(.2), .7)
x = t(1.1); ab('stoss', np.sin(2 * np.pi * (52 + 30 * np.exp(-x * 18)) * x) * np.exp(-x * 5) + .5 * filt(rng.normal(size=len(x)), 80, 600) * np.exp(-x * 9))
