"""Lage der Außenanlagen am Heizkraftwerk in Spielkoordinaten (x, z, Höhe über BASE_HEIGHT).

Zäune und Mauer nach OSM und dem Kartenstand des Spiels, Höhen aus dem Geländemodell (hofhoehen.json, alle 5 m ein Punkt), Hallen aus dem
Stadtmodell mit Höhen aus dem Laserscan. Fernwärmeleitungen nach OSM, Oberkante aus dem Laserscan.
"""
import json
import math
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hofhoehen.json')) as _d:
    _L = json.load(_d)

ZAEUNE = [_L[k] for k in ('zaun_nord', 'zaun_west', 'zaun_west2', 'zaun_west3', 'laerm_zaun')]
MAUER = _L['mauer']
# Ringwand um den Kühlturm nach dem Laserscan: Halbmesser 31 m, 5 m hoch, im Osten offen für die Rohre
_R = lambda w, r=31.0: (-1341.5 + r * math.cos(math.radians(w)), 642.5 + r * math.sin(math.radians(w)))
LAERMWAND = [(*_R(w), 7.45) for w in range(76, 301, 8)]

# Betongerüst der früheren Kohleentladung: Achse, Geländehöhe, Felder. Oberkante und Breite aus dem Laserscan, Teilung aus dem Hofbild.
# Nördlich endet es heute vor der Nossener Brücke
GERUEST = ((-1408.2, 893.0), (-1330.6, 689.6), 8.0, 36)
U, O = 9.95, 14.55                                   # Achse der Rohre: flach neben dem Gerüst, ab dem Kühlturm hoch auf Stützen
LEITUNGEN = [
    [(-1410.87, 890.39, U), (-1390.30, 836.53, U), (-1385.90, 824.6, U), (-1336.6, 695.2, U), (-1334.9, 690.7, O), (-1329.6, 684.72, O), (-1320.84, 661.5, O), (-1315.58, 635.47, O), (-1312.58, 620.05, O), (-1313.39, 618.54, O),
     (-1321.09, 617.05, O), (-1322.07, 615.62, O), (-1321.19, 610.85, O), (-1319.58, 609.96, O), (-1312.27, 611.31, O), (-1310.8, 610.31, O), (-1306.14, 585.14, O), (-1306.15, 565.75, O)],
    [(-1306.15, 565.75, O), (-1277.78, 565.83, O)],
]

# Hallen: Schauseite zuerst. Die südliche Halle mit Tor und Fensterband steht so auf dem Foto von der Nossener Brücke, die jüngeren
# Anbauten davor sind nur im Laserscan und im Stadtmodell belegt und folgen ihr in Farbe und Teilung.
_T = lambda s, b=4.3, y=7.8, h=4.4: (0, 'tor', s, s + b, y, y + h)
HALLEN = [
    dict(R=[(-1420.01, 786.08), (-1395.3, 795.58), (-1391.31, 785.21), (-1416.03, 775.71)], y0=7.3, yo=14.4, mat='KHalleG',
         offen=[(0, 'tor', 1.25, 5.75, 7.8, 12.35), (0, 'band', 7.6, 12.0, 11.45, 12.4), (0, 'band', 13.9, 18.3, 11.45, 12.4), (0, 'band', 19.4, 20.9, 10.1, 11.1)]),
    dict(R=[(-1416.03, 775.71), (-1385.32, 787.51), (-1378.16, 768.87), (-1408.87, 757.07)], y0=7.3, yo=14.7, mat='KHalleG', kuppeln=((.22, .5), (.50, .5), (.78, .5))),
    dict(R=[(-1408.87, 757.07), (-1378.16, 768.87), (-1371.32, 751.15), (-1402.01, 739.34)], y0=7.3, yo=17.5, mat='KHalleW'),
    dict(R=[(-1392.06, 743.15), (-1374.27, 750.01), (-1370.54, 740.35), (-1388.47, 733.79)], y0=7.3, yo=13.4, mat='KHalleG'),
    dict(R=[(-1387.18, 734.28), (-1372.68, 739.9), (-1370.54, 734.35), (-1385.02, 728.77)], y0=7.3, yo=12.8, mat='KHalleG'),
    dict(R=[(-1412.04, 808.47), (-1400.53, 813.07), (-1395.93, 801.51), (-1407.43, 796.92)], y0=7.3, yo=13.9, mat='KHalleG'),
    dict(R=[(-1400.53, 813.07), (-1389.02, 817.67), (-1384.42, 806.11), (-1395.93, 801.51)], y0=7.3, yo=17.5, mat='KHalleW'),
    dict(R=[(-1363.0, 667.2), (-1359.3, 670.6), (-1356.1, 666.9), (-1359.9, 663.6)], y0=7.0, yo=12.2, mat='KHalleG', offen=[(0, 'tor', 1.6, 3.4, 7.5, 10.0)]),
    dict(R=[(-1419.21, 826.42), (-1392.46, 837.1), (-1385.3, 819.15), (-1412.04, 808.47)], y0=7.3, yo=14.6, mat='KHalleG',
         offen=[_T(2.0), _T(9.0), _T(16.0), (0, 'band', 22.6, 27.0, 11.2, 12.4)]),
    dict(R=[(-1419.34, 837.25), (-1406.33, 842.33), (-1403.84, 835.96), (-1416.86, 830.88)], y0=7.3, yo=13.8, mat='KHalleG', offen=[_T(1.5, 3.6)]),
    dict(R=[(-1465.75, 852.15), (-1460.39, 854.2), (-1457.06, 845.47), (-1462.42, 843.42)], y0=7.2, yo=12.8, mat='KHalleG', offen=[(0, 'tor', 1.6, 4.0, 7.7, 10.4)]),
    dict(R=[(-1458.47, 833.32), (-1452.67, 835.34), (-1449.65, 826.72), (-1455.45, 824.69)], y0=7.0, yo=10.0, mat='KHalleG', offen=[(0, 'tor', 1.9, 4.2, 7.5, 9.6)]),
    dict(R=[(-1483.45, 995.08), (-1465.77, 1001.94), (-1461.98, 992.13), (-1479.64, 985.27)], y0=7.8, yo=12.5, mat='KHalleG', offen=[(0, 'tor', 2.0, 5.6, 8.3, 11.6), (0, 'band', 8.0, 16.0, 10.4, 11.5)]),
]
# Langer Altbau an der Fabrikstraße, Fenster großteils zugemauert; Öffnungen am Hofbild gemessen (Fehler 1 Bildpunkt, rund 12 cm).
# Die Strecke zwischen 23 und 36 m verdeckt auf dem Foto ein Pfeiler, die Seite zu den Wohnhäusern ist nicht belegt
GIEBELHALLEN = [
    dict(R=[(-1480.26, 799.07), (-1429.13, 732.22), (-1439.33, 724.46), (-1490.35, 791.36)], y0=6.7, yt=13.25, yf=15.0, mat='KPutz', giebel='KPutz', dach='KDachR', offen=[
        (0, 'zu', 2.29, 3.16, 9.6, 11.3), (0, 'zu', 5.69, 6.58, 9.6, 11.3), (0, 'zu', 7.7, 8.45, 9.6, 11.3), (0, 'zu', 10.97, 11.82, 9.6, 11.3), (0, 'zu', 12.83, 13.6, 9.6, 11.3), (0, 'zu', 14.47, 15.09, 9.6, 11.3),
        (0, 'zu', 19.62, 20.51, 9.6, 11.3), (0, 'zu', 21.32, 22.38, 9.6, 11.3), (0, 'zu', 36.91, 37.8, 9.5, 11.2), (0, 'zu', 38.69, 39.56, 9.5, 11.2), (0, 'zu', 40.39, 41.26, 9.5, 11.2), (0, 'zu', 42.27, 43.16, 9.5, 11.2),
        (0, 'zu', 44.18, 45.06, 9.5, 11.2), (0, 'zu', 45.81, 46.64, 9.5, 11.2), (0, 'zu', 47.5, 48.4, 9.5, 11.2), (0, 'zu', 50.88, 51.8, 9.5, 11.2), (0, 'zu', 52.86, 53.6, 9.5, 11.2), (0, 'zu', 63.31, 64.21, 9.5, 11.2),
        (0, 'zu', 68.62, 69.62, 9.5, 11.2), (0, 'zu', 70.42, 71.31, 9.5, 11.2), (0, 'zu', 72.07, 72.97, 9.5, 11.2), (0, 'zu', 75.66, 76.57, 9.5, 11.2), (0, 'zu', 77.35, 78.27, 9.5, 11.2), (0, 'zu', 81.03, 81.96, 9.5, 11.2),
        (0, 'klein', 38.89, 39.51, 11.36, 12.2), (0, 'klein', 40.69, 41.28, 11.36, 12.2), (0, 'klein', 42.37, 43.0, 11.36, 12.2), (0, 'klein', 44.16, 44.74, 11.36, 12.2), (0, 'klein', 45.91, 46.55, 11.36, 12.2), (0, 'klein', 47.63, 48.25, 11.36, 12.2),
        (0, 'klein', 51.08, 51.82, 11.36, 12.2), (0, 'klein', 52.88, 53.48, 11.36, 12.2), (0, 'klein', 65.11, 65.81, 11.36, 12.2), (0, 'klein', 68.66, 69.38, 11.36, 12.2), (0, 'klein', 70.46, 71.1, 11.36, 12.2), (0, 'klein', 72.11, 72.84, 11.36, 12.2),
        (0, 'klein', 75.7, 76.4, 11.36, 12.2), (0, 'klein', 77.39, 78.06, 11.36, 12.2), (3, 'zu', 2.16, 3.25, 12.22, 13.8), (3, 'zu', 5.7, 6.71, 12.22, 13.55), (3, 'klein', 5.95, 6.47, 13.6, 14.03), (3, 'zu', 9.38, 10.31, 12.22, 13.8),
        (3, 'zu', 5.87, 6.72, 9.35, 11.15), (3, 'zu', 9.42, 10.32, 9.35, 11.15), (3, 'klein', 0.6, 1.15, 9.3, 11.8), (3, 'klein', 3.02, 3.5, 9.3, 11.8),
    ]),
    # Halle an der Bahn: Farben und Lichtfelder vom Kühlturmfoto und vom Luftbild, Tore sind angenommen
    dict(R=[(-1269.39, 635.38), (-1199.56, 640.95), (-1196.36, 601.03), (-1266.17, 595.42)], y0=6.6, yt=17.75, yf=19.45, mat='KHalleC', giebel='KGiebelG', dach='KDachB',
         offen=[(1, 'tor', 17.5, 22.5, 7.4, 12.4), (3, 'tor', 17.5, 22.5, 7.4, 12.4)],
         luken=[((i + .5) / 11, d, r) for i in range(11) for d in (.32, .70) for r in (-1, 1)]),
]
VORDAECHER = [((-1480.26, 799.07), (-1429.13, 732.22), 54.9, 63.1, 12.35, 10.95, 2.8)]

# Tor an der Fabrikstraße mit Fußgängerschleuse, dazu der Zaun bis zum Bestand; am Foto von der Fabrikstraße auf das Gelände gerechnet
TORE = [((-1471.4, 835.0), (-1472.2, 830.1), 8.05)]
DREHKREUZE = [((-1469.4, 827.6), (-.35, -.94), 8.0)]
ZAEUNE.append([(-1463.57, 870.57, 8.25), (-1468.5, 858.0, 8.2), (-1473.2, 846.0, 8.15), (-1472.4, 838.8, 8.1), (-1471.4, 835.2, 8.05)])
SCHRANKEN = [((-1574.0, 838.0), (5.0, -6.6), 7.95), ((-1476.0, 981.0), (4.5, -1.8), 8.5), ((-1388.0, 856.0), (4.6, -1.8), 8.15), ((-1379.4, 671.6), (.55, -1.2), 7.3)]
