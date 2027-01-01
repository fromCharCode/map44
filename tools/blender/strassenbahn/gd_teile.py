"""erzeugt strassenbahnmuseum_teile.gd: Werkstoffe aus Farbwerten, Schilder aus der Form der Wagen"""
import sys, math; sys.dont_write_bytecode=True
import os
HIER = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HIER, '..', '..', '..', '')
sys.path[:0] = [HIER]
import numpy as np
import wagen
import halle_museum as hm
# Farben der Wagen in sRGB, nach Fotos geschätzt
F = {
    'TwCreme': (232, 214, 160), 'TwCremeT': (236, 222, 180), 'TwWeiss': (236, 234, 222), 'TwRot': (150, 24, 24), 'TwRotT': (168, 27, 23),
    'TwGelb': (240, 190, 20), 'TwBraun': (84, 24, 22), 'TwGruen': (40, 110, 60), 'TwGruengrau': (92, 104, 92), 'TwDunkelgrau': (70, 74, 78),
    'TwRahmen': (58, 60, 60), 'TwDachgrau': (120, 126, 134), 'TwDachhell': (190, 190, 182), 'TwHolz': (186, 120, 60), 'TwHolzDunkel': (96, 58, 34),
    'TwHolzRot': (130, 50, 30), 'TwInnen': (225, 218, 196), 'TwInnenHolz': (150, 104, 60), 'TwBodenHolz': (140, 105, 70), 'TwBodenRot': (130, 50, 40),
    'TwPolster': (30, 90, 55), 'TwPolsterRot': (140, 40, 36), 'TwStahl': (170, 170, 170), 'TwChrom': (205, 205, 210), 'TwChromMatt': (190, 190, 195),
    'TwMessing': (200, 160, 70), 'TwGold': (215, 170, 60), 'TwGummi': (28, 28, 30), 'TwSchwarz': (36, 36, 38), 'TwZiel': (240, 240, 225),
    'TwLampe': (255, 250, 220), 'TwScheinwerfer': (250, 250, 240), 'TwEisen': (110, 112, 115), 'TwRotlicht': (170, 20, 20), 'TwOrange': (220, 110, 30),
    'TwTritt': (80, 80, 80), 'TwLeder': (70, 45, 30), 'TwIsolator': (120, 50, 35), 'TwDachgeraet': (130, 136, 142), 'TwFern': (40, 46, 52),
    'TwHolzGrau': (130, 125, 115),
}
lin=lambda c: [(v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c]
col=lambda c,k=1.0: 'Color(%.3f, %.3f, %.3f)'%tuple(min(.66,v*k) for v in lin(c))
RAU={'TwChrom':(.18,.9),'TwChromMatt':(.34,.8),'TwStahl':(.38,.6),'TwMessing':(.28,.85),'TwGold':(.32,.7),'TwEisen':(.55,.2),'TwGummi':(.85,0),'TwDachgrau':(.62,0),'TwDachhell':(.60,0),'TwLeder':(.6,0),'TwPolster':(.72,0),'TwPolsterRot':(.5,0),'TwSchwarz':(.45,0),'TwIsolator':(.3,0),'TwTritt':(.6,.3),'TwZiel':(.35,0),'TwFern':(.15,0),'TwInnen':(.55,0),'TwDunkelgrau':(.5,0),'TwGruengrau':(.5,0),'TwRahmen':(.6,0)}
HOLZ={'TwHolz':.62,'TwHolzDunkel':.55,'TwHolzRot':.55,'TwHolzGrau':.6,'TwInnenHolz':.7,'TwBodenHolz':.55}
GL=('TwCreme','TwCremeT','TwWeiss','TwRot','TwRotT','TwGelb','TwBraun','TwGruen')
o=[]
for n,c in F.items():
    if n in ('TwLampe','TwScheinwerfer','TwRotlicht'): continue
    k=.80 if n in ('TwWeiss','TwCreme','TwCremeT','TwInnen','TwZiel') else .9
    if n in HOLZ:
        d=[v*HOLZ[n]*.9 for v in lin(c)]
        o.append('\t"%s": [%s, 0.48, 0.0, 0.3, 8, {"farbe2": Vector3(%.3f, %.3f, %.3f), "halle": RAUM}],'%(n,col(c,.9),*d))
    else:
        r,m=RAU.get(n,(.30,0) if n in GL else (.55,0))
        o.append('\t"%s": [%s, %.2f, %.2f, %.2f, 0, Z],'%(n,col(c,k),r,m,.18 if n in GL else .35))
SCH=[]
NR={'tw_309':'309','bw_87':'87','tw_937':'937','bw_307':'307','tw_1644':'1644','bw_1135':'1135','tw_1716':'1716','bw_1314':'1314','tw_1820':'1820','bw_1219':'1219','tw_1587':'1587','bw_1413':'1413','tw_1734':'1734','bw_2015':'2015','tw_2000':'2000','bw_272':'272 105','tw_226':'226 001'}
XS={'tw_1734':(1.8,),'bw_2015':(1.8,),'tw_2000':(2.3,),'bw_272':(2.3,),'tw_226':(1.9,),'tw_1644':(1.25,)}
FB={'gold':'GOLD','dunkel':'DUNKEL','hell':'HELL'}
def eintrag(t,P,n,h,f): return '[%s, Vector3(%.3f, %.3f, %.3f), %.1f, %.3f, %s]'%(t,*P,math.degrees(math.atan2(n[0],n[1])),h,FB[f])
for k,nr in NR.items():
    c=wagen.WAGEN[k]; w=wagen.Wagen(c); Y=w.Y; W=w.w; f=w.verzug(); E=[]
    rot=c['lack']=='TwRotT' if 'lack' in c else False
    fb='gold' if c.get('offen') else 'hell' if rot else 'dunkel'
    yb=[b for b in c['baender'] if b[2] in ('TwRot','TwGelb')]
    y=(yb[0][0]+yb[0][1])/2 if yb else (Y['k']+min(Y['g'],1.5))/2 + .02
    hs=.13
    for x in XS.get(k,(0.0,)):
        for q in (1,-1):
            s=W.s(x*(1 if q>0 else 1),q*w.breite(x)); P=W.map(np.array([s]),np.array([y]),np.array([.012]))[0]; P,=f(P[None])
            E.append(eintrag('"%s"'%nr,P,W.at(np.array([s]))[1][0],hs,fb))
    yv=1.30 if c.get('offen') else 1.47 if yb else Y['g']-.27 if c.get('silber') else 1.30 if rot else Y['g']-.17
    if c.get('offen'): yv=1.38
    sv=0.0 if (c.get('offen') or c.get('silber') or rot) else .21
    for q in (1,-1):
        s=w.sc+sv if q>0 else (sv if sv>0 else W.L-1e-4)
        P=W.map(np.array([s]),np.array([yv]),np.array([.014]))[0]; P,=f(P[None])
        E.append(eintrag('"%s"'%nr,P,W.at(np.array([s]))[1][0],.12,fb))
    if 'ziel' in c:
        P=W.map(np.array([w.sc]),np.array([sum(c['ziel'])/2]),np.array([.03]))[0]; P,=f(P[None]); E.append(eintrag('"Sonderfahrt"',P,(1,0),.085,'dunkel'))
    if c.get('dachlampen'):
        for q in (1,-1): E.append(eintrag('"Sonderfahrt"',(q*(w.l2+.016),Y['d']+.23,0),(q,0),.10,'dunkel'))
    if k=='tw_1716':
        e=.34
        for q in (1,-1): E.append(eintrag('"11"',(q*(w.l2-e)+q*.113,Y['d']+.07+.20,0),(q,0),.20,'dunkel'))
    SCH.append('\t"%s": [%s],'%(k,',\n\t\t'.join(E)))
O = np.array([-16.6, -3986.8])
U = np.array([.3946, -.9189])
V = np.array([.9189, .3946])
SOK = -1.90
GU = math.degrees(math.atan2(.9189, .3946))
B = ['\t{"file": "../strassenbahn/halle_museum.glb", "x": %.3f, "y": %.2f, "z": %.3f, "yaw": %.2f, "name": "StrabHalle", "gruppe": "Strassenbahnmuseum", "gids": ["DESNATPU1000C1Gj", "DESNATP1e80002OU"], "fern": {}},' % (O[0], SOK, O[1], GU - 90)]
def stelle(k, u, v, y, gier):
    x, z = O + U * u + V * v
    B.append('\t{"file": "../strassenbahn/%s.glb", "x": %.3f, "y": %.3f, "z": %.3f, "yaw": %.2f, "name": "%s", "gruppe": "Strassenbahnmuseum", "gids": [], "fern": {}},' % (k, x, y, z, gier, 'Strab_' + k))
for k, (u, v, sued) in hm.WAGENPLATZ.items():
    stelle(k, u, v, SOK + .010, GU + (180 if sued else 0))
# Betriebshof: Achsen entlang der Abstellgleise
for n, k, x, z, y, gids in (('BhHalle', 'halle_abstell', 69.09, -3969.22, -1.96, '"DESNATP1e80002OF"'), ('BhWerk', 'halle_werk', 162.05, -3949.96, -2.05, '"DESNATPU1000EUAO"'), ('BhSandturm', 'sandturm', 63.5, -3989.0, -2.04, '')):
    B.insert(0, '\t{"file": "../strassenbahn/%s.glb", "x": %.3f, "y": %.2f, "z": %.3f, "yaw": %.2f, "name": "%s", "gruppe": "Betriebshof", "gids": [%s], "fern": {}},' % (k, x, y, z, math.degrees(math.atan2(.6092, .793)) - 90, n, gids))
B.insert(0, '\t{"file": "../strassenbahn/normaluhr.glb", "x": -91.5, "y": -2.56, "z": -3820.3, "yaw": 78.0, "name": "Normaluhr", "gruppe": "Trachenberger Platz", "gids": [], "fern": {}},')
stelle('tw_226', -17.0, 40.35, -2.035, GU + 180 - 1.8)
PU = ['\t"%s": [Vector2(%.2f, %.2f), "%s", %s],' % (k, u, v, b, 'true' if s else 'false') for k, (u, v, b, s) in hm.PULTE.items()]
WA = ['\tVector2(%.2f, %.2f),' % (u, v) for u, v, _ in hm.TAFELN]
t='''extends RefCounted
## Werkstoffe und Beschriftung der Museumswagen und der Museumshalle. Lage der Schilder aus der Wagenform gerechnet
## (tools/blender/strassenbahn/wagen.py): [Text, Ort im Wagen, Gier in Grad, Versalhöhe, Farbe]

const RAUM := Vector4(17.83, -4026.4, 0.3946, -0.9189)      # Mitte der Halle und ihre Richtung für das Hallenlicht
const Z := {"halle": RAUM}

## Halle und Wagen, der letzte Eintrag steht im Freien auf dem Hof
const BAUTEN := [
%s
]

## Pulttafeln: Ort in Hallenmaßen (u nach Norden, v nach Osten), Blickrichtung, schmal
const PULTE := {
%s
}
## Stellwände der Ausstellung, Mitte in Hallenmaßen
const WAENDE := [
%s
]

const WAGENFARBEN := {
%s
}

const HALLENFARBEN := {
	"TmPutz": [Color(0.560, 0.430, 0.235), 0.90, 0.0, 0.1, 0, {}],
	"TmSockel": [Color(0.250, 0.240, 0.215), 0.92, 0.0, 0.15, 0, {}],
	"TmZiegel": [Color(0.290, 0.118, 0.070), 0.86, 0.0, 0.6, 11, {"platte": Vector2(0.250, 0.077), "fuge": 0.008, "wechsel": 0.14, "farbe2": Vector3(0.205, 0.078, 0.050), "farbe3": Vector3(0.350, 0.160, 0.098)}],
	"TmSand": [Color(0.400, 0.330, 0.225), 0.90, 0.0, 0.2, 0, {}],
	"TmBruch": [Color(0.290, 0.245, 0.180), 0.92, 0.0, 0.35, 1, {"platte": Vector2(0.62, 0.34), "fuge": 0.012, "wechsel": 0.16}],
	"TmOrtgang": [Color(0.160, 0.170, 0.175), 0.55, 0.0, 0.5, 0, {}],
	"TmTor": [Color(0.215, 0.230, 0.235), 0.55, 0.0, 0.5, 0, {}],
	"TmRahmen": [Color(0.330, 0.340, 0.330), 0.60, 0.0, 0.4, 0, {}],
	"TmBlech": [Color(0.300, 0.315, 0.320), 0.50, 0.3, 0.5, 0, {}],
	"TmStahl": [Color(0.170, 0.215, 0.250), 0.50, 0.0, 0.4, 0, Z],
	"TmHolz": [Color(0.205, 0.255, 0.290), 0.70, 0.0, 0.5, 0, Z],
	"TmBretter": [Color(0.420, 0.370, 0.285), 0.80, 0.0, 0.2, 8, {"farbe2": Vector3(0.300, 0.255, 0.190), "halle": RAUM}],
	"TmWand": [Color(0.560, 0.550, 0.510), 0.85, 0.0, 0.25, 0, Z],
	"TmBoden": [Color(0.270, 0.270, 0.255), 0.42, 0.0, 0.35, 1, {"platte": Vector2(5.5, 5.5), "fuge": 0.006, "wechsel": 0.04, "versatz": 0.0, "halle": RAUM}],
	"TmFliese": [Color(0.170, 0.062, 0.042), 0.50, 0.0, 0.5, 1, {"platte": Vector2(0.15, 0.15), "fuge": 0.005, "wechsel": 0.12, "versatz": 0.0, "halle": RAUM}],
	"TmPflaster": [Color(0.150, 0.145, 0.138), 0.80, 0.0, 0.9, 1, {"platte": Vector2(0.17, 0.15), "fuge": 0.014, "wechsel": 0.22}],
	"TmGrube": [Color(0.230, 0.225, 0.210), 0.80, 0.0, 0.9, 0, Z],
	"TmSchiene": [Color(0.290, 0.280, 0.270), 0.32, 0.6, 0.4, 0, Z],
	"TmNut": [Color(0.022, 0.021, 0.020), 0.95, 0.0, 0.2, 0, Z],
	"TmGelb": [Color(0.640, 0.420, 0.030), 0.50, 0.0, 0.3, 0, Z],
	"TmSchwarz": [Color(0.022, 0.022, 0.024), 0.50, 0.0, 0.3, 0, Z],
	"TmGruen": [Color(0.022, 0.085, 0.045), 0.40, 0.0, 0.3, 0, Z],
	"TmOliv": [Color(0.130, 0.130, 0.065), 0.55, 0.0, 0.5, 0, Z],
	"TmBlau": [Color(0.035, 0.110, 0.290), 0.50, 0.0, 0.3, 0, Z],
	"TmLampenschirm": [Color(0.030, 0.060, 0.045), 0.35, 0.0, 0.2, 0, Z],
	"BhWeiss": [Color(0.600, 0.605, 0.595), 0.80, 0.0, 0.25, 0, {}],
	"BhBlau": [Color(0.060, 0.078, 0.100), 0.45, 0.0, 0.3, 0, {}],
	"BhBeton": [Color(0.330, 0.320, 0.295), 0.85, 0.0, 0.5, 10, {"platte": Vector2(4.8, 2.4), "fuge": 0.004, "wechsel": 0.06, "versatz": 0.0}],
	"BhTrapez": [Color(0.380, 0.400, 0.410), 0.45, 0.3, 0.4, 1, {"platte": Vector2(6.0, 0.16), "fuge": 0.030, "wechsel": 0.02}],
	"BhUnter": [Color(0.120, 0.112, 0.102), 0.80, 0.0, 0.4, 1, {"platte": Vector2(0.28, 6.0), "fuge": 0.060, "wechsel": 0.05}],
	"BhGruendach": [Color(0.105, 0.110, 0.055), 0.95, 0.0, 1.0, 2, {}],
	"BhGranit": [Color(0.250, 0.235, 0.212), 0.88, 0.0, 0.9, 1, {"platte": Vector2(1.0, 3.0), "fuge": 0.010, "wechsel": 0.14, "granit": 0.6}],
	"BhGelb": [Color(0.640, 0.390, 0.016), 0.40, 0.0, 0.3, 0, {}],
	"TmUhr": [Color(0.600, 0.600, 0.570), 0.35, 0.0, 0.1, 0, {}],
}

const EINFACH := {
	"TmZiegeldach": [Color(0.088, 0.086, 0.088), 0.88, 0.0],
	"TmPappe": [Color(0.078, 0.077, 0.075), 0.93, 0.0],
	"TmFensterFern": [Color(0.040, 0.048, 0.054), 0.16, 0.0],
	"TmFensterdunkel": [Color(0.034, 0.041, 0.046), 0.12, 0.0],
	"BhSolar": [Color(0.016, 0.022, 0.042), 0.14, 0.2],
	"TmGlas": [Color(0.120, 0.140, 0.140), 0.10, 0.0, {"deckt": 0.26}],
	"TmOberlicht": [Color(0.460, 0.500, 0.500), 0.30, 0.0, {"deckt": 0.78}],
	"TwGlas": [Color(0.060, 0.070, 0.070), 0.05, 0.0, {"deckt": 0.20}],
	"TwGlasMatt": [Color(0.420, 0.420, 0.390), 0.40, 0.0, {"deckt": 0.72}],
}
const DURCHSICHTIG := ["TmGlas", "TmOberlicht", "TwGlas", "TwGlasMatt"]

const LEUCHTEN := {
	"TmRoehre": [Color(0.640, 0.640, 0.620), Color(1.0, 0.96, 0.88), 2.20, 3.20],
	"TwLampe": [Color(0.560, 0.550, 0.500), Color(1.0, 0.90, 0.72), 0.50, 1.40],
	"TwScheinwerfer": [Color(0.560, 0.560, 0.540), Color(1.0, 0.92, 0.78), 0.10, 0.50],
	"TwRotlicht": [Color(0.300, 0.012, 0.010), Color(1.0, 0.06, 0.03), 0.02, 0.20],
}

const GOLD := Color(0.72, 0.52, 0.18)
const DUNKEL := Color(0.07, 0.05, 0.05)
const HELL := Color(0.86, 0.84, 0.76)

const SCHILDER := {
%s
}
'''%('\n'.join(B), '\n'.join(PU), '\n'.join(WA), '\n'.join(o), '\n'.join(SCH))
open(R+'godot/scripts/strassenbahnmuseum_teile.gd','w').write(t)
