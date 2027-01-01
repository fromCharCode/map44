"""Historische Straßenbahnwagen des Dresdner Straßenbahnmuseums, aus Maßen zusammengesetzt.

Längen, Höhen, Achsstände, Raddurchmesser, Lage von Fenstern und Türen: Typenübersicht der Verkehrsbetriebe mit bemaßten Ansichten.
Farben, Stirnformen und Einrichtung nach Fotos. Nicht vermaßt und deshalb geschätzt: Kastenbreiten, Tiefe der Stirnrundungen, Sitzteilung
der Beiwagen. Firmen- und Stadtwappen fehlen, Nummern und Ziele setzt das Spiel.
"""
from wagenlib import *

CREME, WEISS, ROT, GELB, BRAUN = 'TwCreme', 'TwWeiss', 'TwRot', 'TwGelb', 'TwBraun'


def stirn(xs, b, l2, zf, pfeil, r):
    return rundung([(xs, b), (l2 - pfeil, zf), (l2 - pfeil * .26, zf * .5), (l2, 0)], [0, r, .3, 0])


def kantig(*P, r=.05):
    return rundung(list(P), r, 2)


def neigung(xs, l2, yb, yo, vorn=0.0, seite=0.0, unten=0.0, yu=.35):
    def f(V):
        x, y, z = V[:, 0], V[:, 1], V[:, 2]
        w = np.clip((np.abs(x) - xs) / (l2 - xs), 0, 1)
        t = np.clip((y - yb) / (yo - yb), 0, 1.6)
        u = np.clip((yb - y) / (yb - yu), 0, 1) ** 2
        return np.stack([x - np.sign(x) * w * (vorn * t + unten * u), y, z * (1 - seite * t - .4 * unten * u * w)], 1)
    return f


# Seiten: 'r' rechts, 'l' links, 'b' beide, 'd' beide um die Mitte gedreht (Zweirichtungswagen)
HECHT = dict(b=1.10, lack=CREME, linie=BRAUN, einrichtung='quer', holz='TwHolzDunkel', rahmen=CREME, dach='TwDachgrau', stoss='rost', unten='TwGruengrau', decke='TwInnen', stirnlampe=1.02)
GOTHA = dict(b=1.10, lack=CREME, linie=BRAUN, silber=True, einrichtung='polster', holz='TwInnenHolz', rahmen='TwGummi', dach='TwDachhell', stoss='silber', unten='TwGruengrau', decke='TwInnen', polster='TwPolster', klapp=.70)
WAGEN = {
    'tw_309': dict(l=7.5, b=1.0, front=stirn(2.62, 1.0, 3.75, .91, .20, .30), xk=2.30, y=dict(u=.39, k=.80, g=1.65, o=2.53, d=2.65, r=3.165, f=.86, p=.70), offen=True, tor=(2.72, 3.34),
        fenster=[(-1.725, 1.08), (-.575, 1.08), (.575, 1.08), (1.725, 1.08)], bogen=.10, baender=[(.80, 1.20, WEISS), (1.20, 1.65, ROT), (1.65, 2.65, WEISS)], wehr=[(.39, .72, WEISS), (.72, 1.71, ROT)],
        gold=[(1.24, 1.61), (.79, 1.62)], laterne=(3.0, .62, 11), dach='TwDachhell', rahmen='TwHolz', holz='TwHolz', einrichtung='laengs', achsen=(2.0, .41), strom=(0.0, .62), decke='TwHolzRot', unten='TwSchwarz', begehbar=True,
        stirnwand=ROT, dachlampen=True, kasten=[]),
    'bw_87': dict(l=7.6, b=1.0, front=stirn(2.62, 1.0, 3.80, .91, .20, .30), xk=2.27, y=dict(u=.47, k=.85, g=1.70, o=2.62, d=2.80, r=3.27, f=.91, p=.77), offen=True, tor=(2.72, 3.36),
        fenster=[(-1.46, 1.32), (0, 1.32), (1.46, 1.32)], baender=[(.85, 1.26, WEISS), (1.26, 1.70, ROT), (1.70, 2.80, WEISS)], wehr=[(.47, .78, WEISS), (.78, 1.70, ROT)], gold=[(1.30, 1.66), (.85, 1.61)],
        laterne=(3.0, .62, 11), dach='TwDachhell', rahmen='TwHolz', holz='TwHolz', einrichtung='laengs', achsen=(2.2, .41), decke='TwInnen', unten='TwSchwarz', stirnwand=WEISS, begehbar=True),
    'tw_937': dict(l=7.8, b=1.05, front=stirn(2.75, 1.05, 3.90, .93, .18, .30), xk=2.68, y=dict(u=.41, k=.78, g=1.70, o=2.62, d=2.80, r=3.27, f=.86, p=.71),
        fenster=[(-2.40, .34), (-1.44, 1.36), (.05, 1.36), (1.54, 1.36), (2.47, .28)], baender=[(.78, 1.24, WEISS), (1.24, 1.70, GELB), (1.70, 2.80, WEISS)], wehr=[(.41, .70, WEISS), (.70, 1.70, GELB)], schwarz=[(.70, 1.68), (1.26, 1.68)],
        tueren=[(3.02, .66, 'zu', 'd'), (-3.02, .66, 'zu', 'd')], stirnf=[(.03, .56, 1.76, 2.60), (.61, .98, 1.76, 2.60)], laterne=(2.95, .66, 10), dach='TwDachhell', rahmen='TwHolz', holz='TwHolzDunkel', einrichtung='laengs', achsen=(2.0, .41),
        strom=(0.0, .60), decke='TwInnen', unten='TwSchwarz', stirnlampe=.98, zwei_lampen=True, kasten=[(-2.1, .62), (2.1, .62)], nummernkasten=True, stoss='holzgelb'),
    'bw_307': dict(l=9.36, b=1.05, front=stirn(3.45, 1.05, 4.68, .93, .18, .30), xk=3.38, y=dict(u=.385, k=.76, g=1.70, o=2.64, d=2.80, r=3.27, f=.86, p=.71),
        fenster=[(-3.14, .32), (-2.22, 1.34), (-.74, 1.34), (.74, 1.34), (2.22, 1.34), (3.14, .32)], baender=[(.76, 1.24, WEISS), (1.24, 1.70, GELB), (1.70, 2.80, WEISS)], wehr=[(.385, .66, WEISS), (.66, 1.70, GELB)], schwarz=[(.66, 1.68), (1.26, 1.68)],
        tueren=[(3.76, .72, 'offen', 'b'), (-3.76, .72, 'zu', 'b')], stirnf=[(.03, .56, 1.76, 2.60), (.61, .98, 1.76, 2.60)], laterne=(3.7, .66, 12), dach='TwDachhell', rahmen='TwHolz', holz='TwHolzDunkel', einrichtung='quer', achsen=(3.5, .41), decke='TwInnen',
        unten='TwSchwarz', stoss='holzgelb', begehbar=True),
    'tw_1644': dict(l=9.75, b=1.08, front=kantig((4.42, 1.08), (4.83, .68), (4.875, 0)), xk=3.18, y=dict(u=.41, k=.72, g=1.66, o=2.52, d=2.62, r=3.27, f=.76, p=.71),
        fenster=[(-2.69, .78), (-1.84, .78), (-.70, 1.28), (.69, 1.30), (1.81, .74), (2.66, .77)], vorraum=[(4.12, .52), (-4.12, .52)], baender=[(.72, 1.66, CREME), (1.66, 2.62, CREME)], wehr=[(.41, .72, 'TwGruengrau'), (.72, 1.66, CREME)], linien=[(.72, .80), (1.62, 1.68), (2.55, 2.63)],
        tueren=[(3.52, .72, 'zu', 'b'), (-3.52, .72, 'zu', 'b')], stirnf=[(-.60, .60, 1.72, 2.52), (.76, 1.16, 1.72, 2.52)], laterne=(3.9, .66, 9), dach='TwDachgrau', rahmen=CREME, holz='TwHolzDunkel', einrichtung='quer', achsen=(3.5, .41), klapp=.62,
        strom=(0.0, .60), decke='TwInnen', unten='TwGruengrau', stirnlampe=1.02, kasten=[(-2.6, .55), (2.6, .55)], nummernkasten=True, stoss='gruen', begehbar=False),
    'bw_1135': dict(l=10.0, b=1.05, front=stirn(3.80, 1.05, 5.0, .93, .18, .30), xk=3.72, y=dict(u=.40, k=.74, g=1.70, o=2.62, d=2.80, r=3.26, f=.86, p=.71),
        fenster=[(-3.48, .28), (-2.82, .72), (-1.88, .80), (-.72, 1.24), (.72, 1.24), (1.88, .80), (2.82, .72), (3.48, .28)], baender=[(.74, 1.70, WEISS), (1.70, 2.80, WEISS)], wehr=[(.40, .72, 'TwDunkelgrau'), (.72, 1.70, WEISS)], gruen=[(1.66, 1.71), (.76, .79)],
        tueren=[(4.12, .74, 'zu', 'b'), (-4.12, .74, 'zu', 'b')], stirnf=[(.03, .60, 1.76, 2.60), (.66, .98, 1.76, 2.60)], laterne=(4.1, .66, 9), dach='TwDachgrau', rahmen=WEISS, holz='TwHolzDunkel', einrichtung='quer', achsen=(3.5, .41), decke='TwInnen',
        unten='TwDunkelgrau', stoss='rost', begehbar=False),
    'tw_1716': dict(HECHT, l=14.473, front=kantig((4.45, 1.10), (6.40, .90), (7.17, .33), (7.2365, 0), r=.07), xk=4.42, y=dict(u=.38, k=.72, g=1.41, o=2.36, d=2.54, r=2.99, f=.72, p=.69),
        fenster=[(-3.50, 1.34), (-2.10, 1.34), (-.70, 1.34), (.70, 1.34), (2.10, 1.34), (3.50, 1.34)], vorraum=[(6.12, .50), (-6.12, .50)], klapp=.60, baender=[(.72, 1.41, CREME), (1.41, 2.54, CREME)], wehr=[(.38, .72, CREME), (.72, 1.41, CREME)], linien=[(.69, .76), (1.37, 1.43), (2.46, 2.55)],
        tueren=[(5.12, 1.24, 'schiebe', 'l'), (-5.12, 1.24, 'offen', 'r'), (5.30, .74, 'offen', 'r'), (-5.30, .74, 'zu', 'l')], stirnf=[(-.27, .27, 1.44, 2.38), (.40, .92, 1.44, 2.36)], gestell=(5.0, 1.8, .325), strom=(0.0, .50), nummernkasten=True, begehbar=True, kasten=[(2.6, .30), (-2.6, .30)], schuerze=[]),
    'bw_1314': dict(HECHT, l=11.17, front=kantig((3.62, 1.10), (4.98, .94), (5.52, .40), (5.585, 0), r=.07), xk=3.56, y=dict(u=.36, k=.74, g=1.57, o=2.50, d=2.72, r=3.17, f=.82, p=.70),
        fenster=[(-2.80, 1.34), (-1.40, 1.34), (0, 1.34), (1.40, 1.34), (2.80, 1.34)], vorraum=[(4.78, .36), (-4.80, .30)], klapp=.60, baender=[(.74, 1.57, CREME), (1.57, 2.72, CREME)], wehr=[(.36, .74, CREME), (.74, 1.57, CREME)], linien=[(.71, .78), (1.53, 1.59), (2.63, 2.73)],
        tueren=[(4.18, .78, 'zu', 'b'), (-4.18, .78, 'zu', 'b')], stirnf=[(-.33, .33, 1.62, 2.52), (.46, .94, 1.62, 2.50)], achsen=(3.5, .38), begehbar=False, stirnlampe=0),
    'tw_1820': dict(HECHT, l=11.65, front=kantig((3.05, 1.10), (5.08, .92), (5.76, .36), (5.825, 0), r=.07), xk=2.95, y=dict(u=.38, k=.60, g=1.47, o=2.33, d=2.475, r=2.925, f=.73, p=.69),
        fenster=[(-2.14, 1.34), (-.71, 1.34), (.71, 1.34), (2.14, 1.34)], vorraum=[(4.86, .42), (-4.86, .42)], klapp=.60, baender=[(.60, 1.47, CREME), (1.47, 2.475, CREME)], wehr=[(.38, .70, CREME), (.70, 1.47, CREME)], linien=[(.64, .71), (1.43, 1.49), (2.40, 2.49)],
        tueren=[(3.90, 1.30, 'schiebe', 'l'), (-3.90, 1.30, 'schiebe', 'r'), (3.92, .72, 'zu', 'r'), (-3.92, .72, 'zu', 'l')], stirnf=[(-.29, .29, 1.50, 2.35), (.42, .92, 1.50, 2.33)], achsen=(3.5, .325), strom=(0.0, .50), nummernkasten=True, begehbar=False),
    'bw_1219': dict(HECHT, l=9.78, front=kantig((3.05, 1.10), (4.32, .96), (4.83, .42), (4.89, 0), r=.07), xk=3.12, y=dict(u=.34, k=.62, g=1.53, o=2.49, d=2.67, r=2.94, f=.75, p=.65),
        fenster=[(-2.24, 1.52), (-.68, 1.34), (.70, 1.34), (2.24, 1.52)], vorraum=[(4.14, .34), (-4.14, .34)], klapp=.60, baender=[(.62, 1.53, CREME), (1.53, 2.67, CREME)], wehr=[(.34, .66, CREME), (.66, 1.53, CREME)], linien=[(.62, .69), (1.49, 1.55), (2.58, 2.68)],
        tueren=[(3.55, .70, 'zu', 'b'), (-3.55, .70, 'zu', 'b')], stirnf=[(-.35, .35, 1.58, 2.50), (.48, .94, 1.58, 2.48)], achsen=(3.5, .38), begehbar=False, stirnlampe=0),
    'tw_1587': dict(GOTHA, l=10.9, front=rundung([(4.40, 1.10), (5.36, 1.0), (5.45, 0)], .55, 6), xk=3.05, y=dict(u=.38, k=.56, g=1.59, o=2.62, d=2.72, r=3.115, f=.78, p=.69),
        fenster=[(-1.60, 1.50), (0, 1.50), (1.60, 1.50)], vorraum=[(4.80, .50), (-4.80, .50)], baender=[(.56, 1.50, CREME), (1.50, 1.62, BRAUN), (1.62, 2.72, CREME)], wehr=[(.38, .60, 'TwGruengrau'), (.60, 1.50, CREME), (1.50, 1.62, BRAUN)], linien=[(.60, .67), (2.66, 2.73)],
        tueren=[(3.80, 1.26, 'offen', 'r'), (-3.80, 1.26, 'falt', 'r'), (3.80, 1.26, 'falt', 'l'), (-3.80, 1.26, 'falt', 'l')], stirnf=[(-.40, .40, 1.66, 2.34), (.52, 1.02, 1.66, 2.52)], ziel=(2.38, 2.58), achsen=(3.2, .38), neig=(4.40, 1.60, 2.75, .20, .045, .06), strom=(0.0, .50),
        nummernkasten=True, begehbar=True, stirnlampe=1.02),
    'bw_1413': dict(GOTHA, l=10.9, front=rundung([(4.40, 1.10), (5.36, 1.0), (5.45, 0)], .55, 6), xk=3.05, y=dict(u=.38, k=.56, g=1.59, o=2.62, d=2.72, r=3.115, f=.78, p=.69),
        fenster=[(-1.60, 1.50), (0, 1.50), (1.60, 1.50)], vorraum=[(4.80, .50), (-4.80, .50)], baender=[(.56, 1.50, CREME), (1.50, 1.62, BRAUN), (1.62, 2.72, CREME)], wehr=[(.38, .60, 'TwGruengrau'), (.60, 1.50, CREME), (1.50, 1.62, BRAUN)], linien=[(.60, .67), (2.66, 2.73)],
        tueren=[(3.80, 1.26, 'falt', 'b'), (-3.80, 1.26, 'falt', 'b')], stirnf=[(-.44, .44, 1.66, 2.28), (-.44, .44, 2.32, 2.58), (.54, 1.02, 1.66, 2.52)], achsen=(3.2, .38), neig=(4.40, 1.60, 2.75, .20, .045, .06), nummernkasten=True, begehbar=False, stirnlampe=0),
    'tw_1734': dict(GOTHA, l=14.103, front=rundung([(6.0, 1.10), (6.96, .99), (7.05, 0)], .55, 6), xk=6.30, y=dict(u=.38, k=.70, g=1.60, o=2.62, d=2.70, r=3.065, f=.80, p=.73), quer_zu=False,
        fenster=[(-3.60, 1.68), (-1.80, 1.68), (1.80, 1.66), (3.60, 1.66)], links=[(-5.22, 1.42), (-3.60, 1.68), (-1.80, 1.68), (0, 1.60), (1.80, 1.66), (3.60, 1.66), (5.22, 1.42)], vorraum=[(6.42, .44), (-6.58, .32)], baender=[(.70, 1.50, CREME), (1.50, 1.62, BRAUN), (1.62, 2.70, CREME)],
        wehr=[(.38, .70, CREME), (.70, 1.50, CREME), (1.50, 1.62, BRAUN)], linien=[(.40, .47), (2.65, 2.72)], tueren=[(-5.60, 1.44, 'falt', 'r'), (.05, 1.44, 'falt', 'r'), (5.42, 1.28, 'falt', 'r')], stirnf=[(-.40, .40, 1.66, 2.32), (.52, 1.02, 1.66, 2.50)], ziel=(2.36, 2.56),
        gestell=(5.5, 1.95, .33), schuerze=[(-7.05, -4.15), (-1.35, 1.35), (4.15, 7.05)], neig=(6.0, 1.60, 2.75, .20, .045, .06), strom=(2.6, .55), nummernkasten=True, begehbar=False, stirnlampe=1.02),
    'bw_2015': dict(GOTHA, l=14.103, front=rundung([(6.0, 1.10), (6.96, .99), (7.05, 0)], .55, 6), xk=6.30, y=dict(u=.38, k=.70, g=1.60, o=2.62, d=2.70, r=3.065, f=.80, p=.73), quer_zu=False,
        fenster=[(-3.60, 1.68), (-1.80, 1.68), (1.80, 1.66), (3.60, 1.66)], links=[(-5.22, 1.42), (-3.60, 1.68), (-1.80, 1.68), (0, 1.60), (1.80, 1.66), (3.60, 1.66), (5.22, 1.42)], vorraum=[(6.42, .44), (-6.58, .32)], baender=[(.70, 1.50, CREME), (1.50, 1.62, BRAUN), (1.62, 2.70, CREME)],
        wehr=[(.38, .70, CREME), (.70, 1.50, CREME), (1.50, 1.62, BRAUN)], linien=[(.40, .47), (2.65, 2.72)], tueren=[(-5.60, 1.44, 'falt', 'r'), (.05, 1.44, 'falt', 'r'), (5.42, 1.28, 'falt', 'r')], stirnf=[(-.44, .44, 1.66, 2.28), (-.44, .44, 2.32, 2.58), (.54, 1.02, 1.66, 2.52)],
        gestell=(5.5, 1.95, .33), schuerze=[(-7.05, -4.15), (-1.35, 1.35), (4.15, 7.05)], neig=(6.0, 1.60, 2.75, .20, .045, .06), nummernkasten=True, begehbar=False, stirnlampe=0, schlusslicht='TwOrange'),
}
TATRA = dict(b=1.10, lack='TwRotT', holz='TwInnenHolz', rahmen='TwGummi', dach='TwCremeT', unten='TwSchwarz', decke='TwInnen', polster='TwPolsterRot', einrichtung='polster', quer_zu=False, klapp=.62, stoss='braun', linien=[], silber=False)
T4 = dict(TATRA, l=14.0, front=rundung([(5.95, 1.10), (6.74, .99), (6.94, .5), (7.0, 0)], [0, .60, .5, 0], 6), xk=6.2, y=dict(u=.34, k=.70, g=1.55, o=2.48, d=2.66, r=3.06, f=.90, p=.80),
    fenster=[(-3.75, 1.34), (-2.28, 1.34), (.80, 1.34), (2.29, 1.34), (3.77, 1.34)], links=[(-5.24, 1.34), (-3.75, 1.34), (-2.28, 1.34), (-.72, 1.34), (.80, 1.34), (2.29, 1.34), (3.77, 1.34), (5.24, 1.34)], vorraum=[(6.24, .36), (-6.24, .36)],
    baender=[(.70, 1.55, 'TwRotT'), (1.55, 2.66, 'TwCremeT')], wehr=[(.34, .70, 'TwCremeT'), (.70, 1.55, 'TwRotT')], tueren=[(-5.26, 1.36, 'falt', 'r'), (-.70, 1.34, 'falt', 'r'), (5.28, 1.34, 'offen', 'r')], stirnf=[(.015, 1.0, 1.60, 2.46)],
    gestell=(6.4, 1.9, .35), schuerze=[(-7.0, -4.75), (-1.75, 1.75), (4.75, 7.0)], neig=(5.95, 1.55, 2.70, .34, .06, .16), stirnlampe=0)
WAGEN['tw_2000'] = dict(T4, strom=(3.2, .55), begehbar=True, tatralampen=True, dachlueft=True)
WAGEN['bw_272'] = dict(T4, tueren=[(-5.26, 1.36, 'falt', 'r'), (-.70, 1.34, 'falt', 'r'), (5.28, 1.34, 'falt', 'r')], begehbar=False, dachlueft=True, schlusslicht='TwOrange')
WAGEN['tw_226'] = dict(TATRA, l=14.5, front=kantig((6.30, 1.10), (7.14, .93), (7.25, 0), r=.10), xk=6.3, y=dict(u=.35, k=.70, g=1.62, o=2.72, d=2.90, r=3.12, f=.90, p=.80),
    fenster=[(-3.76, 1.72), (-1.88, 1.72), (1.86, 1.72), (3.74, 1.72)], links=[(-5.45, 1.50), (-3.76, 1.72), (-1.88, 1.72), (0, 1.60), (1.86, 1.72), (3.74, 1.72), (5.40, 1.40)], vorraum=[(6.62, .66), (-6.62, .66)], baender=[(.70, .92, 'TwRotT'), (.92, 1.48, 'TwRotT'), (1.48, 2.90, 'TwCremeT')],
    wehr=[(.35, .70, 'TwCremeT'), (.70, 1.48, 'TwRotT'), (1.48, 1.62, 'TwCremeT')], tueren=[(-5.45, 1.22, 'falt', 'r'), (0, 1.62, 'falt', 'r'), (5.44, 1.24, 'falt', 'r')], stirnf=[(-.86, .86, 1.64, 2.74)], gestell=(6.7, 1.9, .35), schuerze=[(-7.25, -5.0), (-1.75, 1.75), (5.0, 7.25)],
    neig=(6.30, 1.55, 2.95, .34, .05, .10), strom=(3.2, .62), stromfarbe='TwRotT', wuerfel=True, begehbar=False, stirnlampe=0, tatralampen=True, flach=True)


class Wagen:
    def __init__(self, c):
        self.c, self.g, self.h = c, Geo(), Geo()
        self.w = umriss(c['front'])
        self.l2 = c['l'] / 2
        self.Y = c['y']
        P = self.w.p
        r = P[P[:, 1] >= 0]
        o = np.argsort(r[:, 0], kind='stable')
        self._x, self._z = r[o, 0], r[o, 1]
        self.xs = c['front'][0][0]
        self.sc = self.w.s(self.l2, 0)

    def breite(self, x):
        i = np.argsort(self._x)
        return float(np.interp(x, self._x[i], self._z[i]))

    def ss(self, x0, x1, q):
        """Abschnitt der Außenwand zwischen x0 und x1 auf der Seite q (1 rechts, -1 links)"""
        return tuple(sorted((self.w.s(x0, q * self.breite(x0)), self.w.s(x1, q * self.breite(x1)))))

    def tueren(self):
        for x, br, art, seite in self.c.get('tueren', []):
            for q in {'r': (1,), 'l': (-1,), 'b': (1, -1), 'd': (1, -1)}[seite]:
                yield x, br, art, q

    # ------ Außenhaut
    def haut(self, s0, s1, baender, ops, innen=None):
        h, w = self.h, self.w
        t = Geo()
        for ziel, liste, d in ((h, baender, 0.0),) + (((t, innen, -DICK),) if innen and not lmlib.GROB else ()):
            for y0, y1, m in liste:
                O = []
                for o in ops:
                    if o.b < s0 + .01 or o.a > s1 - .01 or o.y1 <= y0 + 1e-3 or o.y0 >= y1 - 1e-3:
                        continue
                    if o.a < s0 - 1e-3 or o.b > s1 + 1e-3:
                        a, b = max(o.a, s0), min(o.b, s1)
                        O.append(Op((a + b) / 2, b - a, max(o.y0, y0), min(o.y1, y1)))
                    elif o.y0 >= y0 - 1e-3 and o.y1 <= y1 + 1e-3:
                        O.append(o)
                    else:
                        O.append(Op(o.c, o.w, max(o.y0, y0), min(o.y1, y1)))
                ziel.panel(w, s0, s1, y0, y1, O if not lmlib.GROB else [], d=d, mat=m, **N0)
        kehr(h, t)

    def kasten(self):
        c, w, h, Y = self.c, self.w, self.h, self.Y
        holz, rahmen = c['holz'], c['rahmen']
        innen = [(Y['p'] - .02, Y['g'], c.get('innen', holz)), (Y['g'], Y['d'], c.get('innen', holz))]
        ops, fen, tu = [], [], []
        for q in (1, -1):
            for x, br in (c['links'] if q < 0 and 'links' in c else c['fenster']) + c.get('vorraum', []):
                a, b = self.ss(x - br / 2, x + br / 2, q)
                o = Oef(w, a, b, Y['g'] + .055, Y['o'] + c.get('bogen', 0) * .5, r=.03 if c.get('bogen') else .075, rise=c.get('bogen', 0))
                fen.append((o, c.get('klapp') if (x, br) not in c.get('vorraum', []) else None))
        for t0, t1, y0, y1 in c.get('stirnf', []):
            for q in (1, -1) if t0 >= 0 else (1,):
                a, b = sorted((self.sc + q * t0, self.sc + q * t1))
                o = Oef(w, a, b, y0, y1, r=.05 if c['lack' if 'lack' in c else 'holz'] != CREME or c.get('silber') else .02)
                fen.append((o, None))
        for x, br, art, q in self.tueren():
            a, b = self.ss(x - br / 2, x + br / 2, q)
            o = Oef(w, a, b, Y['u'] + .02, Y['o'] + .04, r=0)
            tu.append((o, art, q, x))
        ops = [f[0] for f in fen] + [t[0] for t in tu]
        if c.get('offen'):
            for q in (1, -1):
                a, b = self.ss(-c['xk'], c['xk'], q)
                self.haut(a, b, c['baender'], ops, innen)
                self.linien(a, b, [], c['baender'])
        else:
            # Seiten zwischen den Vorräumen, Schürze nur dort, wo sie laut Ansicht herunterreicht; Stirnteile bis zum Rand herab
            xk = c['xk'] if c.get('quer_zu', True) else self.xs - .02
            tk = [(o.a, o.b) for o, *_ in tu]
            v = [q for q in c['wehr']] + [(c['wehr'][-1][1], Y['d'], c['baender'][-1][2])]

            def grenze(e, q):
                """Stelle des Wechsels von der Seite zur Stirn, rückt neben eine Öffnung, falls sie in einer läge"""
                x = e * xk
                for k in range(60):
                    s = w.s(x, q * self.breite(x))
                    if not any(o.a - .004 < s < o.b + .004 for o in ops):
                        break
                    x += e * .02
                return x, s
            G = {(e, q): grenze(e, q) for e in (1, -1) for q in (1, -1)}
            for q in (1, -1):
                a, b = sorted((G[-1, q][1], G[1, q][1]))
                self.haut(a, b, c['baender'], ops, innen)
                for x0, x1 in c.get('schuerze', []):
                    x0, x1 = max(x0, G[-1, q][0]), min(x1, G[1, q][0])
                    if x1 > x0:
                        self.haut(*self.ss(x0, x1, q), [(Y['u'], Y['k'], c['wehr'][0][2])], [o for o in ops if o.y0 < Y['k']])
                self.linien(a, b, tk, c['baender'])
            a, b = G[1, 1][1], G[1, -1][1]
            self.haut(a, b, v, ops, innen)
            self.linien(a, b, tk, v)
            # hinten läuft der Umriss über seinen Anfang
            a, b = G[-1, -1][1], G[-1, 1][1]
            hinten = []
            for t0, t1, y0, y1 in c.get('stirnf', []):
                for q in (1, -1) if t0 >= 0 else (1,):
                    p0, p1 = sorted((q * t0, q * t1))
                    if p0 < 0 < p1:                             # mittlere Scheibe in zwei Hälften links und rechts der Naht
                        hinten += [Oef(w, 0, p1, y0, y1, r=0), Oef(w, w.L + p0, w.L, y0, y1, r=0)]
                    elif p0 >= 0:
                        hinten.append(Oef(w, p0, p1, y0, y1, r=.05))
                    else:
                        hinten.append(Oef(w, w.L + p0, w.L + p1, y0, y1, r=.05))
            alle = ops + hinten
            self.haut(a, w.L, v, alle, innen)
            self.haut(0, b, v, alle, innen)
            self.linien(a, w.L, tk, v)
            self.linien(0, b, tk, v)
            fen += [(o, None) for o in hinten]
        for o, k in fen:
            fenster(h, w, o, rahmen, innen=holz if holz != 'TwInnenHolz' else 'TwGummi', klapp=(o.y0 + (o.y1 - o.y0) * k) if k else None, br=.026 if rahmen != 'TwGummi' else .018)
        for o, art, q, x in tu:
            self.tuer(o, art, q, x)
        if 'ziel' in c and not lmlib.GROB:
            y0, y1 = c['ziel']
            h.box(w, self.sc - .42, self.sc + .42, y0, y1, 0, .02, 'TwGummi', faces='flrtb', **N0)
            h.rect(w, self.sc - .39, self.sc + .39, y0 + .03, y1 - .03, .024, 'TwZiel', **N0)

    def linien(self, a, b, tueren, baender):
        """Zierlinien zwischen den Türen"""
        c, h, w = self.c, self.h, self.w
        S = [a]
        for u, v in sorted(tueren):
            if u > a and v < b:
                S += [u, v]
        S.append(b)
        y0, y1 = baender[0][0], baender[-1][1]
        L = [(u, v, c['linie' if 'linie' in c else 'lack'] if c.get('linie') else BRAUN, .010) for u, v in c.get('linien', [])]
        wehr = baender is not c['baender']
        for u, v in c.get('gold', [])[1:] if wehr else c.get('gold', [])[:1]:
            L += [(u, u + .014, 'TwGold', .004), (v - .014, v, 'TwGold', .004)]
        for u, v in c.get('schwarz', [])[:1] if wehr else c.get('schwarz', [])[1:]:
            L += [(u - .012, u + .012, 'TwSchwarz', .006), (v - .012, v + .012, 'TwSchwarz', .006)]
        for u, v in c.get('gruen', []):
            L.append((u, v, 'TwGruen', .008))
        if c.get('silber'):
            L += [(1.482, 1.496, 'TwChrom', .012), (1.625, 1.639, 'TwChrom', .012)]
        for s0, s1 in zip(S[::2], S[1::2]):
            for u, v, m, d in L:
                if u >= y0 - .02 and v <= y1 + .03:
                    leiste(h, w, s0, s1, u, v, d, m)

    def tuer(self, o, art, q, x):
        c, h, w, Y = self.c, self.h, self.w, self.Y
        lack = c['baender'][-1][2] if c.get('lack') != 'TwRotT' else 'TwCremeT'
        if lmlib.GROB:
            h.rect(w, o.a, o.b, o.y0, o.y1, .003, lack, **N0)
            h.rect(w, o.a + .08, o.b - .08, Y['g'] + .1, o.y1 - .1, .012, 'TwFern', **N0)
            return
        for s in (o.a, o.b):                                       # Laibung
            V = np.array([[s, s], [s, s]])
            S, D = np.meshgrid([s, s], [0.0, -DICK], indexing='ij')
            n = np.array([1.0 if s == o.a else -1.0, 0, 0])
            YY = np.array([[o.y0, o.y0], [o.y1, o.y1]])
            V, N = w.map(np.full((2, 2), s), YY, np.array([[0, -DICK], [0, -DICK]]), np.broadcast_to(n, (2, 2, 3)))
            h.grid(lack, V, N, np.stack([YY, D], -1), **N0)
        if art == 'offen':
            t = c.get('polster')                                      # Falttüren stehen gefaltet in der Öffnung, Schiebetüren verschwinden in der Wand
            if t:
                for s, r in ((o.a, 1), (o.b, -1)):
                    for k in (0, 1):
                        w2 = Wand([w.xz(s + r * (.03 + .045 * k), -.02), w.xz(s + r * (.03 + .045 * k), -.36)])
                        op = [Oef(w2, .06, w2.L - .06, Y['g'] + .1, o.y1 - .14, r=.05), Oef(w2, .06, w2.L - .06, Y['p'] + .12, Y['g'] - .08, r=.05)]
                        h.panel(w2, 0, w2.L, o.y0 + .02, o.y1 - .03, op, mat=lack, **N0)
                        for p in op:
                            fenster(h, w2, p, 'TwGummi', tief=.012, br=.012)
            return
        n = {'zu': 1 if o.w < .9 else 2, 'schiebe': 2, 'falt': 4 if o.w > 1.1 else 3}[art]
        d = -.040 if art != 'schiebe' else -.032
        t = Geo()
        for i in range(n):
            a, b = o.a + o.w * i / n + .008, o.a + o.w * (i + 1) / n - .008
            r = .06 if art == 'falt' else .03
            m = .045 if art == 'falt' else .075
            op = [Oef(w, a + m, b - m, Y['g'] + (.02 if art == 'falt' else .06), o.y1 - .13, r=r)]
            if c.get('lack') == 'TwRotT':
                op.append(Oef(w, a + m, b - m, Y['p'] + .16, Y['g'] - .10, r=r))
            h.panel(w, a, b, o.y0, o.y1, op, d=d, mat=lack, **N0)
            t.panel(w, a, b, o.y0, o.y1, op, d=d - .028, mat=c['holz'], **N0)
            for p in op:
                fenster(h, w, p, c['rahmen'] if art != 'falt' else 'TwGummi', d=d, tief=.014, br=.016)
            if art == 'zu' and not c.get('silber'):                    # Füllung und Griff
                h.box(w, a + .08, b - .08, o.y0 + .16, Y['g'] - .10, d, d + .007, lack, **N0)
        for i in range(1, n):
            s = o.a + o.w * i / n
            h.rect(w, s - .010, s + .010, o.y0, o.y1, d - .012, 'TwGummi', **N0)
        kehr(h, t)
        for s in (o.a - .055, o.b + .055):                              # Handstangen beiderseits
            p0, p1 = w.xz(s, .055), w.xz(s, .0)
            stange(h, 'TwMessing' if not c.get('silber') and c.get('lack') != 'TwRotT' else 'TwChrom', [(p1[0], Y['g'] - .55, p1[1]), (p0[0], Y['g'] - .52, p0[1]), (p0[0], Y['g'] + .28, p0[1]), (p1[0], Y['g'] + .31, p1[1])], .012)

    # ------ Dach
    def dachform(self):
        c, h, w, Y = self.c, self.h, self.w, self.Y
        ueber = Umriss(self._weit(.035))
        if 'laterne' in c:
            xl, zl, n = c['laterne']
            y1 = Y['d'] + .19
            P = [(.0, .0, Y['d'] - .03), (.0, .0, Y['d'] + .02), (.12, .14, Y['d'] + .075), (.36, .38, Y['d'] + .13), (.66, .68, Y['d'] + .17), (1, 1, y1)]
            dach(h, c['dach'], ueber, self.xs, xl, zl, P)
            I = [(0, 0, Y['d'] - .02), (.2, .2, Y['d'] + .05), (.6, .62, Y['d'] + .13), (1, 1, y1 - .015)]
            if not lmlib.GROB:
                dach(h, c['decke'], Umriss(self._weit(-DICK + .01)), self.xs, xl - .03, zl - .03, I, innen=True)
            laterne(h, xl, zl, y1 - .01, Y['r'] - .115, n, c['baender'][-1][2] if c['dach'] == 'TwDachhell' else c['dach'], 'TwHolz' if c['rahmen'] == 'TwHolz' else c['dach'], c['decke'])
            self.y_dach = Y['r']
            return
        e = .42 if not c.get('flach') else .10
        P = tonne(Y['d'] + .0, Y['r'], 6)
        if c.get('flach'):
            P = [(0, 0, Y['d']), (.02, .03, Y['d'] + .08), (.10, .12, Y['d'] + .15), (.35, .45, Y['r'] - .03), (.7, .75, Y['r'] - .008), (1, 1, Y['r'])]
        dach(h, c['dach'], ueber if c.get('dach') == 'TwDachgrau' else w, self.xs, self.l2 - e * 3.2 if not c.get('flach') else self.l2 - 1.0, 0.0, [(0, 0, Y['d'] - .02)] + P)
        if not lmlib.GROB:
            yk = min(Y['r'] - .10, Y['d'] + .30)
            dach(h, c['decke'], Umriss(self._weit(-DICK + .01)), self.xs, self.l2 - 1.2, 0.0, [(0, 0, Y['d'] - .10), (.10, .10, Y['d'] + .02), (.3, .3, yk - .06), (.6, .6, yk - .015), (1, 1, yk)], innen=True)
        self.y_dach = Y['r']

    def _weit(self, d):
        """Umriss um d nach außen versetzt"""
        w = self.w
        n = np.vstack([w.nb[-1:] + w.na[:1], w.nb[:-1] + w.na[1:], w.nb[-1:] + w.na[:1]])
        n = n / np.hypot(n[:, 0], n[:, 1])[:, None]
        return [tuple(p) for p in w.p + n * d]

    def aufbauten(self):
        c, g = self.c, self.g
        y = self.y_dach
        if 'strom' in c:
            x, hub = c['strom']
            klotz(g, 'TwHolzGrau' if 'laterne' in c else c['dach'], x - 1.25, x + 1.25, y - .02, y + .03, -.50, .50)
            stromabnehmer(g, x, y + .03, hub, c.get('stromfarbe', 'TwEisen'))
        for x, l in c.get('kasten', []):
            dachkasten(g, x * 1.0, y, l * 1.5, .62, .17)
        if c.get('nummernkasten') and not c.get('wuerfel'):
            e = .34 if 'laterne' not in c else .22
            for q in (1, -1) if 'strom' in c and not c.get('links') else (1,):
                nummernkasten(g, q * (self.l2 - e - (.26 if c.get('silber') else 0)), self.Y['d'] + (.16 if c.get('silber') else .07), br=.40, h=.40 if not c.get('silber') else .36)
        if c.get('wuerfel'):
            for q in (1, -1):
                nummernkasten(g, q * 5.9, y, br=.42, h=.42, t=.42, mat='TwDachgrau')
                for s in (1, -1):
                    if not lmlib.GROB:
                        klotz(g, 'TwZiel', q * 5.9 - .16, q * 5.9 + .16, y + .05, y + .37, *sorted((s * .21, s * .218)))
        if c.get('dachlueft'):
            for x in (-5.0, -.6, 4.6):
                klotz(g, c['dach'], x - .5, x + .5, y - .05, y + .05, -.32, .32)
        if c.get('dachlampen'):
            for q in (1, -1):
                for z in (-.62, .62):
                    lampe(g, q * (self.l2 - .02), self.Y['d'] + .30, z, .115, q, ring='TwMessing')
                klotz(g, 'TwZiel', *sorted((q * (self.l2 - .02), q * (self.l2 + .01))), self.Y['d'] + .12, self.Y['d'] + .34, -.44, .44)
                stange(g, 'TwEisen', [(q * (self.l2 - .02), self.Y['d'], -.5), (q * (self.l2 - .02), self.Y['d'] + .32, -.5), (q * (self.l2 - .02), self.Y['d'] + .32, .5), (q * (self.l2 - .02), self.Y['d'], .5)], .012)
            if not lmlib.GROB:                                                          # runde Linienscheibe
                for q in (1, -1):
                    dreh_x(g, 'TwSchwarz', [(self.l2 - .55 - .02, .19), (self.l2 - .55 + .02, .19)], self.Y['r'] + .22, 0, 24)
                    for t in (-1, 1):
                        dreh_x(g, 'TwZiel', [(self.l2 - .55 + .022 * t, .17), (self.l2 - .55 + .024 * t, 0)], self.Y['r'] + .22, 0, 24)
                    break

    # ------ Stirn, Stoßstange, Lampen
    def stirnteile(self):
        c, g, Y = self.c, self.g, self.Y
        w = self.w
        x = self.l2
        f = self.verzug()
        art = c.get('stoss')
        z = Geo()
        for q in (1, -1):
            s0 = self.sc if q > 0 else 0.0
            def ring(t0, t1, y0, y1, d, m):
                if q > 0:
                    leiste(z, w, s0 + t0, s0 + t1, y0, y1, d, m)
                else:
                    leiste(z, w, 0, t1, y0, y1, d, m)
                    leiste(z, w, w.L + t0, w.L, y0, y1, d, m)
            halb = sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(c['front'], c['front'][1:]))
            b = min(halb - .05, 1.12)
            if art == 'rost':                                            # gerippter Rammbalken
                b = min(b, .74)
                for i in range(3):
                    ring(-b, b, Y['u'] + .10 + i * .065, Y['u'] + .145 + i * .065, .07 + .01 * (i == 1), 'TwBraun' if c.get('linie') else 'TwDunkelgrau')
                ring(-b, b, Y['u'] + .09, Y['u'] + .29, .035, 'TwSchwarz')
            elif art == 'silber':
                ring(-b - .02, -.30, Y['u'] + .12, Y['u'] + .25, .09, 'TwChromMatt')
                ring(.30, b + .02, Y['u'] + .12, Y['u'] + .25, .09, 'TwChromMatt') if q > 0 else ring(-b, b, Y['u'] + .12, Y['u'] + .25, .088, 'TwChromMatt')
                ring(-.28, .28, Y['u'] + .02, Y['u'] + .27, .13, 'TwSchwarz')
            elif art == 'braun':
                ring(-b, b, .72, .86, .10, 'TwHolzRot' if not c.get('flach') else 'TwHolzRot')
            elif art == 'holzgelb':
                ring(-b, b, Y['u'] + .16, Y['u'] + .28, .10, GELB)
                ring(-.30, .30, Y['u'] + .10, Y['u'] + .32, .12, 'TwSchwarz')
            elif art == 'gruen':
                ring(-b, b, Y['u'] + .16, Y['u'] + .30, .09, 'TwGruengrau')
            y = c.get('stirnlampe', 0)
            if y:
                zz = (-.52, .52) if c.get('zwei_lampen') else (0,)
                for v in zz:
                    lampe(z, q * (x - (.05 if v else 0)), y, v, .125 if not c.get('zwei_lampen') else .10, q)
            if c.get('tatralampen'):
                for v in (-.62, .62):
                    lampe(z, q * (x - .13 - (0 if not c.get('flach') else -.06)), 1.02, v, .10, q)
            for v in (-.72, .72):
                if not c.get('offen'):
                    lampe(z, q * (np.interp(abs(v), [p[1] for p in c['front'][::-1]], [p[0] for p in c['front'][::-1]])), Y['u'] + (.42 if c.get('lack') != 'TwRotT' else .72), v, .055, q, ring='TwGummi', glas=c.get('schlusslicht', 'TwRotlicht'), tief=.03)
            if c.get('lack') != 'TwRotT' and not c.get('silber') and not c.get('offen'):
                steckdose(z, q * x, Y['g'] - .16, -.05, q)
            kupplung(g, q * (x - .02), q, .46 if Y['u'] < .5 else .50)
            if c.get('offen'):
                klotz(z, 'TwSchwarz', *sorted((q * (x - .01), q * (x + .012))), Y['u'] + .10, Y['u'] + .24, -.42, .42)
        verformen(g, z, f)

    def verzug(self):
        c = self.c
        if 'neig' not in c:
            return lambda V: V
        xs, yb, yo, vorn, seite, unten = c['neig']
        return neigung(xs, self.l2, yb, yo, vorn, seite, unten, self.Y['u'])

    # ------ Fahrwerk
    def fahrwerk(self):
        c, g, Y = self.c, self.g, self.Y
        m = {'TwGruengrau': 'TwGruengrau', 'TwDunkelgrau': 'TwDunkelgrau'}.get(c['unten'], 'TwRahmen')
        if 'achsen' in c:
            achsen2(g, *c['achsen'], rahmen=m, y_kasten=Y['k'], schutz=not c.get('silber'))
        else:
            dz, a, r = c['gestell']
            for q in (-1, 1):
                drehgestell(g, q * dz / 2, a, r, rahmen=m)
            for x0, x1, y0, h in ((-1.35, -.2, .36, .34), (.0, 1.3, .34, .36)):
                klotz(g, m, x0, x1, y0, y0 + h, -.85, .85)
        klotz(g, 'TwSchwarz', -self.xs, self.xs, Y['k'] - .02, Y['p'] - .02 if Y['p'] - .02 > Y['k'] else Y['k'], -c['b'] + .10, c['b'] - .10)
        for q in (1, -1):                                         # Bahnräumer
            klotz(g, m, *sorted((q * (self.l2 - .62), q * (self.l2 - .58))), .10, .32, -.85, .85)

    # ------ Innen
    def innen(self):
        c, g, Y = self.c, self.g, self.Y
        xk, B = c['xk'], c['b'] - DICK
        holz = c['holz']
        boden = 'TwBodenRot' if c['einrichtung'] == 'polster' else 'TwBodenHolz'
        offen = [(x, br, q) for x, br, art, q in self.tueren() if art == 'offen']
        # Boden: im Wagen hoch, auf den Plattformen eine kleine Stufe tiefer, an offenen Türen ein Tritt
        ende = self.l2 - .12                                            # vor der gewölbten Stirn, sonst sticht der Boden durch die Haut
        X = sorted({-ende, -self.xs, -xk, xk, self.xs, ende} | {t for x, br, q in offen for t in (x - br / 2, x + br / 2)} | {float(v) for v in self._x if abs(v) < ende})
        for x0, x1 in zip(X, X[1:]):
            if x1 - x0 < .01:
                continue
            m = (x0 + x1) / 2
            y = Y['f'] if abs(m) < xk and c.get('quer_zu', True) else Y['p'] if c.get('quer_zu', True) else Y['f'] - .02
            r = []
            for q in (1, -1):
                t = next((o for o in offen if o[2] == q and abs(m - o[0]) < o[1] / 2), None)
                r.append([max(.02, self.breite(x) - (.34 if t else .06 * math.hypot(1, (self.breite(x + .01) - self.breite(x - .01)) / .02))) for x in (x0, x1)])
                if t:
                    st = Y['u'] + .03
                    a, b = self.breite(x0), self.breite(x1)
                    P = [(x0, q * (a - .36)), (x1, q * (b - .36)), (x1, q * (b + .0)), (x0, q * (a + .0))]
                    g.poly('TwTritt', [(p[0], st, p[1]) for p in P], n=(0, 1, 0), **N0)
                    g.poly('TwTritt', [(x0, st, q * (a - .34)), (x1, st, q * (b - .34)), (x1, y, q * (b - .34)), (x0, y, q * (a - .34))], n=(0, 0, q), **N0)
                    if c.get('begehbar'):
                        g.boden(P, st)
            P = [(x0, -r[1][0]), (x1, -r[1][1]), (x1, r[0][1]), (x0, r[0][0])]
            k = max(1, int(math.ceil((x1 - x0) / 1.3)))
            for i in range(k):
                u, v = i / k, (i + 1) / k
                Q = [(x0 + (x1 - x0) * u, P[0][1] + (P[1][1] - P[0][1]) * u), (x0 + (x1 - x0) * v, P[0][1] + (P[1][1] - P[0][1]) * v), (x0 + (x1 - x0) * v, P[3][1] + (P[2][1] - P[3][1]) * v), (x0 + (x1 - x0) * u, P[3][1] + (P[2][1] - P[3][1]) * u)]
                L = [(p[0], y, p[1]) for p in Q]
                g.poly(boden, L, uv=np.array([[p[1], p[0]] for p in Q]), n=(0, 1, 0), **N0)
            if c.get('begehbar'):
                g.boden(P, y)
            if c.get('offen') and abs(m) > xk:                    # Plattform von unten
                g.poly('TwSchwarz', [(p[0], y - .04, p[1]) for p in P], n=(0, -1, 0), **N0)
        if c.get('quer_zu', True):
            for q in (1, -1):
                self.querwand(q * xk, q)
        yf = Y['f'] - (.02 if not c.get('quer_zu', True) else 0)
        yh = Y['d'] - .32 if 'laterne' not in c else Y['d'] - .10
        X0, X1 = -xk + .10, xk - .10
        sperr = [(x, br, q) for x, br, art, q in self.tueren()] if not c.get('quer_zu', True) else []
        if c['einrichtung'] == 'laengs':
            for q in (1, -1):
                laengsbank(g, -xk + .06, xk - .06, B + .0, yf, q, holz)
                if c.get('begehbar'):
                    kol_kasten(g, -xk + .06, xk - .06, *sorted((q * (B - .46), q * B)), yf, yf + .5)
        else:
            n = int((X1 - X0 - .3) / .80)
            for i in range(n):
                x = X0 + .22 + i * (X1 - X0 - .3) / n
                for q, br in ((-1, .90), (1, .46)):
                    if any(s == q and abs(x + .2 - t) < b / 2 + .35 for t, b, s in sperr) or (sperr and abs(x) > xk - .75):
                        continue
                    Z = sorted((q * (B - .02), q * (B - .02 - br)))
                    if c['einrichtung'] == 'quer':
                        r = 1 if x < 0 else -1
                        holzbank(g, x if r > 0 else x + .42, *Z, yf, r, holz)
                    else:
                        t = [Z] if br < .6 else [(Z[0], Z[0] + .44), (Z[1] - .44, Z[1])]
                        for z in t:
                            polstersitz(g, x, *z, yf, 1, c['polster'])
                    if c.get('begehbar'):
                        kol_kasten(g, x - .04, x + .42, *Z, yf, yf + .85)
        haltestangen(g, self.h, X0 + .1, X1 - .1, yh, .42 if c['einrichtung'] != 'laengs' else .52, 'TwMessing' if c['einrichtung'] != 'polster' else 'TwChrom', riemen=c['einrichtung'] != 'polster')
        n = max(3, int(2 * xk / 1.6))
        yl = (Y['r'] - .13) if 'laterne' in c else min(Y['r'] - .10, Y['d'] + .30) - .005
        deckenlampen(g, [-xk + 2 * xk * (i + .5) / n for i in range(n)], yl, art='rund' if c['einrichtung'] != 'polster' else 'lang')
        self.fuehrerstand()

    def querwand(self, x, q):
        """Trennwand zwischen Wagenraum und Plattform mit offener Schiebetür"""
        c, g, Y = self.c, self.g, self.Y
        B = self.breite(x) - (.02 if c.get('offen') else DICK)
        if lmlib.GROB:
            if c.get('offen'):
                g.rect(Wand([(x, q * B), (x, -q * B)]), 0, 2 * B, Y['k'], Y['d'], 0, c['stirnwand'], **N0)
            return
        w = Wand([(x, q * B), (x, -q * B)])                        # von der Plattform aus gesehen
        tb = .39
        T = Oef(w, B - tb, B + tb, Y['p'], Y['o'] - .06, r=0)
        F = [Oef(w, .12, B - tb - .11, Y['g'] + .05, Y['o'] - .06, r=.03), Oef(w, B + tb + .11, 2 * B - .12, Y['g'] + .05, Y['o'] - .06, r=.03)]
        y1 = Y['d'] + .02 if 'laterne' not in c else Y['d'] + .05
        aussen = c.get('stirnwand', c['holz'])
        g.panel(w, 0, w.L, Y['p'] - .02, y1, [T] + F, mat=aussen, **N0)
        # Zwickel unter der Dachwölbung
        yo = (Y['d'] + .17) if 'laterne' in c else min(Y['r'] - .11, Y['d'] + .28)
        for t, s, m in ((0, q, aussen), (-.045, -q, c['holz'])):
            g.poly(m, [(x + t * q, y1, -B), (x + t * q, y1, B), (x + t * q, y1 + (yo - y1) * .6, B * .72), (x + t * q, yo, B * .4), (x + t * q, yo, -B * .4), (x + t * q, y1 + (yo - y1) * .6, -B * .72)], n=(s, 0, 0), **N0)
        t = Geo()
        t.panel(w, 0, w.L, Y['f'] - .02, y1, [Op(T.c, T.w, Y['f'] - .019, T.y1)] + F, d=-.045, mat=c['holz'], **N0)
        kehr(g, t)
        for o in F:
            fenster(g, w, o, c['holz'], tief=.022, br=.03)
        for s, r in ((T.a, 1), (T.b, -1)):
            klotz(g, c['holz'], *sorted((x, x - .045 * q)), Y['p'], T.y1, *sorted((w.xz(s)[1] - .012, w.xz(s)[1] + .012)))
        klotz(g, c['holz'], *sorted((x, x - .045 * q)), T.y1 - .012, T.y1 + .012, -tb, tb)
        # Türblatt halb in der Wandtasche
        klotz(g, c['holz'], *sorted((x - .065 * q, x - .095 * q)), Y['f'] + .01, T.y1, *sorted((-tb - .02, -tb - .20)))
        if c.get('begehbar'):
            for a, b in ((-B, -tb), (tb, B)):
                kol_kasten(g, *sorted((x + .01 * q, x - .06 * q)), a, b, Y['p'], Y['d'])

    def fuehrerstand(self):
        c, g, Y = self.c, self.g, self.Y
        if lmlib.GROB:
            return
        y = Y['p'] if c.get('quer_zu', True) else Y['f'] - .02
        trieb = 'strom' in c
        beide = trieb and not c.get('links')
        for q in (1, -1) if beide else (1,):
            x = self.l2 - .48
            if c['einrichtung'] == 'laengs' or c.get('laterne'):
                if trieb:
                    fahrschalter(g, q * x, -q * .22, y, q, 'TwHolzRot' if c.get('offen') else 'TwDunkelgrau')
                handbremse(g, q * (x + .05), q * .34, y, q)
            elif c.get('lack') != 'TwRotT':
                if trieb:
                    fahrschalter(g, q * x, 0, y, q, 'TwDunkelgrau', 'neu')
                    klotz(g, c['holz'], *sorted((q * (self.l2 - .22), q * (self.l2 - .34))), y + .55, Y['g'] + .02, -.60, .60)
                    g.lathe('TwSchwarz', (q * (x - .62), 0), [(.16, y), (.03, y + .03), (.03, y + .60), (.17, y + .62), (.18, y + .66), (0, y + .67)], 14, **N0)
                handbremse(g, q * (x - .02), q * .42, y, q)
            elif trieb:                                              # Tatra: Pult mit Pedalen, Sitz, Rückwand der Kabine
                klotz(g, 'TwDunkelgrau', self.l2 - .62, self.l2 - .30, y + .42, Y['g'] - .02, -.86, .86)
                prisma(g, 'TwDunkelgrau', [(self.l2 - .86, Y['g'] - .14), (self.l2 - .60, Y['g'] - .10), (self.l2 - .60, Y['g'] - .02), (self.l2 - .86, Y['g'] - .08)], -.80, .80)
                for z in (-.5, -.34, -.18, .1, .26):
                    klotz(g, 'TwChrom', self.l2 - .80, self.l2 - .76, Y['g'] - .09, Y['g'] - .055, z - .02, z + .02)
                for z in (-.22, .16):
                    prisma(g, 'TwSchwarz', [(self.l2 - .80, y + .02), (self.l2 - .60, y + .16), (self.l2 - .60, y + .19), (self.l2 - .80, y + .05)], z - .06, z + .06)
                polstersitz(g, self.l2 - 1.55, -.30, .16, y + .08, 1, 'TwSchwarz')
                klotz(g, c['holz'], self.l2 - 1.92, self.l2 - 1.88, y, Y['g'] + .1, -c['b'] + .08, .12)
                oben = decke_ueber(self.h, self.l2 - 1.90, Y['d'] - .2, .12, .2)
                stange(g, 'TwChrom', [(self.l2 - 1.90, Y['g'] + .1, .12), (self.l2 - 1.90, oben - .04, .12), (self.l2 - 1.90, oben, .12)], .016)
                flansch(g, 'TwChrom', self.l2 - 1.90, oben, .12, .036)
            if c.get('begehbar') and trieb:
                kol_kasten(g, *sorted((q * (self.l2 - .30), q * (self.l2 - .66))), *sorted((q * .5, -q * .45)) if c.get('lack') != 'TwRotT' else (-.9, .9), y, y + 1.0)

    # ------ offene Plattformen
    def plattformen(self):
        c, g, h, Y, w = self.c, self.g, self.h, self.Y, self.w
        x0, x1 = c['tor']
        for q in (1, -1):
            a = w.s(q * x1, q * self.breite(x1))
            if q > 0:
                b = w.s(x1, -self.breite(x1))
                S = [(a, b)]
            else:                                                   # hinten über die Naht
                a, b = w.s(-x1, -self.breite(x1)), w.s(-x1, self.breite(x1))
                S = [(a, w.L), (0, b)]
            for s0, s1 in S:
                self.haut(s0, s1, c['wehr'], [], [(Y['p'] - .02, Y['g'] + .05, 'TwHolzRot')])
                self.linien(s0, s1, [], c['wehr'])
                leiste(h, w, s0, s1, Y['g'] + .03, Y['g'] + .075, .02, 'TwSchwarz' if c['stirnwand'] == ROT else 'TwHolz', d0=-DICK - .02)
                leiste(h, w, s0, s1, .70, .735, .012, 'TwSchwarz')
            for s in (1, -1):
                # kurzes Seitenstück zwischen Wagenkasten und Einstieg, dann Einstieg mit Scherengitter
                p, r = self.ss(q * c['xk'], q * x0, s)
                self.haut(p, r, c['wehr'], [], [(Y['p'], Y['g'], 'TwHolzRot')])
                for x in (x0, x1):
                    z = s * (self.breite(x) - .02)
                    stange(g, 'TwSchwarz', [(q * x, Y['g'] - .1, z), (q * x, Y['d'] + .01, z)], .019)
                    stange(g, 'TwMessing', [(q * x, Y['u'] + .5, z + s * .05), (q * x, Y['g'] + .15, z + s * .05)], .012)
                zu = s * q < 0                                      # links ist der Einstieg mit dem Gitter geschlossen
                z = s * (self.breite((x0 + x1) / 2) - .03)
                if zu and not lmlib.GROB:
                    for a_, b_ in (((x0, .78), (x1, 1.55)), ((x0, 1.55), (x1, .78)), ((x0, 1.55), (x1, 1.55)), ((x0, .78), (x1, .78))):
                        stange(g, 'TwSchwarz', [(q * a_[0], a_[1], z), (q * b_[0], b_[1], z)], .011)
                P = [(q * x0, z - s * .30), (q * x1, z - s * .30), (q * x1, z), (q * x0, z)]
                st = Y['u'] + .01
                klotz(g, 'TwTritt', *sorted((q * x0, q * x1)), st - .03, st, *sorted((z - s * .32, z + s * .02)))
                klotz(g, 'TwSchwarz', *sorted((q * x0, q * x1)), st, Y['p'] - .02, *sorted((z - s * .30, z - s * .32)))
                if c.get('begehbar'):
                    g.boden(P, st)
                    if zu:
                        kol_kasten(g, *sorted((q * x0, q * x1)), *sorted((z - s * .02, z + s * .02)), st, Y['g'])
            # gebogene Dachstützen an der Stirn
            for z in (-.78, .78):
                x = np.interp(abs(z), [p[1] for p in c['front'][::-1]], [p[0] for p in c['front'][::-1]]) - .03
                stange(g, 'TwSchwarz', [(q * x, Y['g'], z), (q * x, Y['d'] - .2, z), (q * (x + .02), Y['d'] + .01, z * 1.02)], .015)

    def kollision(self):
        c, g, Y, w = self.c, self.g, self.Y, self.w
        if not c.get('begehbar'):
            P = [tuple(p) for p in w.p[:-1]]
            g.kol(P, .1, Y['d'])
            return
        L = []
        for x, br, art, q in self.tueren():
            if art == 'offen':
                L.append(self.ss(x - br / 2, x + br / 2, q))
        if c.get('offen'):
            x0, x1 = c['tor']
            for q in (1, -1):
                for s in (1, -1):
                    L.append(self.ss(q * x0, q * x1, s))
        s = 0.0
        for a, b in sorted(L):
            kol_wand(g, w, s, a, .1, Y['d'], -.02)
            s = b
        kol_wand(g, w, s, w.L, .1, Y['d'], -.02)

    def bau(self):
        self.kasten()
        if self.c.get('offen'):
            self.plattformen()
        self.dachform()
        self.aufbauten()
        self.stirnteile()
        self.fahrwerk()
        self.innen()
        self.kollision()
        verformen(self.g, self.h, self.verzug())
        return self.g


def strahler(c):
    """Lampen im Wagen und Hallenleuchten daneben, für das gebackene Lampenlicht"""
    y = min(c['y']['r'] - .25, c['y']['d'] + .1)
    n = max(3, int(c['l'] / 1.7))
    L = [((-c['l'] / 2 + c['l'] * (i + .5) / n, y, 0.0), 9.0) for i in range(n)]
    for x in np.arange(-c['l'] / 2 - 1, c['l'] / 2 + 1.1, 4.0):
        L += [((float(x), 5.6, z), 190.0) for z in (-2.4, 2.4)]
    return L
