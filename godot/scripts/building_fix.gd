class_name BuildingFix
extends RefCounted
## Richtet die Gebäudedaten beim Laden und legt je Bauteil den Fassadenplan fest.
##
## Warum nötig: Die Gebäude kommen als LoD2-Teile aus der Vermessung. Ein Bau wie das Ständehaus besteht aus zwei
## Dutzend Teilen mit eigenen Bezugshöhen und geschätzten Geschosszahlen. Ohne Abgleich schwebten Teile ohne echten
## Durchgang über dem Platz, Fensterreihen saßen je Teil auf anderer Höhe oder im Boden, und Gesimse liefen quer über
## die Fenster des Nachbarteils.
##
## Hier wird deshalb je Gebäude (gid) EIN Raster bestimmt: Bezugshöhe, Sockel, Geschosshöhe und Reihen gelten für alle
## seine Teile. Dach-, Giebel- und Traufhöhen bleiben unverändert (sie sind relativ zu "ref" gespeichert), der Plan
## rechnet nur in Metern über der gemeinsamen Bezugshöhe. Mehrfaches Anwenden ist unschädlich.
##
## Neue Kartendaten (tools/build_city.py) liefern "open" für Teile mit echtem Freiraum darunter; für ältere Daten steht
## die geprüfte Liste OPEN_PARTS hier.

# Echte Überbauten: Weg darunter und lichte Höhe ab etwa 2,6 m (Prüfung aller hochliegenden Teile gegen das Wegenetz)
const OPEN_PARTS := {
	"osm307294168": true,              # Übergang Schloss – Hofkirche
	"DESNATPU1000Fpnt_12": true,       # Übergang Schloss – Taschenbergpalais
	"DESNATPU1000GdBN_2": true, "DESNATPU1000GdBN_3": true, "DESNATPU1000GdBN_4": true,
	"DESNATPU1000ISbJ_2": true, "DESNATPU1000IirH_8": true, "DESNATPU1000IirH_10": true,
	"DESNATP16D000261_4": true,
}

# Eigenschaften im Fassaden-Shader (CUSTOM2.z, siehe shaders/facade.gdshader)
const F_ASHLAR := 1          # gerechnete Quaderfugen
const F_RUST := 2            # Erdgeschoss als Rustika in Sandstein
const F_CLEAN := 4           # kein Graffito (Schloss, Kirchen, Denkmale)
const F_SGRAF := 8           # Renaissanceputz mit Kratzputzbändern; bei Bauten der 1950er: Arkaden im Erdgeschoss
const F_NOWIN := 16          # Brandwand, fensterlos
const F_OFFICE := 32         # Büros statt Wohnungen
const F_STONE := 64          # Gliederung in Sandstein (sonst gestrichener Putz)
const F_HALL := 128          # Säle hinter den Fenstern (Schloss, Museum)
const F_SHUT := 256          # Rollläden
const F_CORR := 512          # Trapezblech
const LAYER := 1024          # Wandoberfläche 0..7 (tools/blender/facade_textures.py)
const ROWS := 8192           # Zahl der Fensterreihen (bis 511)
const F_DARK := 1 << 22      # Ruine, Leerstand, Baustelle: nachts kein Licht. Höher geht es nicht, der Wert reist als float32

const L_ROUGH := 0           # Rauputz
const L_SMOOTH := 1          # alter Glattputz
const L_BLOCK := 2           # Sandsteinquader
const L_OLDBLOCK := 3        # Sandsteinquader verwittert
const L_BRICK := 4
const L_CONC := 5
const L_AGG := 6             # Waschbeton
const L_FINE := 7            # feinkörniger Sandstein

const E_MONUMENT := 18       # Sandsteinbauten des 19./20. Jahrhunderts in Neorenaissance und Neobarock
const E_CASTLE := 19         # Residenzschloss: Putz mit Sandsteingliederung, Renaissancefenster

# Bauten, deren Aussehen bekannt ist. Name geht vor gid (das Georgentor gehört in den Daten zum Schloss), ein einzelnes Teil vor
# seinem Haus. Außer Stil und Geschosshöhe lassen sich festlegen: Oberfläche (layer), Gliederungsfarbe (trim), Dachfarbe (roof),
# Fenster (pitch, ww, wh, wy, shape), Kellerfenster (cellar: Breite, Höhe, Unterkante), Ladenzone (shopfront), Wiederaufbau der 1950er in der Innenstadt (fifties)
const LOOK_NAME := {
	"Georgenbau": {"style": 1, "era": 18, "wall": "bdb096", "fh": 4.9, "y0": 0.7, "rust": true},
	"Residenzschloss Dresden": {"style": 1, "era": 19, "wall": "dcd8cc", "fh": 4.9, "y0": 0.7},
	"Sächsisches Ständehaus": {"style": 1, "era": 18, "wall": "c0b398", "fh": 6.3, "y0": 1.3, "rust": true, "rows": 4},
	"Kunstakademie": {"style": 1, "era": 18, "wall": "bfb297", "fh": 5.5, "y0": 0.8, "rust": true},
	"Albertinum": {"style": 1, "era": 18, "wall": "b9ac92", "fh": 6.0, "y0": 0.9, "rust": true},
	"Sekundogenitur": {"style": 1, "era": 1, "wall": "dccb9c", "fh": 5.2, "y0": 0.6},
	"Verkehrsmuseum": {"style": 1, "era": 3, "wall": "c9bb9a", "fh": 6.2, "y0": 0.8},
	"Hotel Taschenbergpalais Kempinski": {"style": 1, "era": 1, "wall": "e3cf9f", "fh": 4.25, "y0": 0.7, "plaster": true},
	"Coselpalais": {"style": 1, "era": 1, "wall": "eadcb4", "fh": 4.2, "y0": 0.6, "plaster": true},
	"Kurländer Palais": {"style": 1, "era": 1, "wall": "e6d3a6", "fh": 4.4, "y0": 0.6, "plaster": true},
	"Haus der Kathedrale": {"style": 0, "era": 1, "wall": "e9e2cf", "fh": 3.9, "y0": 0.5},
	"Langer Gang": {"style": 1, "era": 19, "wall": "d8d4c7", "fh": 6.6, "y0": 1.4},
	"Altstädtische Hauptwache": {"style": 1, "era": 2, "wall": "b5a78a", "fh": 5.6, "y0": 1.6},
	"Italienisches Dörfchen": {"style": 1, "era": 2, "wall": "cdbf9f", "fh": 5.0, "y0": 0.8},
	"Gewandhaus": {"style": 1, "era": 1, "wall": "e2d2a8", "fh": 4.0, "y0": 0.6, "plaster": true},
	"Landhaus": {"style": 1, "era": 2, "wall": "e0cfa4", "fh": 4.6, "y0": 0.8, "plaster": true},
	"Japanisches Palais": {"style": 1, "era": 1, "wall": "dcc99a", "fh": 5.2, "y0": 0.8, "plaster": true},
	"Blockhaus": {"style": 1, "era": 1, "wall": "cdbf9f", "fh": 5.4, "y0": 0.7},
	"Neues Rathaus": {"style": 1, "era": 18, "wall": "b9ac92", "fh": 4.8, "y0": 1.2, "rust": true},
	"Deutsches Hygiene-Museum": {"style": 1, "era": 9, "wall": "e4ddca", "fh": 5.0, "y0": 0.6, "plaster": true},
	"Landgericht Dresden": {"style": 1, "era": 18, "wall": "b9ac92", "fh": 4.6, "y0": 1.2, "rust": true},
	"Palais im Großen Garten": {"style": 1, "era": 1, "wall": "b5a88c", "fh": 5.6, "y0": 0.7},
}
const ANNEN_TOWER := {"style": 1, "era": 17, "wall": "75695a", "layer": L_OLDBLOCK, "trim": "6b6052", "roof": "#3f4244", "ww": 1.5, "wh": 3.4, "wy": 1.4, "shape": 1190}
const SPEICHER_VENT := {"style": 1, "era": 7, "wall": "4c4d4a", "layer": L_SMOOTH, "trim": "43443f", "roof": "#4a4b48", "own": true, "fh": 3.0, "y0": 0.3, "rows": 0}
const POLICE_TOWER := {"style": 1, "era": 18, "wall": "948b79", "layer": L_OLDBLOCK, "trim": "877e6b", "roof": "#4a4640", "own": true, "fh": 4.4, "y0": 0.3, "rows": 1,
		"pitch": 1.7, "ww": 0.85, "wh": 2.3, "wy": 0.9}
const SCHUMANN := {"style": 0, "era": 7, "wall": "cbbfa6", "fh": 4.1, "y0": 1.0, "layer": L_SMOOTH, "trim": "6f6554", "roof": "#a04f39"}
const ZEUNER := {"style": 6, "era": 4, "wall": "a0644c", "layer": L_BRICK, "trim": "b7a78a", "roof": "#8c4a3a"}
# Hochhäuser mit eigener Gliederung (facade_towers.gd): hier nur Wandton und Dach
const PUNKT := {"style": 2, "era": 11, "wall": "d6d4ca", "fh": 2.8, "y0": 0.7, "trim": "d6d4ca", "roof": "#6f6e6c"}
const WOHNHEIM := {"style": 2, "era": 11, "wall": "d2d1ca", "fh": 2.82, "y0": 0.9, "trim": "d2d1ca", "roof": "#686764"}
const SCHOKOPACK := {"style": 4, "era": 10, "wall": "c9c7c0", "fh": 3.36, "y0": 0.6, "layer": L_SMOOTH, "trim": "cfcdc6", "roof": "#5e5d5b"}
# Block am Körnerplatz (1898): lachsfarbener Klinker mit Sandstein, Erdgeschoss aus Sandstein, Schiefermansarden
const KOERNER := {"style": 6, "era": 6, "wall": "a8614a", "layer": L_BRICK, "trim": "b7a78a", "roof": "#4b4e52", "rust": true}
const LOOK_GID := {
	# Institut Helmholtzstraße 20 (1950er): hellgrauer Putz, ockerfarbene Fenstergewände, keine Balkone
	"DESNATPU1000I7wV": {"style": 3, "era": 10, "wall": "d6d6d1", "trim": "b0965f", "fh": 3.85, "y0": 0.8, "plain": true},
	"DESNATPU1000I20Z": KOERNER, "DESNATPU1000Fj5K": KOERNER,
	"DESNATPU1000JLh0": WOHNHEIM, "DESNATPU1000CmvG": PUNKT, "DESNATPU1000EIaQ": PUNKT,
	"DESNATPU1000G8xG": {"style": 2, "era": 11, "wall": "d6d4ca", "fh": 2.68, "y0": 0.6, "trim": "d6d4ca", "roof": "#73756b"},
	"DESNATPU1000HDa1_0": SCHOKOPACK, "DESNATPU1000HDa1_2": SCHOKOPACK, "DESNATPU1000HDa1_3": SCHOKOPACK, "DESNATPU1000HDa1_5": SCHOKOPACK,
	"DESNATPU1000Fpnt": {"style": 1, "era": 19, "wall": "dcd8cc", "fh": 4.9, "y0": 0.7},            # Schloss, Südflügel
	"DESNATPU1000EjsO": {"style": 1, "era": 19, "wall": "dcd8cc", "fh": 4.9, "y0": 0.7},            # Schloss, Hauptbau
	"DESNATP1gB0001CU": {"style": 1, "era": 19, "wall": "dcd8cc", "fh": 4.9, "y0": 0.7},            # Schloss, Turmbau
	"DESNATPU1000DbF4": {"style": 1, "era": 18, "wall": "bfb297", "fh": 5.5, "y0": 0.8, "rust": true},   # Kunstverein
	"DESNATPU1000HVmG": {"style": 0, "era": 12, "wall": "ded6c3", "fh": 4.3, "y0": 0.3},            # Pavillon Wilsdruffer Straße
	"DESNATP19o0005o1": {"style": 0, "era": 11, "wall": "d9cba6", "fh": 3.2, "y0": 0.9},            # Hotel an der Frauenkirche
	# Feuer- und Rettungswache Altstadt, Strehlener Straße 23 (2012): roter Putz, durchlaufende Fensterbänder, begrüntes Dach
	"DESNATP16f0000f0": {"style": 4, "era": 12, "wall": "b0301f", "fh": 4.5, "y0": 0.1, "layer": L_SMOOTH, "trim": "c9c7c0", "roof": "#74584a",
			"pitch": 1.5, "ww": 1.43, "wh": 2.65, "wy": 0.25},
	# Güterboden des Alten Leipziger Bahnhofs (um 1875): gelbbrauner Ziegel, Ladetore mit Stichbogen, helle Dachbahn (Luftbild)
	"DESNATPU1000GFzk": {"style": 5, "era": 4, "wall": "94714c", "layer": L_BRICK, "trim": "a58a66", "roof": "#c4c1b6"},
	# Lokschuppen am Neustädter Bahnhof: roter Ziegel mit gelben Feldern, eine Reihe großer Rundbogenfenster
	"DESNATPU1000JGIC": {"style": 5, "era": 4, "wall": "84503a", "layer": L_BRICK, "trim": "a67c48", "roof": "#403e3b", "fh": 11.0, "rows": 1,
			"pitch": 6.4, "ww": 4.2, "wh": 6.2, "wy": 2.6, "shape": 1962},
	# sein Schornstein (gemessen im DOM1, tools/dom_extra.json): glatter Ziegelschaft ohne Fenster
	"DESNATPU1000JGIC_950": {"style": 5, "era": 4, "wall": "84503a", "layer": L_BRICK, "trim": "a67c48", "roof": "#2c2a28", "rows": 0},
	# Wohn- und Geschäftshaus Johann-Meyer-Straße 5 bis 9 (1990er): hellgraue Werksteinplatten, Läden im Erdgeschoss, Flachdach
	"DESNATPU1000DYoJ": {"style": 0, "era": 12, "wall": "c9c5b8", "fh": 3.3, "y0": 0.15, "layer": L_SMOOTH, "trim": "b5b1a5", "roof": "#6d6c6a", "shopfront": true},
	# St. Petersburger Straße 9 (1950er): weißes Fassadenraster mit graublauen Brüstungsfeldern
	"DESNATPU1000HXUK": {"style": 4, "era": 10, "wall": "8ca5b0", "fh": 3.4, "y0": 0.1, "layer": L_SMOOTH, "trim": "e2e2de",
			"pitch": 1.5, "ww": 1.38, "wh": 1.75, "wy": 0.95},
	# Schwimmhallen Freiberger Platz (Neubau 2016): hellgrauer Putz, bodennahes Fensterband, darüber geschlossene Wand
	"DESNATP19o0005Xj": {"style": 4, "era": 12, "wall": "cbc8c0", "fh": 4.4, "y0": 0.1, "rows": 1, "layer": L_SMOOTH, "trim": "c2c0ba", "roof": "#b5b2aa",
			"pitch": 3.6, "ww": 3.45, "wh": 2.8, "wy": 0.9},
	# Polizeidirektion Schießgasse 7 (1900): Sandstein der Neorenaissance, gequaderter Sockel mit Kellerfenstern, Rundbogenfenster im
	# Erdgeschoss, zwei Obergeschosse, Balustrade; Rundtürme an den Ecken und Türme am Mittelbau aus dunklerem Stein
	"DESNATPU1000DmpG": {"style": 1, "era": 18, "wall": "a0967f", "fh": 4.9, "y0": 4.3, "rows": 3, "rust": true, "layer": L_OLDBLOCK, "trim": "968c75",
			"roof": "#5b5650", "pitch": 3.95, "ww": 1.45, "wh": 2.5, "wy": 1.35, "shape": 1032, "cellar": [1.15, 1.35, 2.2]},
	"DESNATPU1000DmpG_0": POLICE_TOWER, "DESNATPU1000DmpG_1": POLICE_TOWER,
	"DESNATPU1000DmpG_3": POLICE_TOWER, "DESNATPU1000DmpG_6": POLICE_TOWER,
	# Erlweinspeicher (1914, heute Hotel): heller Rauputz, hoher Sockel mit Kellerfenstern, dichtes Raster kleiner Fenster,
	# ziegelrote Dächer. Den Baukörper mit seinen zwölf Giebeltürmen setzt tools/speicher.py zusammen.
	"DESNATPU1000Fu1U_960": SPEICHER_VENT, "DESNATPU1000Fu1U_961": SPEICHER_VENT,
	"DESNATPU1000Fu1U": {"style": 0, "era": 7, "wall": "d8ccb6", "fh": 3.15, "y0": 2.1, "rows": 12, "cellar": [1.5, 0.45, 0.85], "layer": L_ROUGH, "trim": "d2c7b1", "roof": "#a04c35",
			"pitch": 2.75, "ww": 1.1, "wh": 1.25, "wy": 0.95, "shape": 512, "plain": true, "door": "_906"},
	# Dresdner Volkshaus am Schützenplatz (1914): gelbgrauer Naturstein, Doppelfenster mit rotbraunen Rahmen
	"DESNATPU1000ETpS": {"style": 1, "era": 9, "wall": "b6ab86", "fh": 3.65, "y0": 0.4, "layer": L_FINE, "trim": "a89d79", "roof": "#8a4c3b",
			"pitch": 3.5, "ww": 2.15, "wh": 1.75, "wy": 1.0, "plain": true},
	# Festspielhaus Hellerau (1911): heller Putz, rotes Ziegeldach
	"DESNATPU1000IXgB": {"style": 0, "era": 7, "wall": "d2c6ac", "layer": L_SMOOTH, "trim": "c9bca1", "roof": "#9c4b36"},
	# Hochschule für Musik, früher Wettiner Gymnasium (1884): Sandstein, Rundbogenfenster im gequaderten Erdgeschoss, Schieferdach
	"DESNATPU1000DNDe": {"style": 1, "era": 18, "wall": "cbb691", "fh": 4.55, "y0": 0.9, "rust": true, "layer": L_FINE, "trim": "a8956f", "roof": "#4d5056",
			"pitch": 2.6, "ww": 1.25, "wh": 2.4, "wy": 1.1, "shape": 1032},
	# Stadthaus Theaterstraße (1923): hellgrauer Kunststein mit flachen Pfeilern, große Sprossenfenster, rotes Ziegeldach
	"DESNATPU1000CCB4": {"style": 1, "era": 9, "wall": "c2bdaf", "fh": 3.6, "y0": 1.0, "layer": L_FINE, "trim": "b6b1a2", "roof": "#99503b",
			"pitch": 3.15, "ww": 1.55, "wh": 2.05, "wy": 0.9},
	# Hülße-Bau der Technischen Universität, früher Landgericht (1907): graubrauner Rauputz, kleine Fenster, rotes Ziegeldach
	"DESNATPU1000Fgao": {"style": 0, "era": 7, "wall": "aaa08d", "fh": 4.0, "y0": 1.0, "layer": L_ROUGH, "trim": "b8ae9a", "roof": "#9a4f3a",
			"pitch": 2.7, "ww": 1.1, "wh": 1.7, "wy": 1.1},
	# Gerhart-Potthoff-Bau, frühere Hochschule für Verkehrswesen (1950er): graubrauner Rauputz, hohe Sprossenfenster in Steinrahmen
	"DESNATPU1000Hk5S": {"style": 0, "era": 10, "wall": "a89b83", "fh": 4.3, "y0": 1.3, "layer": L_ROUGH, "trim": "8d7f68",
			"pitch": 2.75, "ww": 1.35, "wh": 2.1, "wy": 0.95, "plain": true},
	# Georg-Schumann-Bau, Teil desselben Landgerichts: heller Putz mit dunklem Sandstein
	"DESNATPU1000C1qE": SCHUMANN, "DESNATP1cN0000OF": SCHUMANN, "DESNATPU1000Czob": SCHUMANN,
	# Zeuner-Bau (1905): Klinker mit Sandsteingliederung, nach den Nachbarbauten der Hochschule geschätzt (kein brauchbares Bild)
	"DESNATPU1000G7yQ": ZEUNER, "DESNATPU1000EyDG": ZEUNER, "DESNATPU1000DfAJ": ZEUNER,
	# Hauptstaatsarchiv Archivstraße 14 (1915): graubrauner Sandstein, rotes Ziegeldach
	"DESNATPU1000IjOD": {"style": 1, "era": 9, "wall": "a99b82", "fh": 3.9, "y0": 1.2, "layer": L_FINE, "trim": "9c8e75", "roof": "#8d4f3d",
			"pitch": 3.1, "ww": 1.3, "wh": 2.2, "wy": 0.95},
	# Landeskirchenamt Lukasstraße 6 (1897): fast weißer Sandstein, gequadertes Erdgeschoss über hohem Sockel
	"DESNATPU1000JZq9": {"style": 1, "era": 18, "wall": "d3cbb9", "fh": 4.8, "y0": 2.3, "rust": true, "layer": L_FINE, "trim": "c9c0ad", "roof": "#3f4144",
			"pitch": 3.2, "ww": 1.25, "wh": 2.45, "wy": 1.1, "cellar": [1.1, 0.95, 0.9]},
	"DESNATPU1000D7JS": {"fifties": true},      # Seestraße 2 bis 8: Arkaden am Altmarkt
	# Seestraße 12 und das Eckhaus südlich davon: dieselbe Zeile wie das Nachbarhaus von 1956 (Traufe, First und Tiefe gleich),
	# in der Karte wegen fehlender Angaben als Barockbau geführt
	"DESNATPU1000GX6G": {"fifties": true}, "DESNATPU1000CTz7": {"fifties": true},
	"DESNATPU1000JDxF": {"fifties": true},      # Ringstraße 3
	# Annenkirche (1769, Turm 1823): gelber Putz mit Sandsteinpilastern, rotes Mansarddach, Turm aus dunklem Sandstein
	"DESNATPU1000IzLI": {"style": 1, "era": 17, "wall": "e0c58e", "layer": L_SMOOTH, "trim": "b3a27f", "roof": "#a85235",
			"fh": 5.9, "y0": 1.1, "pitch": 4.6, "ww": 1.9, "wh": 3.6, "wy": 1.35, "shape": 1190},
	"DESNATPU1000IzLI_1": ANNEN_TOWER, "DESNATPU1000IzLI_3": ANNEN_TOWER, "DESNATPU1000IzLI_6": ANNEN_TOWER,
	"DESNATPU1000IzLI_8": ANNEN_TOWER, "DESNATPU1000IzLI_9": ANNEN_TOWER, "DESNATPU1000IzLI_10": ANNEN_TOWER,
}

# Neumarkt: Blockbauten, die in der Vermessung nur als Baugrube (3 m) oder als flacher Klotz stehen, mit Mansarddach
# aufgebaut: [Traufhöhe, Höhe der Dachschräge, Rücksprung der Dachschräge]
const MANSARD_GID := {
	"DESNATP1gB0001JN": [17.6, 4.3, 2.3],      # Quartier VI
	"DESNATP1gB0001JR": [17.6, 4.3, 2.3],
	"DESNATP1gB0001JJ": [15.6, 4.3, 2.3],      # Quartier V/1
	"DESNATPU1000EpCj": [20.8, 4.6, 2.6],      # Quartier III
}
# Putztöne der Barockhäuser am Neumarkt: Ocker, Altrosa, Hellgrün, Weiß, Graublau; dazu einzelne Sandsteinfassaden ("s")
const LOT_TONES := ["d8b170", "ebe6da", "d3a193", "b9c6a8", "e8d3a2", "a8b6c4", "e2c4b6", "s", "cdd2c2", "e6c27e", "d5d3cb", "c98f74", "efe3c4"]
# Schulen, Ämter, Kliniken und Hotels tragen keine Klappläden und keine Wohnbalkone
const NO_HOME := ["school", "university", "government", "hospital", "civic", "college", "public", "train_station", "hotel"]
# In Plattenbauweise auch ohne Loggien: Kitas, Büros, Kaufhallen
const WORKPLACE := ["kindergarten", "office", "commercial", "retail", "industrial", "warehouse", "transportation"]
# Quartier Hoym zwischen Rampischer und Landhausstraße (2025): Hausparzellen in glattem Putz ohne barocken Schmuck, Läden im Erdgeschoss.
# Die Seite zur Rampischen Straße nach Straßenbildern vom April 2025, die zur Landhausstraße ist geschätzt.
const NEW_LOTS := ["DESNATP1gB0001JA"]
const NEW_TONES := ["e2c8a0", "cfcdc7", "dfc78e", "e8e0cf", "d9c19c"]
# Öffentliche Bauten und Geschäftshäuser vor 1945: Sandsteinputz, Ocker, gebrochenes Weiß, Graubeige
const OLD_TONES := ["d6c8a8", "cdbd98", "e2d8c2", "d9c48f", "c8bfae", "ddd2b8"]
# Bauten der 1950er Jahre in der Innenstadt: heller Kalkputz mit Sandstein
const FIFTIES := ["e9e0ca", "e4d8bb", "dedaca", "ebe2d0"]

static var enabled := not OS.has_environment("DRESDEN_NOFIX")


## Geländehöhe einer Kachel (gleiche Rechnung wie Terrain.height_at)
class Ground:
	var h := PackedFloat32Array()
	var w := 0
	var c := Vector2.ZERO
	var key := ""                  # Kachel, für den Blick über die Grenze
	var _next := {}                # Nachbarkachel -> geöffnetes Höhenraster (null = gibt es nicht)

	func at(x: float, z: float) -> float:
		if w == 0:
			return NAN
		var half := float(w) * 0.5
		if absf(x - c.x) > half or absf(z - c.y) > half:
			var o := _beyond(x, z, half)
			if not is_nan(o):
				return o
		var fx := clampf(x - c.x + half - 0.5, 0.0, w - 1.001)
		var fz := clampf(z - c.y + half - 0.5, 0.0, w - 1.001)
		var c0 := int(fx)
		var r0 := int(fz)
		fx -= c0
		fz -= r0
		var i := r0 * w + c0
		return lerpf(lerpf(h[i], h[i + 1], fx), lerpf(h[i + w], h[i + w + 1], fx), fz)

	func _beyond(x: float, z: float, half: float) -> float:
		## Häuser ragen über den Kachelrand (FacadeParts). Einzelne Werte aus der Datei des Nachbarn, statt sein ganzes Raster zu laden.
		var p := key.split("_")
		if p.size() != 2:
			return NAN
		var s := Vector2(signf(x - c.x) if absf(x - c.x) > half else 0.0, signf(z - c.y) if absf(z - c.y) > half else 0.0)
		var k := "%d_%d" % [int(p[0]) + 2 * int(s.x), int(p[1]) - 2 * int(s.y)]
		if not _next.has(k):
			_next[k] = FileAccess.open(DataPaths.file("tiles/%s/terrain.f32" % k), FileAccess.READ)
		var f: FileAccess = _next[k]
		if f == null or f.get_length() != w * w * 4:
			return NAN
		var q := c + s * half * 2.0
		var fx := clampf(x - q.x + half - 0.5, 0.0, w - 1.001)
		var fz := clampf(z - q.y + half - 0.5, 0.0, w - 1.001)
		var i := int(fz) * w + int(fx)
		f.seek(i * 4)
		var h00 := f.get_float()
		var h01 := f.get_float()
		f.seek((i + w) * 4)
		var h10 := f.get_float()
		var h11 := f.get_float()
		return lerpf(lerpf(h00, h01, fx - int(fx)), lerpf(h10, h11, fx - int(fx)), fz - int(fz))


static func load_ground(tile_key: String, terrain: Node = null) -> Ground:
	## Höhenraster der Kachel: vom fertigen Terrain, sonst aus der Datei.
	var g := Ground.new()
	g.key = tile_key
	if terrain != null and "heights" in terrain:
		g.h = terrain.heights
		g.w = terrain.grid_w
		g.c = terrain.center
		return g
	var p := tile_key.split("_")
	if p.size() != 2:
		return g
	var path := DataPaths.file("tiles/%s/terrain.f32" % tile_key)
	if not FileAccess.file_exists(path):
		return g
	g.h = FileAccess.get_file_as_bytes(path).to_float32_array()
	g.w = int(round(sqrt(float(g.h.size()))))
	g.c = Tile.center_of(int(p[0]), int(p[1]))
	if g.w * g.w != g.h.size():
		g.w = 0
	return g


static func _area(r: Array) -> float:
	var s := 0.0
	var n := r.size()
	var ax: float = r[n - 1][0]
	var ay: float = r[n - 1][1]
	for i in n:
		var bx: float = r[i][0]
		var by: float = r[i][1]
		s += ax * by - bx * ay
		ax = bx
		ay = by
	return absf(s) * 0.5


static func look_for(b: Dictionary) -> Dictionary:
	## Handvorgaben: zuerst b["look"] aus den Stadtteilskripten (Schlüssel siehe FacadeVorgaben), dann die Tabellen oben
	var lk: Dictionary = b.get("look", {})
	if lk.is_empty():
		lk = LOOK_NAME.get(String(b.get("name", "")), {})
	if lk.is_empty():
		lk = LOOK_GID.get(String(b["id"]), LOOK_GID.get(String(b.get("gid", "")), {}))
	return lk


static func survey(b: Dictionary) -> Dictionary:
	## An der echten Fassade abgelesen: {"wall": Farbe, "st": Vollgeschosse, "style", "era"}, jeder Eintrag kann fehlen
	_table_mutex.lock()                                 # mehrere Kachel-Threads
	if _survey == null:
		var txt := FileAccess.get_file_as_string("res://assets/models/facade/survey.json")
		_survey = JSON.parse_string(txt) if not txt.is_empty() else {}
	var res = (_survey as Dictionary).get(String(b.get("gid", "")), {})
	_table_mutex.unlock()
	return res if res is Dictionary else {}


static func is_dark(b: Dictionary) -> bool:
	## Ruine, Leerstand oder Baustelle laut Karte (tools/leerstand.py): Dort macht nachts niemand Licht
	return _in_list("leerstand", b)


static func is_works(b: Dictionary) -> bool:
	## Betriebsbau auf Bahn- oder Industriefläche oder zwischen Gleisen (tools/betrieb.py): Dort wohnt niemand
	return _in_list("betrieb", b)


static func _era_by_neighbour(b: Dictionary) -> int:
	## Epoche vom belegten Nachbarn unter demselben Dach statt der ausgelosten (tools/nachbarjahr.py), 0 = keine
	_table_mutex.lock()
	if not _lists.has("baujahr"):
		var path := "res://assets/models/facade/baujahr.json"
		var t = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		_lists["baujahr"] = (t as Dictionary).get("epoche", {}) if t is Dictionary else {}
	var res := int((_lists["baujahr"] as Dictionary).get(String(b.get("gid", "")).trim_prefix("DESNAT"), 0))
	_table_mutex.unlock()
	return res


static func _in_list(list: String, b: Dictionary) -> bool:
	## Steht das Haus in dieser Kennungsliste?
	_table_mutex.lock()
	if not _lists.has(list):
		var path := "res://assets/models/facade/%s.json" % list
		var t = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		var set_of := {}
		for g in (t as Dictionary).get("haeuser", []) if t is Dictionary else []:
			set_of["DESNAT" + str(g)] = true
		_lists[list] = set_of
	var res: bool = (_lists[list] as Dictionary).has(String(b.get("gid", "")))
	_table_mutex.unlock()
	return res


static func is_monument(b: Dictionary, era: int) -> bool:
	## Bauten, an denen weder Graffiti noch Ladenzufall vorkommen: Schloss, Kirchen, Sandsteinbauten, Denkmale vor 1800
	return era >= 16 or int(b.get("style", 0)) == 1 or bool(b.get("plain", false)) or String(b.get("kind", "")) in ["church", "cathedral", "chapel", "castle", "palace", "historic", "synagogue"]


static func storey(style: int, era: int) -> Array:
	## [Zielhöhe, kleinste, größte Geschosshöhe, Sockel, Gesimszone] in Metern
	match style:
		2: return [2.80, 2.6, 3.05, 0.90, 0.25]
		4: return [3.60, 3.1, 4.4, 0.10, 0.45]
		5: return [5.0, 3.4, 8.0, 0.10, 0.50]
		7: return [2.6, 2.0, 3.0, 0.0, 0.1]
	match era:
		1: return [3.80, 3.2, 4.5, 0.55, 0.80]
		2: return [3.70, 3.2, 4.4, 0.60, 0.65]
		3: return [3.95, 3.4, 4.7, 0.80, 0.80]
		4: return [3.85, 3.35, 4.4, 1.05, 0.75]
		5: return [3.65, 3.2, 4.2, 1.00, 0.70]
		6: return [3.80, 3.3, 4.4, 0.95, 0.75]
		7: return [3.60, 3.1, 4.1, 0.90, 0.60]
		8, 9: return [3.00, 2.75, 3.4, 0.80, 0.40]
		10: return [3.15, 2.8, 3.6, 0.60, 0.50]
		11: return [2.95, 2.7, 3.4, 0.60, 0.40]
		12: return [3.05, 2.75, 3.6, 0.15, 0.40]
		13: return [3.60, 3.1, 4.2, 0.95, 0.65]
		14: return [2.75, 2.4, 3.1, 0.40, 0.30]
		15: return [4.0, 3.2, 6.0, 0.40, 0.50]
		16: return [8.0, 3.0, 14.0, 0.40, 0.90]
		17: return [12.0, 5.0, 26.0, 1.20, 0.80]
		18: return [5.2, 4.5, 6.4, 0.90, 1.20]
		19: return [4.9, 4.2, 5.8, 0.70, 0.90]
	return [2.9, 2.7, 3.3, 0.80, 0.40] if style == 3 else [3.4, 3.0, 4.2, 0.7, 0.6]


static func _h11(p: float) -> float:
	return FacadeRelief._h11(p)


# --- Richten der Teile einer Kachel ---------------------------------------------------------------------

static func run(blds: Array, gnd: Ground, tile_key := "") -> void:
	## Setzt je Gebäude b["_p"] (Fassadenplan). Teile ohne echten Freiraum darunter bekommen Bodenkontakt.
	_heights(blds, tile_key)
	_low_party(blds, tile_key)
	var groups := {}
	for b: Dictionary in blds:
		if b.has("_p"):
			continue
		var gid: String = str(b.get("gid", b["id"]))
		if not groups.has(gid):
			groups[gid] = []
		(groups[gid] as Array).append(b)
	# Die Teile des Schlosses tragen drei Kennungen, bilden aber einen Bau: gemeinsame Nachbarschaftsprüfung
	var ensemble: Array = []
	for gid in groups:
		var parts: Array = groups[gid]
		_group(parts, gnd)
		if int((parts[0]["_p"] as Dictionary)["era"]) == E_CASTLE:
			ensemble.append_array(parts)
	for gid in groups:
		var parts: Array = groups[gid]
		var near: Array = ensemble if int((parts[0]["_p"] as Dictionary)["era"]) == E_CASTLE else parts
		for b: Dictionary in parts:
			_edges(b, near, gnd)


static func _covered(b: Dictionary, a: Vector2, c: Vector2, nrm: Vector2, grid: Dictionary, cell: float) -> bool:
	## Steht vor mindestens der halben Wand a-c ein fremdes, bodenstehendes Haus? Fünf Stellen, je drei Abstände bis 0,62 m.
	## Teile desselben Hauses zählen nicht, die verdeckten Abschnitte dazwischen kennt _edges genauer.
	var gid := str(b.get("gid", b["id"]))
	var hit := 0
	for f: float in [0.1, 0.3, 0.5, 0.7, 0.9]:
		var m := a.lerp(c, f)
		var found := false
		for d: float in [0.08, 0.35, 0.62]:
			var q := m + nrm * d
			for n: Dictionary in grid.get(Vector2i((q / cell).floor()), []):
				if n.get("stacked", false) or n.get("elev", false) or float(n["eave"]) < 2.0 or not (n["_bb"] as Rect2).has_point(q) \
						or str(n.get("gid", n["id"])) == gid:
					continue
				if Geometry2D.is_point_in_polygon(q, n["_poly"]):
					found = true
					break
			if found:
				break
		if found:
			hit += 1
	return hit >= 3


static func _clean_party(b: Dictionary, grid: Dictionary, cell: float, tile_key: String) -> void:
	## build_city.py sucht Nachbarn im Umkreis von 0,6 m. Bei Vorbauten, die flacher sind, trifft das auch die Außenseite: Dahinter
	## liegt ja das eigene Haus. Ganze Straßenfronten galten so als Brandwand und blieben ohne Fenster. Solche Einträge entfallen.
	var pw: Array = b.get("pw", [])
	var r: PackedVector2Array = b["_poly"]
	var n := r.size()
	if pw.is_empty() or n < 3:
		return
	var area := 0.0
	for i in n:
		area += r[i].cross(r[(i + 1) % n])
	var sgn := 1.0 if area > 0.0 else -1.0
	var keep: Array = []
	for q: Array in pw:
		var m := Vector2(q[0], q[1])
		var ok := true
		# Am Kachelrand steht der Nachbar womöglich in der anderen Kachel: Eintrag behalten
		if tile_key.is_empty() or absf(fposmod(m.x, 2000.0) - 1000.0) > 15.0 and absf(fposmod(m.y + 800.0, 2000.0) - 1000.0) > 15.0:
			for i in n:
				var a := r[i]
				var c := r[(i + 1) % n]
				var mid := (a + c) * 0.5
				if absf(mid.x - m.x) < 0.08 and absf(mid.y - m.y) < 0.08:
					var e := (c - a).normalized()
					ok = _covered(b, a, c, Vector2(e.y, -e.x) * sgn, grid, cell)
					break
		if ok:
			keep.append(q)
	if keep.size() < pw.size():
		b["pw"] = keep


static func _low_party(blds: Array, tile_key := "") -> void:
	## Die Karte nennt jede Wand an einem fremden Haus Brandwand, auch wenn dort nur ein Flachbau steht (Neumarkt: Haus mit 20 m
	## Traufe hinter einem 5 m hohen Ladenbau). Merkt je Haus solche Wände: b["_pl"] = [[Wandmitte, Oberkante des Nachbarn], ...].
	## Ob dort Fenster hingehören, entscheidet buildings.gd (_runs) nach der Lage zur Straße.
	const CELL := 16.0
	var grid := {}
	for b: Dictionary in blds:
		_poly(b)
		var bb := (b["_bb"] as Rect2).grow(0.7)
		for x in range(floori(bb.position.x / CELL), floori(bb.end.x / CELL) + 1):
			for y in range(floori(bb.position.y / CELL), floori(bb.end.y / CELL) + 1):
				var k := Vector2i(x, y)
				if not grid.has(k):
					grid[k] = []
				(grid[k] as Array).append(b)
	for b: Dictionary in blds:
		_clean_party(b, grid, CELL, tile_key)
		var pw: Array = b.get("pw", [])
		if pw.is_empty() or float(b["eave"]) < 5.5:
			continue
		var ref := float(b["ref"])
		var top := ref + float(b["eave"])
		var lim := ref + (10.5 if int(b.get("era", 0)) >= 9 else 6.5)       # jüngere Häuser haben auch über zweigeschossigen Anbauten Fenster
		var gid := str(b.get("gid", b["id"]))
		for q: Array in pw:
			var m := Vector2(q[0], q[1])
			var low := -INF
			for n: Dictionary in grid.get(Vector2i((m / CELL).floor()), []):
				if low >= lim:
					break
				if str(n.get("gid", n["id"])) == gid or not (n["_bb"] as Rect2).grow(0.5).has_point(m):
					continue
				var np: PackedVector2Array = n["_poly"]
				var near := Geometry2D.is_point_in_polygon(m, np)
				for i in np.size():
					if near:
						break
					near = Geometry2D.get_closest_point_to_segment(m, np[i], np[(i + 1) % np.size()]).distance_squared_to(m) < 0.2
				if near:
					low = maxf(low, _top_near(n, m, m))
			if low > -INF and low < lim and top - low > 3.0:
				if not b.has("_pl"):
					b["_pl"] = []
				(b["_pl"] as Array).append([m, low])


## Dachhöhen aus der Vermessung (tools/lod2_heights.py). Für Vergleichsbilder abschaltbar: MAP44_HOEHEN=0
static var heights_on := OS.get_environment("MAP44_HOEHEN") != "0"
static var _survey: Variant = null
static var _lists := {}                     # Kennungslisten (_in_list)
static var _table_mutex := Mutex.new()


static func _heights(blds: Array, tile_key: String) -> void:
	## Bis Datenstand v20 stehen Häuser am Hang oder mit Kellergeschoss zu hoch: Ihre Dachhöhe wurde ab der LoD2-Unterkante
	## gespeichert, aber ab dem mittleren Gelände aufgetragen. Die Tabelle (tools/lod2_heights.py) nennt den Fehler je Teil.
	var path := "res://assets/models/facade/lod2_heights/%s.json" % tile_key
	# Neu gebaute Karten (Feld "open") tragen schon die richtigen Höhen
	if tile_key.is_empty() or not heights_on or not FileAccess.file_exists(path) or not blds.is_empty() and (blds[0] as Dictionary).has("open"):
		return
	var table = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not table is Dictionary:
		return
	for b: Dictionary in blds:
		var err := float((table as Dictionary).get(str(b["id"]).trim_prefix("DESNAT"), 0.0)) * 0.01
		if err == 0.0 or b.has("_p"):
			continue
		if b.get("stacked", false) or b.get("elev", false):
			# Aufsatz: als Ganzes auf die vermessene Höhe
			b["ref"] = float(b["ref"]) - err
			b["base"] = float(b["base"]) - err
			continue
		if float(b["eave"]) - err < 2.2:
			continue
		b["_e0"] = b["eave"]
		b["eave"] = float(b["eave"]) - err
		var rf = b.get("roof")
		if rf is Array and not (rf as Array).is_empty() and not (rf[0] is Array):
			for i in range(1, (rf as Array).size(), 3):
				rf[i] = float(rf[i]) - err
		var ga = b.get("gables")                         # je Dreieck Normale (x, z) und drei Punkte
		if ga is Array:
			for i in range(0, (ga as Array).size() - 10, 11):
				for k in [3, 6, 9]:
					ga[i + k] = float(ga[i + k]) - err


static func _seat(b: Dictionary) -> void:
	## Dach und Giebel liegen in den Daten 5 cm über der Traufe. Wo die Wand ohne Gesims nach oben weitergeht, blieb ein Schlitz,
	## durch den der Himmel schien: Unterkanten der Giebel auf die Wand setzen.
	var ga = b.get("gables")
	if not ga is Array:
		return
	var eave := float(b["eave"])
	for i in range(0, (ga as Array).size() - 10, 11):
		for k in [3, 6, 9]:
			var up := float(ga[i + k]) - eave
			if up > 0.0 and up < 0.25:
				ga[i + k] = eave - 0.01


static func _garage(b: Dictionary) -> void:
	## Bäume über Garagen stehen in der Laservermessung als Dach: Pyramiden von 4 bis 8 m Höhe auf einem Bau von 2,4 m. Einzelne kleine
	## Garagen behalten ihre Dachform, gestaucht auf eine übliche Neigung (höchstens ein Drittel der kurzen Seite, nie über 2 m).
	## b["nebenbau"] setzt ein Stadtteilskript an Bauten, die nicht als Garage eingetragen sind (blasewitz_dach.gd).
	if not String(b.get("kind", "")) in ["garages", "garage", "carport", "shed"] and not b.get("nebenbau", false):
		return
	var rf = b.get("roof")
	var ring: Array = b["rings"][0]
	if not rf is Array or (rf as Array).size() < 9 or rf[0] is Array or ring.size() < 3 or _area(ring) > 90.0:
		return
	var eave := float(b["eave"])
	var rise := 0.0
	for i in range(1, (rf as Array).size(), 3):
		rise = maxf(rise, float(rf[i]) - eave)
	if rise < 3.2:
		return
	var box := Rect2(Vector2(ring[0][0], ring[0][1]), Vector2.ZERO)
	for q: Array in ring:
		box = box.expand(Vector2(q[0], q[1]))
	var f := clampf(minf(box.size.x, box.size.y) / 3.0, 0.4, 2.0) / rise
	for i in range(1, (rf as Array).size(), 3):
		if float(rf[i]) > eave:
			rf[i] = eave + (float(rf[i]) - eave) * f
	var ga = b.get("gables")
	if ga is Array:
		for i in range(0, (ga as Array).size() - 10, 11):
			for k in [3, 6, 9]:
				if float(ga[i + k]) > eave:
					ga[i + k] = eave + (float(ga[i + k]) - eave) * f


static func _group(parts: Array, gnd: Ground) -> void:
	var strips := []
	for b: Dictionary in parts:
		if not b.has("_e0"):
			b["_e0"] = b["eave"]
		_garage(b)
		_seat(b)                                          # vor lift: an Kanten, die unten bleiben, gilt die alte Traufe
		if parts.size() > 1:
			var own := _strip_of(b, parts)
			if not own.is_empty():
				strips.append([b, own])
				continue
		FacadeGables.lift(b)
		_mansard(b)
		FacadeGates.lower(b)
		_seat(b)
	for q: Array in strips:
		_strip_mansard(q[0], q[1])                        # braucht die fertige Traufe des Hauses
		FacadeGates.lower(q[0])
		_seat(q[0])
	# Hauptteil: größte Masse (Grundfläche mal Höhe) bestimmt Raster und Bezugshöhe
	var main: Dictionary = parts[0]
	var best := -1.0
	for b: Dictionary in parts:
		var ring: Array = b["rings"][0]
		var a := _area(ring) if ring.size() >= 3 else 0.0
		b["_a"] = a
		var e := float(b["eave"])
		var w := a * minf(e, 24.0) * (1.0 if e >= 5.0 else 0.25) * (0.1 if b.get("elev", false) or b.get("stacked", false) else 1.0)
		if w > best:
			best = w
			main = b
	var mlook := look_for(main)
	var style := int(main.get("style", 0))
	var told := _era_by_neighbour(main)
	if told > 0:
		for b: Dictionary in parts:
			b["era"] = told
	var era := int(main.get("era", 0))
	var pm: Array = main["pos"]
	# Eine Vorgabe ohne Stil und Epoche nennt nur einzelne Merkmale: Alles Übrige gilt weiter wie bei Häusern ohne Vorgabe
	var partly := not (main.get("look", {}) as Dictionary).is_empty()
	var open := mlook.is_empty() or partly and not mlook.has("style") and not mlook.has("era")
	var sv := survey(main) if mlook.is_empty() or partly else {}
	if not sv.is_empty():
		style = int(sv.get("style", style))
		era = int(sv.get("era", era))
		for b: Dictionary in parts:
			b["wall"] = "#" + String(sv["wall"])
			b["_measured"] = true
	style = int(mlook.get("style", style))
	era = int(mlook.get("era", era))
	if open and style == 4 and (era >= 1 and era <= 10 and (main.get("dk") != null or told > 0) or not sv.has("style") and _steep(main)):
		# Nach heutiger Nutzung (Amt, Klinik, Hotel) als Bürohaus geführt und deshalb mit Glasfassade: An Bauten bis 1962 und unter
		# steilen Dächern gab es die nicht
		style = 6 if era in [4, 7] and String(main.get("kind", "")) in ["commercial", "retail", "industrial"] else 0
		var tone := String(OLD_TONES[int(_h11(float(hash(main["id"]) & 0xFFFF) / 65535.0 * 51.0) * (float(OLD_TONES.size()) - 0.001))])
		for b: Dictionary in parts:
			if int(b.get("style", 0)) == 4:
				b["style"] = style
				b["era"] = era
				b["_bureau"] = true
				if not b.get("wall_osm", false) and not b.has("_measured"):
					b["wall"] = "#" + tone
	var works := open and is_works(main)
	if works and style == 2:
		# Stellwerk, Werkstatt, Verwaltung: in den Daten als Großplatte geführt und deshalb mit Loggien und bunten Feldern
		style = 3
		era = 11
		for b: Dictionary in parts:
			if int(b.get("style", 0)) == 2:
				b["style"] = 3
				b["era"] = 11
				b["wall"] = "#cdc8ba"
				b.erase("pf")
	var lots := false
	if open and style in [0, 1, 4] and (era in [1, 12] or era in [10, 11] and _in_rampische(float(pm[0]), float(pm[1]))) and (_year(main) >= 1990 or style != 1) and _in_neumarkt(float(pm[0]), float(pm[1])):
		# Neumarktquartiere: nach barockem Vorbild wieder aufgebaut (zum Teil mit dem historischen Baujahr in den Daten), große Blöcke aus mehreren Hausparzellen (Buildings._split_lots)
		if style == 4:
			# Als Bürohaus geführt, deshalb mit Glasfarbe und Glasfassade: ein Glashaus mit Satteldach steht dort nirgends
			var tone := String(LOT_TONES[int(_h11(float(hash(main["id"]) & 0xFFFF) / 65535.0 * 73.0) * 6.999)])
			for b: Dictionary in parts:
				b["wall"] = "#" + tone
		style = 0
		era = 12 if NEW_LOTS.has(String(main.get("gid", ""))) else 1
		lots = float(main["_a"]) > 260.0
	var fifties := false
	if mlook.has("fifties") or open and not sv.has("style") and _is_fifties(main, style, era):
		# Ziegelbauten der 1950er mit Steildach, in den Daten zum Teil als Großplatte geführt
		fifties = mlook.has("fifties") or _in_centre(float(pm[0]), float(pm[1]))
		era = 10
		if fifties:
			style = 1
			mlook = {"style": 1, "era": 10, "fh": 3.45, "y0": 1.55}
		elif style == 2:
			style = 0
	var seed := float(hash(main["id"]) & 0xFFFF) / 65535.0
	var gr := _grid(style, era, float(main["eave"]), int(main.get("levels", 1)), mlook, seed, _counted(main))
	var fh: float = gr[0]
	var y0: float = gr[1]
	var att: float = gr[2]
	if sv.has("st"):
		var real := (float(main["eave"]) - y0 - att) / float(sv["st"])
		if real > 2.65 and real < 4.7:
			fh = real
	var gref: float = main["ref"]
	var mono := is_monument(main, era) and not lots
	var dark := is_dark(main)
	# Sandstein an Sockel und Fenstern zeigen Gründerzeithäuser in geschlossener Straße und Würfelhäuser (FacadeVorgaben: stein geht vor)
	var closed := FacadeVorgaben.is_cube(main["rings"][0], float(main["eave"]))
	for b: Dictionary in parts:
		closed = closed or not (b.get("pw", []) as Array).is_empty()
	for b: Dictionary in parts:
		var lk := look_for(b)
		b["_closed"] = closed
		if lk.has("roof"):
			b["roof_col"] = lk["roof"]
		var s := style
		var e := era
		if not lk.is_empty() and (not b.has("look") or lk.has("style") or lk.has("era")):
			s = int(lk.get("style", s))
			e = int(lk.get("era", e))
		elif not mono:
			s = int(b.get("style", style))
			var be := int(b.get("era", era))
			e = era if (era == 1 and be == 12) or sv.has("era") else be
			if lots or era == 1 and s == 4 or sv.has("style"):
				s = style
				e = era
			if era == 10 and (s == 2 or fifties and s == 0):
				s = style
				e = era
		var top := float(b["ref"]) + float(b["eave"])
		if b.get("elev", false) and b.get("stacked", false) and not b.get("open", false) and not OPEN_PARTS.has(str(b["id"])):
			# Fehlmodellierung: hochgesetztes Teil ohne Weg darunter -> Wände bis zum Boden
			b["elev"] = false
			b["stacked"] = false
			b["_ground"] = true
		var r := gref
		var d := float(b["ref"]) - gref
		var on_ground: bool = not b.get("stacked", false) and not b.get("elev", false)
		if b.get("_ground", false):
			d = 0.0
		if absf(d) > fh * 0.6 and on_ground:
			r = gref + roundf(d / fh) * fh             # Hanglage: um ganze Geschosse versetzt, Reihen bleiben auf Höhe
		var f := fh
		var y := y0
		var a := att
		if lk.has("own"):
			# Turmaufsatz mit bekanntem Aussehen: Raster ab seinem eigenen Fuß auf dem Dach
			r = float(b["ref"])
			f = float(lk["fh"])
			y = float(lk["y0"])
			a = 0.4
		elif (s != style or e != era) and not mono:
			# Anbau anderer Bauart (z. B. Garage am Haus): eigenes Raster
			var own := _grid(s, e, top - r, int(b.get("levels", 1)), lk, seed, _counted(b))
			f = own[0]
			y = own[1]
			a = own[2]
		elif top - r < y + f * 0.8 and on_ground:
			var low := _grid(s, e, top - r, 1, {}, seed)   # niedriger Anbau: eine Reihe in passender Höhe
			f = low[0]
			y = low[1]
			a = low[2]
		elif fh < 2.4 and top - r > y + f + a + 1.2 and not mono:
			# Flacher, breiter Hauptteil (Halle, Garage): sein Raster mit gestauchtem Einzelgeschoss passt nicht auf höhere Teile
			var high := _grid(s, e, top - r, int(b.get("levels", 1)), lk, seed, _counted(b))
			f = high[0]
			y = high[1]
			a = high[2]
		y += float(b.get("rise", 0.0))                    # Rücksprung mit eigener Reihenhöhe (tools/speicher.py)
		var rows := int(floorf((top - r - y - a * 0.6) / f + 0.02))
		if lk.has("rows"):
			rows = mini(rows, int(lk["rows"]))
		var pl := _plan(b, s, e, r, top - r, f, y, a, maxi(rows, 0), lk, mono, seed)
		if fifties and s == 1 and e == 10:
			_fifties(pl, main)
		if b.get("_mansard") is Array:
			pl["mansard"] = b["_mansard"]
		if lk.has("cellar"):
			pl["cellar"] = lk["cellar"]
		if works:
			pl["plain"] = true
			pl["flags"] = int(pl["flags"]) | F_OFFICE
		if lk.get("plain", false):
			pl["simple"] = true                           # ohne Verdachungen, Ornamentfelder, Erker und Ecktürmchen
		if lk.has("door") and not String(b["id"]).ends_with(lk["door"]):
			pl["nodoor"] = true                           # ein Eingang für das ganze Haus statt einer Haustür je Bauteil
		if lk.has("shopfront") and top - r > 9.0:
			pl["shopfront"] = true
		if lots and top - r > 9.0:
			pl["lots"] = true
		if dark:
			pl["flags"] = int(pl["flags"]) | F_DARK
			pl["shopfront"] = false
		b["_p"] = pl


static func _in_neumarkt(x: float, z: float) -> bool:
	return x > 570.0 and x < 900.0 and z > -240.0 and z < 22.0 or _in_rampische(x, z)


static func _in_rampische(x: float, z: float) -> bool:
	## Rampische Straße: ab 2008 nach den alten Fassaden wieder aufgebaut, in den Daten als Neubau oder mit ausgelostem Baujahr
	return x >= 900.0 and x < 1000.0 and z > -175.0 and z < -60.0


static func _in_centre(x: float, z: float) -> bool:
	## Wilsdruffer Straße und Altmarkt
	return x > 380.0 and x < 900.0 and z > 15.0 and z < 340.0


static func _is_fifties(b: Dictionary, style: int, era: int) -> bool:
	if era == 10:
		return style <= 2
	# Großplatten haben Flachdächer; ein steiles Dach auf einem frühen DDR-Bau bedeutet Ziegelmauerwerk
	return style == 2 and _year(b) <= 1962 and _ridge(b) - float(b["ref"]) - float(b["eave"]) > 3.2


static func _year(b: Dictionary) -> int:
	var y = b.get("yr")
	return int(y) if y is float or y is int else 1970


static func _fifties(p: Dictionary, main: Dictionary) -> void:
	## Heller Putz mit Sandsteingliederung und durchgehender Ladenzone; rund um den Altmarkt Arkaden
	var pm: Array = main["pos"]
	p["wall"] = Color(String(FIFTIES[int(_h11(float(p["seed"]) * 43.0) * 3.999)]))
	p["trim"] = Color("d3c5a6").lerp(Color("c6b897"), _h11(float(p["seed"]) * 37.1))
	p["shopfront"] = float(p["h"]) > 9.0
	var f := int(p["flags"]) | F_STONE
	f &= ~(F_SHUT | F_ASHLAR)
	if float(pm[0]) < 712.0 and float(p["h"]) > 9.0:
		f |= F_SGRAF
	p["flags"] = f
	p["layer"] = L_SMOOTH
	# breite dreiteilige Fenster in weitem Achsmaß, passend zu den Arkaden
	p["pitch"] = 3.55
	p["ww"] = 1.70
	p["wh"] = minf(1.95, float(p["fh"]) - 1.25)
	p["wy"] = 0.85
	p["shape"] = FacadeRelief.shape_code(0, -1, -1, -1, 4)


static func lot(p: Dictionary, k: int, tone: int) -> Dictionary:
	## Plan einer Hausparzelle im Block: eigene Farbe, eigenes Achsmaß, eigene Geschosshöhen und Schmuckformen.
	## Traufe und Bezugshöhe bleiben die des Blocks, sonst passte das vermessene Dach nicht mehr.
	var seed := fposmod(float(p["seed"]) * 17.31 + float(k) * 0.61803, 1.0)
	var h1 := _h11(seed * 151.3)
	var h2 := _h11(seed * 83.9)
	var modern := int(p["era"]) == 12
	var era := 12 if modern else (1 if h1 < 0.72 else 2)
	var h: float = p["h"]
	var q := p.duplicate()
	q.erase("lots")
	q["seed"] = seed
	q["era"] = era
	var att: float = storey(0, era)[4]
	var y0 := lerpf(0.35, 0.95, h2)
	var room := h - y0 - att
	var n := maxf(roundf(room / lerpf(3.45, 4.15, _h11(seed * 61.7))), 1.0)
	q["fh"] = clampf(room / n, 3.2, 4.6)
	q["y0"] = y0
	q["att"] = att
	q["rows"] = int(n)
	var stone := Color("cdbf9f").lerp(Color("bfae8c"), _h11(seed * 37.1))       # neue Werkstücke: heller als Altbestand
	var t := String(LOT_TONES[tone % LOT_TONES.size()])
	var f := (int(p["flags"]) | F_STONE | F_CLEAN) & ~(F_ASHLAR | F_RUST | F_SHUT | F_OFFICE)       # F_CLEAN: junge, saubere Fassaden
	if t == "s":
		q["wall"] = stone.lightened(0.06)
		q["layer"] = L_FINE
		f |= F_ASHLAR
	else:
		q["wall"] = Color(t)
		q["layer"] = L_SMOOTH
		if _h11(seed * 23.3) < 0.4:
			f |= F_RUST
	q["flags"] = f
	q["trim"] = stone if _h11(seed * 71.9) < 0.75 or t == "s" else Color("e6e0d2")       # sonst weiß gefasste Gliederung
	var g := FacadeRelief.grid(0, era, seed, q["fh"], h)
	for key: String in ["pitch", "ww", "wh", "wy", "shape"]:
		q[key] = g[key]
	if modern:
		q["y0"] = 0.15
		q["fh"] = clampf((h - 0.15 - att) / maxf(roundf((h - 0.15 - att) / 3.6), 1.0), 3.2, 4.4)
		q["rows"] = int((h - 0.15 - att) / float(q["fh"]) + 0.02)
		q["wall"] = Color(String(NEW_TONES[tone % NEW_TONES.size()]))
		q["trim"] = Color("bdb8a6")                # grünlich grauer Naturstein der Ladenzone
		q["layer"] = L_SMOOTH
		q["flags"] = f & ~(F_ASHLAR | F_RUST | F_STONE)
		q["shopfront"] = h > 9.0
	return q


static func _mansard(b: Dictionary) -> void:
	## Mansarddach: am Neumarkt auf flache Blöcke gesetzt (MANSARD_GID), sonst nach Vorgabe aus dem obersten Geschoss des Hauses
	var rf = b.get("roof")
	if b.has("_mansard") or not (rf is Array) or (rf as Array).size() < 9:
		return
	var m: Array = MANSARD_GID.get(String(b.get("gid", "")), [])
	if not m.is_empty():
		if _area(b["rings"][0]) >= 200.0:
			FacadeVorgaben.mansard(b, [m[1], m[2]], m[0], true)
			b["roof_col"] = "#6b4a3c"
		return
	var given = look_for(b).get("mansarde")
	if given is Array and (given as Array).size() >= 2 and float(b["eave"]) - float(given[0]) > 3.0:
		FacadeVorgaben.mansard(b, given, float(b["eave"]) - float(given[0]), false)
		b["roof_col"] = "#4b4e53"                      # Schiefer, solange die Vorgabe keine andere Farbe nennt


static func _strip_of(b: Dictionary, parts: Array) -> Dictionary:
	## In Häuserzeilen führt das LoD2 zwischen zwei Häusern manchmal einen gut 2 m breiten Streifen als eigenen Teil. Trägt das Haus ein
	## Mansarddach nach Vorgabe, ragte der Streifen als Pfeiler ein Geschoss über dessen Traufe. Gibt das Haus zurück, sonst ein leeres Dictionary.
	if b.get("stacked", false) or b.get("elev", false) or look_for(b).has("mansarde") or not b.get("roof") is Array or (b["roof"] as Array).size() < 9:
		return {}
	for o: Dictionary in parts:
		if is_same(o, b) or not look_for(o).get("mansarde") is Array or absf(float(o["ref"]) + float(o["eave"]) - float(b["ref"]) - float(b["eave"])) > 0.8:
			continue
		var sides := _strip_sides(b, o)
		if (sides[0] as Array).size() >= 2 and not (sides[1] as Array).is_empty():
			return o
	return {}


static func _strip_sides(b: Dictionary, house: Dictionary) -> Array:
	## [Mitten der langen Kanten, freie Schmalseiten [a, c]], leer, wenn eine lange Kante weder am Haus noch am Nachbarn liegt
	var r := _poly(b)
	var h := _poly(house)
	var long: Array = []
	var ends: Array = []
	for i in r.size():
		var a := r[i]
		var c := r[(i + 1) % r.size()]
		var m := (a + c) * 0.5
		if a.distance_to(c) < 3.2:
			ends.append([a, c])
			continue
		var e := (c - a).normalized() * 0.25
		var joint := Geometry2D.is_point_in_polygon(m + Vector2(-e.y, e.x), h) or Geometry2D.is_point_in_polygon(m + Vector2(e.y, -e.x), h)
		for q: Array in b.get("pw", []):
			joint = joint or Geometry2D.get_closest_point_to_segment(Vector2(q[0], q[1]), a, c).distance_to(Vector2(q[0], q[1])) < 0.1
		if not joint:
			return [[], []]
		long.append([m.x, m.y])
	return [long, ends]


static func _strip_mansard(b: Dictionary, house: Dictionary) -> void:
	var sides := _strip_sides(b, house)
	var old := float(b["eave"])
	var on_end := func(q: Vector2) -> bool:
		return (sides[1] as Array).any(func(s: Array) -> bool: return Geometry2D.get_closest_point_to_segment(q, s[0], s[1]).distance_to(q) < 0.12)
	# Füllstreifen unter dem Dach an den Schmalseiten entfallen, die Dachkante rückt dort auf die Traufe
	var g: Array = b["gables"] if b.get("gables") is Array else []
	var rest: Array = []
	for k in range(0, g.size() - 10, 11):
		if not on_end.call(Vector2(float(g[k + 2]) + float(g[k + 5]) + float(g[k + 8]), float(g[k + 4]) + float(g[k + 7]) + float(g[k + 10])) / 3.0):
			rest.append_array(g.slice(k, k + 11))
	b["gables"] = rest
	var rf: Array = b["roof"]
	for k in range(0, rf.size() - 2, 3):
		if float(rf[k + 1]) - old < 1.0 and on_end.call(Vector2(rf[k], rf[k + 2])):
			rf[k + 1] = old
	var eave := float(house["ref"]) + float(house["eave"]) - float(b["ref"])
	if old - eave < 1.0 or eave < 3.0:
		return
	var party = b.get("pw", [])
	b["pw"] = sides[0]                                    # nur hier: die langen Seiten bleiben senkrecht
	FacadeVorgaben.mansard(b, [old - eave, float(look_for(house)["mansarde"][1])], eave, false)
	b["pw"] = party
	b["_strip"] = true
	b["roof_col"] = look_for(house).get("roof", "#4b4e53")


static func _counted(b: Dictionary) -> bool:
	## Sind die Geschosse gezählt (OpenStreetMap)? Geschätzte sind in den Kartendaten immer Traufhöhe durch 3,2 (tools/build_city.py).
	## Wo die gezählte Zahl der Schätzung gleicht, hilft die Liste aus tools/geschosse.py.
	return int(b.get("levels", 0)) > 0 and (int(b["levels"]) != maxi(1, roundi(float(b.get("_e0", b["eave"])) / 3.2)) or _in_list("geschosse", b))


static func _grid(style: int, era: int, h: float, levels: int, lk: Dictionary, seed: float, counted := false) -> Array:
	## Geschosshöhe, Sockelhöhe und Gesimszone aus Bauart und Traufhöhe
	var t := storey(style, era)
	var target: float = lk.get("fh", t[0])
	var y0: float = lk.get("y0", t[3])
	var att: float = t[4]
	if style == 5 and h < 3.6:
		return [h - 0.1, 0.0, 0.05]                # Garagen und Schuppen
	if h < y0 + att + 2.45:
		# eingeschossig: Sockel und Gesims so weit zurücknehmen, dass ein Raum von 2,4 m bleibt
		att = minf(att, 0.22)
		y0 = clampf(h - att - 2.45, 0.05, y0)
		return [maxf(h - y0 - att, 2.0), y0, att]
	var room := h - y0 - att
	if lk.has("st") and not lk.has("fh"):
		var real := room / maxf(float(lk["st"]), 1.0)
		if real > 2.3 and real < 6.0:
			return [real, y0, att]
	if lk.has("fh"):
		var nf := maxf(roundf(room / target), 1.0)
		if lk.has("rows"):
			return [target, y0, att]
		return [clampf(room / nf, target * 0.86, target * 1.16), y0, att]
	if era == 16 or era == 17:
		var nk := maxf(roundf(room / target), 1.0)
		return [minf(room / nk, t[2]), y0, att]
	if counted and style != 5 and room / float(levels) > 2.4 and room / float(levels) < 4.9:
		return [room / float(levels), y0, att]
	# Geschosszahl aus den Daten nur, wenn sie eine glaubhafte Geschosshöhe ergibt
	if levels > 0 and room / float(levels) >= float(t[1]) and room / float(levels) <= float(t[2]):
		return [room / float(levels), y0, att]
	var jit := target * (0.97 + 0.06 * _h11(seed * 61.0))
	var n := maxf(roundf(room / jit), 1.0)
	if room / n < float(t[1]) and n > 1.0:
		n -= 1.0
	return [minf(room / n, float(t[2])), y0, att]


static func _plan(b: Dictionary, style: int, era: int, gref: float, h: float, fh: float, y0: float, att: float, rows: int,
		lk: Dictionary, mono: bool, seed_main: float) -> Dictionary:
	var seed := seed_main if mono else float(hash(b["id"]) & 0xFFFF) / 65535.0
	# Profil des Stadtteils, jeder Schlüssel kann fehlen: balkon (0 bis 5, siehe Buildings._balcony_kind), layer (Wandoberfläche),
	# block (Großplatten mit gleicher Zahl sehen gleich aus), wall (vorhanden = Farbe in b["wall"] unverändert übernehmen)
	var pf: Dictionary = b.get("pf", {}) if lk.is_empty() or b.has("look") else {}
	var vor := FacadeVorgaben.merge(lk, pf)
	var form := _h11(float(int(pf["block"]) % 8191) * 0.7341 + 3.7) if pf.has("block") and style == 2 else seed
	var wall := Color.from_string(String(lk.get("wall", b["wall"])), Color(0.8, 0.75, 0.65))
	var kind := String(b.get("kind", ""))
	var h1 := _h11(seed * 91.7)
	var h3 := _h11(seed * 7.7)
	var h6 := _h11(seed * 19.9)
	var flags := 0
	var layer := L_ROUGH
	var trim := wall.lerp(Color(0.93, 0.91, 0.87), 0.60)
	var stone := Color("cabb9f").lerp(Color("b5a88f"), _h11(seed * 37.1))     # Elbsandstein, je Haus anders patiniert
	if era == 0:
		era = 1 if style == 1 else (6 if style == 6 else (8 if style == 3 else 4))
	match style:
		1:
			if era in [16, 18]:
				layer = L_FINE
				flags |= F_ASHLAR | F_STONE | F_HALL
				trim = wall.lightened(0.04)
			elif era == 17:
				layer = L_OLDBLOCK if h6 < 0.5 else L_BLOCK
				flags |= F_STONE
				trim = wall.darkened(0.04)
				if _plaster_like(wall):
					layer = L_SMOOTH               # verputzte Kirche mit Sandsteingliederung
					trim = stone
			elif era == E_CASTLE:
				layer = L_SMOOTH
				flags |= F_SGRAF | F_STONE | F_HALL
				trim = Color("c9bda5")                   # Werkstein nach der Restaurierung: hell, wenig Patina
			elif lk.get("plaster", false) or _plaster_like(wall) or era >= 7:
				layer = L_SMOOTH
				flags |= F_STONE
				trim = stone
			else:
				layer = L_FINE
				flags |= F_ASHLAR | F_STONE
				trim = wall.lightened(0.03)
		2:
			var pk2 := _h11(form * 6.3)
			h3 = _h11(form * 7.7)
			if h3 < 0.30:
				layer = L_AGG                       # Kieselvorsatz: heller Elbkies in Weißzement
				wall = Color("d2cab8") if pk2 < 0.5 else (Color("c9c4b8") if pk2 < 0.8 else Color("d8c9a8"))
			elif h3 < 0.62:
				layer = L_SMOOTH                    # keramische Fliesen, Raster im Shader
				wall = Color("e4dcc6") if pk2 < 0.45 else (Color("dcdcd4") if pk2 < 0.7 else (Color("e3cf9e") if pk2 < 0.88 else Color("c3cfc0")))
			else:
				layer = L_CONC
				var pk := _h11(form * 4.9)
				if pk < 0.2: wall = Color("e6dcc0")
				elif pk < 0.36: wall = Color("e8d8a0")
				elif pk < 0.48: wall = Color("c4d6c6")
				elif pk < 0.58: wall = Color("e2cbc4")
				flags |= F_SHUT
			trim = wall.lerp(Color("b9b6ae"), 0.5)
		3:
			flags |= F_SHUT if h6 > 0.6 and era >= 11 else 0
		4:
			layer = L_CONC
			flags |= F_OFFICE
			trim = Color("5c6166")
		5:
			if era <= 10 and era > 0 and era != 0 and h3 < 0.5 and h > 3.6:
				layer = L_BRICK
				wall = Color("8a5040").lerp(Color("a5694c"), h1)
			elif kind in ["retail", "commercial"] and h > 4.2 and float(b.get("_a", 0.0)) >= 1500.0:
				layer = L_CONC                      # Möbelhaus, Baumarkt, Großmarkt: Blechhülle ohne Fensterreihen
				flags |= F_CORR | F_NOWIN
			elif h3 < 0.72 and h > 3.6:
				layer = L_CONC
				flags |= F_CORR
			else:
				layer = L_ROUGH
			flags |= F_OFFICE
			trim = wall.darkened(0.15)
		6:
			layer = L_BRICK
			wall = _brick_tone(wall, h3) if not lk.has("wall") else wall
			flags |= F_STONE
			trim = Color("c9bda4")
		_:
			layer = L_SMOOTH if era <= 7 or era == 13 else L_ROUGH
			if era in [1, 2, 3]:
				trim = stone
				flags |= F_STONE
			elif era == 4 or era == 5:                    # Villen (13) nur mit Beleg, siehe stein
				trim = stone
				flags |= F_STONE
			elif era == 9 or era == 10:
				trim = stone.lerp(wall, 0.3)
				flags |= F_STONE
			if era in [11, 12] and h6 > 0.45:             # Rollläden gibt es an Bauten bis 1950 nur ausnahmsweise
				flags |= F_SHUT
	if vor.has("stein") and style in [0, 1, 3, 6]:
		if float(vor["stein"]) > 0.0:
			trim = stone if style != 6 else trim
			flags |= F_STONE
		else:
			trim = wall.lerp(Color(0.93, 0.91, 0.87), 0.60)
			flags &= ~F_STONE
	if layer != L_BRICK and not lk.has("wall"):
		wall = _aged(wall)
		if not pf.has("wall") and not b.has("_measured") and not b.get("wall_osm", false) and style in [0, 3]:
			wall = _pastel(wall)
	if mono or float(lk.get("sauber", 0)) > 0.0:       # sauber: laut Foto saniert (Vorgaben der Stadtteile)
		flags |= F_CLEAN
	if kind in ["office", "public", "commercial", "school", "university", "government", "hospital", "civic", "college", "retail", "train_station"]:
		flags |= F_OFFICE
	if lk.get("rust", false) or (era == 3 and style <= 1 and b.get("_closed", false)) or float(vor.get("rust", 0)) > 0.0:
		flags |= F_RUST
	# Epoche nur unsicher geschätzt: glatter Putz und Rechteckfenster ohne jeden Schmuck, den das Los oder die Epoche mitbrächte
	var bare: bool = float(pf.get("schlicht", 0)) > 0.0 and style in [0, 3, 6]
	if bare:
		layer = L_SMOOTH
		flags &= ~(F_SHUT | F_ASHLAR | (0 if float(vor.get("rust", 0)) > 0.0 else F_RUST))
		if float(vor.get("stein", 0)) <= 0.0:
			trim = wall.lerp(Color(0.93, 0.91, 0.87), 0.60)
			flags &= ~F_STONE
	if pf.has("layer"):
		layer = clampi(int(pf["layer"]), 0, 7)
		wall = Color.from_string(String(b["wall"]), wall)
	if lk.has("layer"):
		# An Bildern abgelesen: gilt statt der ausgelosten Oberfläche
		layer = int(lk["layer"])
		if lk.has("wall"):
			wall = Color(String(lk["wall"]))
		flags &= ~F_CORR
	if lk.has("trim"):
		trim = Color(String(lk["trim"]))
	# Baujahre nach 1945 ohne Denkmaleintrag sind aus der Zensusverteilung gezogen (tools/facade_eras.py), nur Flachdach oder junge Kennung
	# belegen den Neubau. Ein Haus mit Steildach bekommt deshalb weder bodentiefe Fenster mit Gittern noch Balkone zur Straße
	var id := String(b["id"])
	var bureau: bool = b.get("_bureau", false) and style != 4
	var quiet: bool = era in [11, 12] and style in [0, 3] and not lk.has("era") and (bureau \
		or _ridge(b) - float(b["ref"]) - float(b["eave"]) > 2.0 and not id.begins_with("DESNATP1"))
	if bureau:
		flags = (flags | F_OFFICE) & ~F_SHUT
	var g := FacadeRelief.grid(style, 10 if quiet and era == 12 else era, form, fh, h)
	if bare:
		g["shape"] = FacadeRelief.shape_code(0, -1, -1, -1, 2)
	for k: String in ["pitch", "ww", "wh", "wy", "shape"]:
		if lk.has(k):
			g[k] = lk[k]
	return {"bare": bare, "style": style, "era": era, "seed": seed, "gref": gref, "h": h, "fh": fh, "y0": y0, "att": att, "rows": rows,
		"flags": flags, "layer": layer, "wall": wall, "trim": trim, "mono": mono,
		# Wand zum Nachbarn hin geschlossen: Wohnhäuser an der Grundstücksgrenze. Bei Großbauten treffen dort nur Flügel aufeinander
		"firewall": style in [0, 3, 6] and not mono and float(b.get("_a", 0.0)) < 2500.0,
		"plain": lk.get("plain", false) or bureau or kind in NO_HOME or style == 2 and kind in WORKPLACE,          # ohne Klappläden und Wohnbalkone
		"balcony": 0 if _in_neumarkt(float(b["pos"][0]), float(b["pos"][1])) else int(pf.get("balkon", -1)),                         # -1 = nicht bekannt
		"vor": vor, "quiet": quiet,
		"pitch": g["pitch"], "ww": g["ww"], "wh": g["wh"], "wy": g["wy"], "shape": g["shape"], "ed": {}}


static func _plaster_like(c: Color) -> bool:
	## Helle oder deutlich farbige Wandfarbe spricht für Putz, matte graubraune für Sandstein
	return c.get_luminance() > 0.74 or c.s > 0.42 or c.h > 0.2


static func _brick_tone(wall: Color, h: float) -> Color:
	## Gealterter Klinker ist bräunlich und matt. Luftbildfarben sind dafür zu rot und zu satt.
	if wall.s > 0.25 and wall.get_luminance() < 0.72:
		if wall.h > 0.075 and wall.h < 0.2:
			return Color.from_hsv(clampf(wall.h, 0.085, 0.115), minf(wall.s, 0.40), clampf(wall.v, 0.50, 0.72))      # gelber Klinker
		return Color.from_hsv(lerpf(0.026, 0.060, h), clampf(wall.s, 0.34, 0.47), clampf(wall.v, 0.42, 0.58))
	return Color("875a49") if h < 0.6 else Color("b59a6e")


static func _aged(c: Color) -> Color:
	## Kräftige Putzfarben bleichen aus: Sättigung über 0,34 stauchen
	return Color.from_hsv(c.h, 0.34 + (c.s - 0.34) * 0.4, c.v, c.a) if c.s > 0.34 else c


# --- Kanten: wo steht ein Nachbarteil davor? ---------------------------------------------------------------

static func _pastel(c: Color) -> Color:
	## Ausgeloste Rosa-, Grün- und Blautöne zurücknehmen, Creme, Sand und Ocker bleiben. Violett und Altrosa gibt es an Dresdner
	## Häusern kaum: Sie stammen aus dem Farbstich der Luftbilder und werden zu einem warmen Grau.
	if c.h > 0.062 and c.h < 0.17 or c.s < 0.04:
		return c
	if c.h > 0.64 and c.h < 0.985:
		return Color.from_hsv(0.085, c.s * 0.45, c.v, c.a)
	return Color.from_hsv(c.h, c.s * (0.7 if c.h > 0.17 and c.h < 0.45 else 0.55), c.v, c.a)


static func _poly(b: Dictionary) -> PackedVector2Array:
	if b.has("_poly"):
		return b["_poly"]
	var r := PackedVector2Array()
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for p in b["rings"][0]:
		var v := Vector2(p[0], p[1])
		r.append(v)
		lo = lo.min(v)
		hi = hi.max(v)
	b["_poly"] = r
	b["_bb"] = Rect2(lo, hi - lo).grow(0.4)
	return r


static func _top_near(n: Dictionary, a: Vector2, c: Vector2) -> float:
	## Oberkante des Nachbarteils entlang der Strecke a-c: Traufe oder höher liegende Dachpunkte in Wandnähe
	var t := float(n["ref"]) + float(n["eave"])
	var rf = n.get("roof")
	if rf != null:
		var ref := float(n["ref"])
		for q in range(0, (rf as Array).size() - 2, 3):
			var y := ref + float(rf[q + 1])
			if y > t:
				var p := Vector2(rf[q], rf[q + 2])
				if Geometry2D.get_closest_point_to_segment(p, a, c).distance_squared_to(p) < 0.5:
					t = y
	return t


static func _ridge(b: Dictionary) -> float:
	## Höchster Punkt des Teils samt Dach (Dachhöhen sind auf ref bezogen)
	if not b.has("_rt"):
		var t := float(b["eave"])
		var r = b.get("roof")                        # ("top" enthält nur Punktnummern der flachen Decke)
		if r is Array:
			for i in range(1, (r as Array).size(), 3):
				t = maxf(t, float(r[i]))
		b["_rt"] = float(b["ref"]) + t
	return b["_rt"]


static func _steep(b: Dictionary) -> bool:
	## Liegt mehr als die Hälfte des Dachs steiler als 27 Grad? So flach endet das Ziegeldach, darunter beginnen Blech und Pappe
	var r = b.get("roof")
	if not r is Array:
		return false
	var all := 0.0
	var steep := 0.0
	for i in range(0, (r as Array).size() - 8, 9):
		var o := Vector3(r[i], r[i + 1], r[i + 2])
		var n := (Vector3(r[i + 3], r[i + 4], r[i + 5]) - o).cross(Vector3(r[i + 6], r[i + 7], r[i + 8]) - o)
		all += absf(n.y)
		if absf(n.y) < n.length() * 0.891:
			steep += absf(n.y)
	return steep > all * 0.5


static func _support(b: Dictionary, cand: Array, base: float) -> float:
	## Turmaufsätze und Laternen beginnen in den Vermessungsdaten stellenweise mehrere Meter über dem Dach darunter und
	## schweben. Liefert dann die Traufhöhe dieses Unterbaus als neue Unterkante, sonst INF.
	var ring: Array = b["rings"][0]
	var pos := Vector2(b["pos"][0], b["pos"][1])
	var top := float(b["ref"]) + float(b["eave"])
	var best := -INF
	var eave := INF
	for i in ring.size() + 1:
		var q := pos
		if i < ring.size():
			var v2: Array = ring[(i + 1) % ring.size()]
			q = Vector2((float(ring[i][0]) + float(v2[0])) * 0.5, (float(ring[i][1]) + float(v2[1])) * 0.5).lerp(pos, 0.15)
		for n: Dictionary in cand:
			if float(n["base"]) > base - 0.3 or not (n["_bb"] as Rect2).has_point(q) or not Geometry2D.is_point_in_polygon(q, n["_poly"]):
				continue
			var r := _ridge(n)
			if r > base - 0.3:
				return INF                             # sitzt bereits auf oder im Unterbau
			if r > best and r < top:
				best = r
				eave = float(n["ref"]) + float(n["eave"]) - 0.2
	return eave


static func _lowest(ring: Array, gnd: Ground) -> float:
	## Tiefster Geländepunkt entlang der Wände, alle 2 m: dazwischen kann eine Mulde oder Kellerrampe liegen.
	var lowest := INF
	for i in ring.size():
		var q := Vector2(ring[i][0], ring[i][1])
		var q2 := Vector2(ring[(i + 1) % ring.size()][0], ring[(i + 1) % ring.size()][1])
		var steps := clampi(ceili(q.distance_to(q2) / 2.0), 2, 80)
		for k in steps:
			var m := q.lerp(q2, float(k) / steps)
			lowest = minf(lowest, gnd.at(m.x, m.y))
	return lowest


static func _edges(b: Dictionary, near: Array, gnd: Ground) -> void:
	## Kantenliste für Außenring und Höfe: p["ed"][ring][kante] = [[t0, t1, Unterkante, Fenster ab (absolut), verdeckt], ...]
	## Einfache Häuser ohne Nachbarteile brauchen keinen Eintrag.
	var p: Dictionary = b["_p"]
	var stacked: bool = b.get("stacked", false)
	var fixed: bool = b.get("_ground", false)
	var base := float(b["base"])
	if fixed:
		var lowest := _lowest(b["rings"][0], gnd)
		if is_finite(lowest):
			base = minf(base, lowest) - 0.4
		else:
			base = minf(base, float(p["gref"]) - 0.6)
		b["base"] = base
	elif not stacked and not b.get("elev", false) and not b.get("open", false) and not OPEN_PARTS.has(str(b["id"])):
		# Hanglage: Die Unterkante aus den Vermessungsdaten liegt stellenweise über dem Gelände, dann klafft ein Spalt
		# unter der Wand. Tiefer als 10 m darunter liegen nur Datenlücken am Kartenrand, keine Kellerrampen.
		var lowest := _lowest(b["rings"][0], gnd)
		if is_finite(lowest) and base > lowest - 0.15:
			base = maxf(lowest - 0.4, base - 10.0)
			b["base"] = base
	if near.size() < 2:
		return
	var top := float(b["ref"]) + float(b["eave"])
	var me := _poly(b)
	var mybb: Rect2 = b["_bb"]
	var cand: Array = []
	for n: Dictionary in near:
		if n == b or is_same(n, b):
			continue
		_poly(n)
		if (n["_bb"] as Rect2).intersects(mybb):
			cand.append(n)
	if cand.is_empty():
		return
	if stacked and not b.get("elev", false) and not b.get("open", false) and not OPEN_PARTS.has(str(b["id"])):
		var sup := _support(b, cand, base)
		if is_finite(sup):
			base = sup
			b["base"] = base
	var ed := {}
	var rings: Array = b["rings"]
	for ri in rings.size():
		var ring: Array = rings[ri]
		var cnt := ring.size()
		for i in cnt:
			var a := Vector2(ring[i][0], ring[i][1])
			var c := Vector2(ring[(i + 1) % cnt][0], ring[(i + 1) % cnt][1])
			var ln := a.distance_to(c)
			if ln < 0.3:
				continue
			var e := (c - a) / ln
			var nr := Vector2(e.y, -e.x)
			# Außenrichtung: der Punkt knapp daneben liegt nicht im eigenen Grundriss
			var mid := (a + c) * 0.5
			if Geometry2D.is_point_in_polygon(mid + nr * 0.12, me) == (ri == 0):
				nr = -nr
			var box := Rect2(a, Vector2.ZERO).expand(c).grow(0.45)
			var hits: Array = []
			var ts: Array = [0.0, 1.0]
			for n: Dictionary in cand:
				if not (n["_bb"] as Rect2).intersects(box):
					continue
				hits.append(n)
				if ln < 1.2:
					continue
				# Teilungspunkte: wo der Umriss des Nachbarteils die Prüflinien vor (und bei Aufsätzen hinter) der Wand kreuzt
				var np: PackedVector2Array = n["_poly"]
				var v0 := np[np.size() - 1] - a
				for v: Vector2 in np:
					var v1 := v - a
					for off: float in ([0.3, 0.1, -0.1, -0.35] if stacked else [0.3, 0.1, -0.1]):
						var d0 := v0.dot(nr) - off
						var d1 := v1.dot(nr) - off
						if (d0 < 0.0) != (d1 < 0.0):
							var t := v0.lerp(v1, d0 / (d0 - d1)).dot(e)
							if t > 0.4 and t < ln - 0.4:
								ts.append(t / ln)
					v0 = v1
			if hits.is_empty() and not stacked:
				continue
			ts.sort()
			var res: Array = []
			for k in ts.size() - 1:
				var t0: float = ts[k]
				var t1: float = ts[k + 1]
				if (t1 - t0) * ln < 0.4 and ts.size() > 2:
					if not res.is_empty():
						res[-1][1] = t1
						continue
				var m := a.lerp(c, (t0 + t1) * 0.5)
				var out := m + nr * 0.3
				var ins := m - nr * 0.35
				var o1 := m + nr * 0.1
				var i1 := m - nr * 0.1
				var wmin := -INF
				var lift := -INF
				var under := false
				for n: Dictionary in hits:
					var np: PackedVector2Array = n["_poly"]
					var nb := float(n["base"])
					if Geometry2D.is_point_in_polygon(out, np) and nb < top - 1.0 and not (n.get("elev", false) and nb > base + 2.0):
						wmin = maxf(wmin, _top_near(n, a.lerp(c, t0), a.lerp(c, t1)))
					if stacked and nb < base - 0.8 and Geometry2D.is_point_in_polygon(ins, np):
						under = true
					# Deckungsgleiche Wände (z. B. Zwerchhaus in der Flucht der Hauptwand): Nur ein Teil zeigt sie, das höhere
					# erst oberhalb des niedrigeren. Sonst flimmern zwei Fensterraster ineinander.
					if nb < top - 1.0 and not n.get("elev", false) and Geometry2D.is_point_in_polygon(i1, np) and not Geometry2D.is_point_in_polygon(o1, np):
						var nt := float(n["ref"]) + float(n["eave"])
						if minf(nt, top) - float(p["gref"]) < 6.5 and absf(nt - top) > 3.0:
							# flaches Sockelteil unter einem hohen Baukörper (Johanneum): der hohe behält seine Wand bis zum Boden
							if nt > top and nb < base + 1.5:
								lift = top
							elif nt < top:
								wmin = maxf(wmin, base)        # bleibt eine freie Wand, auch wenn die Karte dort eine Brandwand vermutet
						elif nt < top - 0.4 or (nt < top + 0.4 and str(n["id"]) < str(b["id"])):
							lift = maxf(lift, nt)
				var bot := base
				if stacked and not under and not OPEN_PARTS.has(str(b["id"])) and not b.get("open", false) and not b.get("elev", false):
					# aufgesetztes Teil, das hier über den Unterbau hinausreicht: Wand bis zum Boden führen
					bot = minf(gnd.at(a.x, a.y), gnd.at(c.x, c.y)) - 0.4
					if not is_finite(bot):
						bot = base
				if lift > bot:
					bot = minf(lift, top)
					wmin = maxf(wmin, bot)
				var hidden := wmin > top - 0.35
				if not res.is_empty() and absf(float(res[-1][2]) - bot) < 0.05 and (float(res[-1][3]) == wmin or absf(float(res[-1][3]) - wmin) < 0.3) and bool(res[-1][4]) == hidden:
					res[-1][1] = t1
				else:
					res.append([t0, t1, bot, wmin, hidden])
			if res.size() == 1 and float(res[0][3]) == -INF and absf(float(res[0][2]) - base) < 0.05:
				continue
			if not ed.has(ri):
				ed[ri] = {}
			ed[ri][i] = res
	p["ed"] = ed
