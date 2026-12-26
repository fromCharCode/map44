extends RefCounted
## Weitere nachgebaute Brücken in der Stadt (Weißeritz, Bahngelände). Gleiche Einträge wie ElbBridges.LIST, Modelle ebenfalls
## unter res://assets/models/bruecken/. Eigene Datei, damit beide Listen unabhängig voneinander wachsen können.
## Maße, Belege und Annahmen in docs/bruecken_stadt.md.

const Blocks := preload("res://scripts/bridge_blocks.gd")

const LIST: Array[Dictionary] = [
	# Hochstraße über Fabrikstraße, Kraftwerksgelände und Gleise. Freitreppen und Flügelmauern gehören zum Modell
	{"tile": "408_5654", "file": "nossener", "name": "Nossener Brücke", "lod2": ["DESNATPU10000xzt"],
		"zones": [[-196.0, 176.0, -40.0, 22.0]], "steps": [[-196.0, -168.0, -42.0, -33.0], [-188.0, -158.0, 13.5, 19.5], [139.0, 166.0, 15.0, 21.0]],
		"fences": [[-186.0, -164.0, 12.5, 17.0]],
		"low": 12.0, "field": 3.0, "steel": "#4a6264", "steel2": "#5a7071", "rail": "#5d6b78", "bars": "senkrecht",
		"rod": [0.2, 0.012, 0.04, 0.044, 0.06], "panel": Vector3(0.10, 1.06, 1.0)},
	{"tile": "408_5654", "file": "nossener_zwickauer", "name": "Nossener Brücke, Zwickauer Straße", "lod2": ["DESNATPU10000gyl", "fill:1190251235"],
		"zones": [[-50.0, 37.0, -20.0, 12.0], [37.0, 113.0, -22.0, -4.3]], "steps": [[-48.0, -17.0, -24.0, -15.0], [-46.0, -15.0, 7.0, 14.0]],
		"low": 14.0, "field": 3.0, "steel": "#4a6264", "steel2": "#5a7071", "rail": "#5d6b78", "bars": "senkrecht",
		"rod": [0.2, 0.012, 0.04, 0.044, 0.06], "panel": Vector3(0.10, 1.06, 1.0)},
	# Fahrbahnen, Gleise und Gehwege bleiben aus der Karte. Die beiden Laternen standen 30 cm tief in den Mittelstreifen
	{"tile": "408_5656", "file": "hamburger", "name": "Brücke Hamburger Straße", "keep_top": true, "lod2": ["DESNATPU10001Rx1", "fill:150287846"],
		"half": 17.0, "from": -29.0, "to": 30.0, "low": -0.9, "lamp_y": [[-22.8, -3.2, -0.54], [-23.8, 4.6, -0.54]],
		"field": 2.0, "steel": "#2f2b29", "steel2": "#3a3634", "rail": "#8b8f90", "bars": "senkrecht",
		"rod": [0.125, 0.014, 0.014, 0.06, 0.07], "panel": Vector3(0.12, 1.25, 1.0)},
	# Hochstraße in zwei Teilen: Rampen über die Weißeritz und gemeinsamer Überbau. DESNATPU2000035T reicht über beide.
	# DESNATPU10005ygI ist eine Rampe unter der Rampe, die es nicht gibt: Fotos zeigen dort einen ebenen Parkplatz
	{"tile": "408_5654", "file": "loebtauer_nord", "name": "Löbtauer Brücke, Rampen",
		"lod2": ["DESNATPU2000035T", "DESNATP1cN0000BZ", "DESNATPU10005ygI", "fill:4074427", "fill:4076592", "fill:1258071477"],
		"zones": [[-163.0, 97.0, -27.0, 50.0]], "low": 7.9, "fences": [[-163.0, -155.0, 35.0, 47.0], [-163.0, -155.0, -11.0, 3.0]],
		"caps": [
			# Das Gelände füllt den Anfang der Westrampe bis über die Fahrbahn
			[[-156.53, 36.32], [-149.85, 35.04], [-141.99, 33.53], [-140.11, 43.35], [-147.97, 44.86], [-154.65, 46.14], 7.5],
			# Höcker unter dem Deck am Anfang der Wernerstraße, Rest der Rampe, die es nicht gibt
			[[-4.0, -9.5], [13.8, -9.5], [13.8, 11.5], [-4.0, 11.5], 6.4],
			# Auslauf des Damms vor dem Widerlager der Ostrampe, dort ist der Boden eben (Foto von 2020)
			[[-154.0, -10.2], [-145.0, -10.2], [-145.0, 0.4], [-154.0, 0.4], 6.05],
			# Erdbuckel im Höhenraster (Reste der Pfeiler, 1,2 und 0,5 m hoch) auf den ebenen Flächen unter der Brücke
			[[151.0, -1.5], [170.0, -1.5], [170.0, 5.5], [151.0, 5.5], 6.5], [[-72.0, 15.5], [-60.0, 15.5], [-60.0, 22.5], [-72.0, 22.5], 6.55]],
		"field": 2.0, "steel": "#5a6063", "steel2": "#c3c7c6", "rail": "#c9cccb", "bars": "senkrecht",
		"rod": [0.125, 0.012, 0.028, 0.05, 0.06], "panel": Vector3(0.13, 1.03, 1.0)},
	# Rest der beiden Rampen jenseits der Kachelgrenze: Stützwände, Kappen und Fahrbahn bis zu den Rampenfüßen
	{"tile": "408_5656", "file": "loebtauer_rampe", "name": "Löbtauer Brücke, Rampen", "lod2": ["fill:1258071477"],
		"zones": [[-35.0, 31.0, -34.0, 34.0]], "low": 5.5,
		"field": 2.0, "steel": "#5a6063", "steel2": "#c3c7c6", "rail": "#c9cccb", "bars": "senkrecht",
		"rod": [0.125, 0.012, 0.028, 0.05, 0.06], "panel": Vector3(0.13, 1.03, 1.0)},
	{"tile": "408_5654", "file": "loebtauer_sued", "name": "Löbtauer Brücke", "lod2": ["DESNATPU2000035T", "fill:4074427", "fill:4076592"],
		"zones": [[-203.0, -120.0, -40.0, -10.0], [-120.0, -38.0, -31.0, 23.0], [-40.0, 80.0, -3.0, 31.0], [80.0, 120.0, -17.0, 21.0],
			[120.0, 160.0, -39.0, 5.0], [160.0, 225.0, -76.0, -18.0]],
		"low": 12.0, "caps": [
			# Das Höhenraster steigt schon 9 m vor dem Widerlager auf Fahrbahnhöhe und füllte dort den Raum unter dem Überbau
			[[197.8, -67.6], [206.3, -74.8], [220.2, -58.2], [211.7, -51.1], 10.4],
			# Damm unter dem Ende des Decks
			[[206.9, -74.0], [210.6, -77.1], [221.4, -64.3], [217.7, -61.1], 15.2]],
		"field": 2.0, "steel": "#5a6063", "steel2": "#c3c7c6", "rail": "#c9cccb", "bars": "senkrecht",
		"rod": [0.125, 0.012, 0.028, 0.05, 0.06], "panel": Vector3(0.13, 1.03, 1.0)},
	# Rampen hinter dem südlichen Widerlager: Stützwände, Kappen und Fahrbahnen bis auf Geländehöhe
	{"tile": "408_5654", "file": "loebtauer_suedrampe", "name": "Löbtauer Brücke, Südrampen", "lod2": ["fill:4074430"],
		"zones": [[-28.0, 30.0, -36.0, 38.0]], "low": 13.0,
		"field": 2.0, "steel": "#5a6063", "steel2": "#c3c7c6", "rail": "#c9cccb", "bars": "senkrecht",
		"rod": [0.125, 0.012, 0.028, 0.05, 0.06], "panel": Vector3(0.13, 1.03, 1.0)},
	# Fahrbahnen und Gleise bleiben. Vor dem Ostwiderlager lief das Höhenraster als Böschung aus, dort steht eine Mauer im Fluss
	{"tile": "408_5654", "file": "loebtauer_strasse", "name": "Brücke Löbtauer Straße", "keep_top": true, "lod2": ["DESNATPU10001ukh"],
		"zones": [[-33.5, 35.5, -10.5, 10.5]], "low": 5.9, "caps": [[[23.2, -10.0], [32.8, -10.0], [17.2, 9.0], [7.6, 9.0], 1.9]],
		"field": 2.4, "steel": "#4a4d4e", "steel2": "#4a4d4e", "rail": "#4a4d4e", "bars": "senkrecht",
		"rod": [0.12, 0.012, 0.018, 0.06, 0.06], "panel": Vector3(0.12, 0.99, 1.0)},
	{"tile": "408_5656", "file": "froebelstrasse", "name": "Brücke Fröbelstraße", "keep_top": true, "lod2": ["DESNATP1gB0001EB"],
		"zones": [[-21.5, 21.5, -21.8, 22.8]], "low": 5.0,
		# Bankette vor den Widerlagern, sonst steckten die Balken in der Böschung
		"caps": [[[-15.4, -20.9], [-11.5, -20.9], [-11.5, 21.6], [-15.4, 21.6], 3.2], [[11.5, -20.9], [15.4, -20.9], [15.4, 22.0], [11.5, 22.0], 3.2]],
		"field": 2.5, "steel": "#a9a89f", "steel2": "#a9a89f", "rail": "#b6b4aa", "bars": "senkrecht",
		"rod": [0.125, 0.012, 0.018, 0.06, 0.06], "panel": Vector3(0.12, 0.99, 1.0)},
]

## Laternen der Karte, deren Mast das Modell selbst trägt: Mitte x, z, Richtung x, z, Rechteck s von, s bis, t von, t bis. Dort
## entfallen sie, sonst stünden sie doppelt, einzelne sogar auf dem Gelände unter dem Deck. Der zweite Eintrag nennt das zugehörige Modell.
const LAMP_ZONES := [
	["408_5654", "nossener", -1415.0, 1111.0, 0.8355, 0.5494, -186.0, 173.0, -26.0, 17.0],
	["408_5654", "nossener_zwickauer", -1185.0, 1327.0, 0.594, 0.804, -44.0, 112.0, -18.0, 9.0],
]
## Dasselbe an gebogenen Brücken: einzelne Standorte x, z (Umkreis 1 m). An der Hochstraße stehen die meisten auf dem Boden darunter
const LAMP_SPOTS := [
	["408_5654", "loebtauer_nord", [[-1783.7, 282.9], [-1777.8, 316.5], [-1770.6, 349.4], [-1763.3, 382.3], [-1756.1, 414.9], [-1740.5, 492.9],
		[-1790.4, 243.2], [-1799.1, 204.2], [-1742.3, 204.7], [-1735.8, 248.0], [-1736.3, 281.5], [-1741.4, 314.6], [-1744.9, 346.7], [-1743.8, 378.8], [-1738.3, 411.1], [-1729.6, 450.2], [-1722.5, 490.6]]],
	["408_5656", "loebtauer_rampe", [[-1751.8, 163.3], [-1747.0, 183.9], [-1802.9, 188.1]]],
	["408_5654", "loebtauer_sued", [[-1738.9, 534.7], [-1745.7, 576.6], [-1777.1, 658.3], [-1785.4, 703.2], [-1784.3, 745.4], [-1772.6, 792.9], [-1754.0, 834.3],
		[-1705.2, 908.8], [-1722.6, 535.8], [-1745.3, 624.4], [-1761.5, 662.7], [-1769.3, 704.3], [-1768.1, 746.5], [-1757.5, 787.3], [-1718.2, 863.7], [-1692.5, 898.8]]],
	["408_5654", "loebtauer_suedrampe", [[-1676.0, 941.3], [-1642.7, 972.0], [-1664.4, 929.8], [-1632.2, 959.0]]],
]
## Wege, die in der Karte auf dem Boden liegen, hier aber auf einem Modell: Markierung und Verkehr folgen damit der Kartenhöhe statt dem Gelände
const DECK_ROADS := {"408_5654": [["loebtauer_nord", 1258071477, 1258071480], ["loebtauer_suedrampe", 4074430, 156762128]],
	"408_5656": [["loebtauer_rampe", 1258071477, 1258071480]]}
## Straßen, die auf einem entfallenen Körper lagen: höchstens diese Höhe
const ROAD_Y := {33168824: 6.45}

## Straßenstück am Ostende der Nossener Brücke: in der Karte noch Brücke, dort liegt aber schon Gelände in Straßenhöhe. Der Kartenbau
## setzte eine 7 m lange Platte mit Brüstung und Geländer mitten auf die Fahrbahn
const STUB := 41887438

## Höchste Geländehöhe unter Brücken, wo das Raster zu hoch liegt: Umriss x, z und Höhe je Kachel
const BEDS := {
	# Nossener Brücke, Rampe östlich der Zwickauer Straße: Im Raster steht nur die Südhälfte des Damms, sein Rand wölbt sich an der
	# Mittelwand bis über die Fahrbahn der Nordhälfte. Unter dem Modell liegt er deshalb 25 cm tiefer
	"408_5654": [[[-1148.0, 1346.9], [-1143.2, 1353.3], [-1153.1, 1360.6], [-1157.8, 1354.2], 16.67],
		[[-1143.2, 1353.3], [-1138.5, 1359.7], [-1148.3, 1367.0], [-1153.1, 1360.6], 16.84],
		[[-1138.5, 1359.7], [-1133.7, 1366.2], [-1143.6, 1373.5], [-1148.3, 1367.0], 17.02],
		[[-1133.7, 1366.2], [-1128.9, 1372.6], [-1138.8, 1379.9], [-1143.6, 1373.5], 17.20],
		[[-1128.9, 1372.6], [-1124.2, 1379.0], [-1134.1, 1386.3], [-1138.8, 1379.9], 17.37],
		[[-1124.2, 1379.0], [-1119.4, 1385.5], [-1129.3, 1392.8], [-1134.1, 1386.3], 17.55],
		[[-1119.4, 1385.5], [-1114.7, 1391.9], [-1124.6, 1399.2], [-1129.3, 1392.8], 17.70],
		[[-1114.7, 1391.9], [-1109.9, 1398.3], [-1119.8, 1405.6], [-1124.6, 1399.2], 17.85]],
	# Weißeritz unter den Bahnbrücken kurz vor der Mündung. Das Luftbild zeigt zwischen beiden Brücken Wasser in voller Breite,
	# das Raster eine Rinne von 4 m zwischen Dammresten. Sohle ober- und unterhalb bei -3,66 und -3,77
	"408_5656": [[[-2933.0, -1019.0], [-2932.6, -1045.0], [-2931.0, -1069.5], [-2928.8, -1075.0], [-2928.0, -1080.0], [-2917.4, -1080.0], [-2917.6, -1071.0],
		[-2916.6, -1066.0], [-2914.2, -1061.0], [-2914.6, -1050.0], [-2916.8, -1024.0], [-2917.4, -1016.0], [-2923.0, -1016.0], -3.72]],
	# Blaues Wunder, Widerlager Blasewitz: Im Raster läuft der gemauerte Rampenkopf als runder Hügel bis 15 m vor die Mauer aus und lag
	# hell neben der Unterkante des Überbaus. Hier steht die Weghöhe davor und an der Südseite. Die Streifen beginnen 60 cm hinter der
	# Mauerflucht, sonst standen Spitzen des Rasters am Mauerfuß heraus
	"416_5656": [[[5492.9, -187.3], [5477.7, -178.2], [5480.6, -173.4], [5495.8, -182.5], -1.6],
		[[5495.8, -182.5], [5479.7, -172.9], [5482.0, -169.1], [5498, -178.7], -1.9],
		[[5498, -178.7], [5482.0, -169.1], [5484.6, -164.8], [5500.6, -174.4], -2.1],
		[[5500.6, -174.4], [5484.6, -164.8], [5487.1, -160.5], [5503.1, -170.1], -2.4],
		[[5503.1, -170.1], [5487.1, -160.5], [5489.4, -156.8], [5505.4, -166.3], -2.8],
		[[5505.4, -166.3], [5489.4, -156.8], [5492.2, -153.1], [5507.8, -162.4], -2.9],
		[[5490.3, -158.7], [5486.8, -156.6], [5490.8, -149.9], [5494.3, -152], -2.45],
		[[5486.8, -156.6], [5483.4, -154.6], [5487.4, -147.9], [5490.8, -149.9], -2.24],
		[[5483.4, -154.6], [5480, -152.5], [5484, -145.8], [5487.4, -147.9], -2.02],
		[[5480, -152.5], [5476.5, -150.5], [5480.5, -143.8], [5484, -145.8], -1.81],
		[[5476.5, -150.5], [5473.1, -148.4], [5477.1, -141.7], [5480.5, -143.8], -1.59],
		[[5473.1, -148.4], [5469.7, -146.4], [5473.7, -139.7], [5477.1, -141.7], -1.38],
		[[5469.7, -146.4], [5466.2, -144.3], [5470.2, -137.6], [5473.7, -139.7], -1.16],
		[[5466.2, -144.3], [5462.8, -142.3], [5466.8, -135.6], [5470.2, -137.6], -0.95],
		[[5462.8, -142.3], [5459.4, -140.2], [5463.4, -133.5], [5466.8, -135.6], -0.73],
		[[5459.4, -140.2], [5455.9, -138.2], [5459.9, -131.5], [5463.4, -133.5], -0.52],
		[[5455.9, -138.2], [5452.5, -136.1], [5456.5, -129.4], [5459.9, -131.5], -0.3],
		[[5482.4, -174.5], [5481.1, -173.7], [5478.1, -175.5], [5474, -178.3], [5468.4, -186.6], [5473.4, -189.6], -1.5]],
}

## Fahrbahn und Gehwege zwischen Deckende und festem Boden: Kachel, Kennung des Decks, je Belag die Punktepaare Deckrand und Boden.
## Am Blauen Wunder braucht das Raster hinter der Stirnmauer gut zwei Meter, um von der Weghöhe auf die Straße zu steigen
const SLABS := [
	# Löbtauer Straße, nordöstliche Ecke: Der Fluss läuft schräg unter der Brücke durch, das Raster fällt deshalb schon neben dem Deckende
	# zur Sohle ab. Der Gehweg reicht hier bis hinter die Ufermauer
	["408_5654", "DESNATPU10001ukh", [
		["top_walk", [[[-1688.07, 6.48, 514.69], [-1686.95, 6.48, 513.28]], [[-1686.492, 6.48, 516.012], [-1685.37, 6.36, 514.6]]]],
		# Köpfe der Bordsteine, 16 cm breit, auf den Kanten aus KERBS
		["curb", [[[-1731.389, 6.485, 571.966], [-1731.514, 6.485, 571.866]], [[-1720.836, 6.485, 559.646], [-1720.962, 6.485, 559.547]],
			[[-1688.817, 6.485, 519.323], [-1688.943, 6.485, 519.224]], [[-1686.514, 6.485, 516.006], [-1686.64, 6.485, 515.907]]]],
		["curb", [[[-1721.312, 6.485, 579.971], [-1721.437, 6.485, 579.871]], [[-1711.589, 6.485, 566.992], [-1711.714, 6.485, 566.893]],
			[[-1679.57, 6.485, 526.669], [-1679.695, 6.485, 526.57]], [[-1676.979, 6.485, 524.066], [-1677.104, 6.485, 523.967]]]]]],
	["416_5656", "DESNATPU10001UEf", [
		["top", [[[5489.74, 4.65, -161.913], [5485.49, 4.66, -159.379]], [[5486.45, 4.65, -167.27], [5482.27, 4.66, -164.778]], [[5484.4, 4.65, -170.607], [5480.27, 4.66, -168.141]]]],
		["top_walk", [[[5491.55, 4.8, -158.96], [5487.26, 4.62, -156.403]], [[5489.74, 4.8, -161.913], [5485.49, 4.67, -159.379]]]],
		["top_walk", [[[5484.4, 4.8, -170.607], [5480.27, 4.67, -168.141]], [[5481.35, 4.8, -175.58], [5477.28, 4.62, -173.152]]]],
		# Bordstein bis dorthin, wo der Gehweg auf die Fahrbahn ausläuft, sonst steht zwischen beiden Platten ein offener Keil
		["curb", [[[5489.74, 4.8, -161.913], [5485.49, 4.67, -159.379]], [[5489.74, 4.6, -161.913], [5485.49, 4.6, -159.379]]]],
		["curb", [[[5484.4, 4.6, -170.607], [5480.27, 4.6, -168.141]], [[5484.4, 4.8, -170.607], [5480.27, 4.67, -168.141]]]]]],
	# Loschwitzer Ende: Der Boden liegt auf dem ersten Meter hinter dem Deck 5 bis 12 cm tiefer, am elbabwärts gelegenen Gehweg gut 20 cm
	["416_5656", "DESNATPU10001UEf", [
		["top", [[[5760.36, 4.35, -338.04], [5761.919, 4.362, -338.941]], [[5764.673, 4.35, -330.576], [5766.231, 4.362, -331.477]], [[5768.34, 4.35, -324.23], [5769.899, 4.362, -325.13]]]],
		["top_walk", [[[5759.795, 4.5, -339.018], [5762.024, 4.52, -340.157]], [[5760.36, 4.5, -338.04], [5762.525, 4.52, -339.291]]]],
		["top_walk", [[[5768.34, 4.5, -324.23], [5771.371, 4.44, -325.981]], [[5769.546, 4.5, -322.143], [5772.196, 4.36, -324.552]]]],
		["curb", [[[5760.36, 4.5, -338.04], [5762.525, 4.52, -339.291]], [[5760.36, 4.3, -338.04], [5762.525, 4.3, -339.291]]]],
		["curb", [[[5768.34, 4.3, -324.23], [5771.371, 4.3, -325.981]], [[5768.34, 4.5, -324.23], [5771.371, 4.44, -325.981]]]]]],
	# Loschwitzer Ende der Bohlenwege: Die Bohlen des Modells enden 6 cm über dem Gehweg und 20 cm über der Fahrbahn daneben
	["416_5656", "DESNATPU10001UEf", [
		["top_walk", [[[5723.226, 5.17, -299.494], [5724.6, 4.955, -300.314]], [[5723.801, 5.17, -298.532], [5725.174, 4.96, -299.352]], [[5723.929, 5.17, -298.317], [5725.303, 5.11, -299.138]], [[5724.826, 5.17, -296.815], [5726.2, 5.11, -297.635]]]],
		["top_walk", [[[5714.724, 5.17, -313.727], [5716.508, 5.11, -313.861]], [[5715.622, 5.17, -312.225], [5716.995, 5.11, -313.046]], [[5715.75, 5.17, -312.01], [5717.123, 4.96, -312.831]], [[5716.324, 5.17, -311.049], [5717.698, 4.955, -311.869]]]],
		["curb", [[[5723.226, 4.9, -299.494], [5724.6, 4.9, -300.314]], [[5723.226, 5.17, -299.494], [5724.6, 4.955, -300.314]]]],
		["curb", [[[5716.324, 5.17, -311.049], [5717.698, 4.955, -311.869]], [[5716.324, 4.9, -311.049], [5717.698, 4.9, -311.869]]]],
		["curb", [[[5714.724, 5.0, -313.727], [5716.508, 5.0, -313.861]], [[5714.724, 5.17, -313.727], [5716.508, 5.11, -313.861]]]]]],
	# Drei schmale Brücken: Zwischen Deck und Füllplatte ließ der Datenbau Keile von 25 bis 60 cm offen, dort sackte die Fahrspur bis
	# 1,4 m ab. Weg bei (-6184, -1035), Münzteichweg, Talstraße
	["404_5656", "DESNATPU10003Uc9", [["top", [[[-6183.3, 52.55, -1032.09], [-6183.95, 52.55, -1032.0]], [[-6184.22, 52.55, -1035.96], [-6185.0, 52.55, -1035.96]],
		[[-6185.12, 52.55, -1039.44], [-6186.0, 52.55, -1039.2]], [[-6185.517, 52.55, -1041.0], [-6186.0, 52.55, -1041.0]]]]]],
	["412_5652", "DESNATPU1000240a", [["top", [[[1392.98, 26.68, 3708.09], [1391.69, 26.68, 3707.93]], [[1392.68, 26.68, 3706.44], [1391.88, 26.68, 3706.35]],
		[[1392.97, 26.68, 3704.06], [1392.27, 26.68, 3703.98]]]]]],
	["402_5658", "DESNATPU10000yl0", [["top", [[[-8120.15, 46.42, -3311.9], [-8121.75, 46.42, -3311.9]], [[-8120.33, 46.42, -3313.21], [-8121.5, 46.42, -3313.13]], [[-8120.76, 46.42, -3316.19], [-8121.66, 46.42, -3316.12]]]],
		["top", [[[-8116.11, 46.42, -3314.14], [-8116.78, 46.42, -3314.09]], [[-8116.18, 46.42, -3315.14], [-8116.96, 46.42, -3315.08]]]]]],
]
## Bordkanten der Löbtauer Straße auf der Weißeritzbrücke: Kachel, Kennung des Decks, Ursprung, Achse, Bereich quer (Betrag), dann
## [längs von, quer, längs bis, quer]. Die Karte wechselt an beiden Brückenenden auf 2 m Länge die Straßenbreite um 60 cm, im Bild war die
## Gehwegkante dadurch wellig. Im Luftbild von 2025 läuft sie gerade durch, der Übergang liegt jetzt auf dem Vorfeld
const KERBS := [["408_5654", "DESNATPU10001ukh", Vector2(-1701, 544), Vector2(0.622, -0.783), 5.4, 6.7,
	[[-40.8, -6.40, -24.59, -5.80], [26.9, -5.81, 30.93, -6.07], [-40.8, 6.31, -24.59, 5.85], [26.9, 5.84, 30.55, 6.25]]]]
## Kammerwand unter dieser Platte: Linie x, z, Dicke, Oberkante, Unterkante. Sie schließt den Raum hinter den Trägerenden
const BACK_WALLS := {"416_5656": [[[5489.85, -158.7], [5481.66, -172.44]], 1.1, 4.55, 2.3]}

## Stützmauern, die der Karte fehlen: x, z je Kachel. Rampenkopf in Blasewitz beiderseits des Widerlagers
const BED_WALLS := {
	"416_5656": [[[5479.1, -152.5], [5485.1, -155.5], [5491.0, -158.2]], [[5481.3, -173.3], [5477.7, -175.5], [5473.6, -178.3], [5468.0, -186.4]]],
}


## Geländer nach Fotos. Der Kartenbau gab nach einer Typregel jeder Bogenbrücke eine massive Sandsteinbrüstung, in Wirklichkeit steht auf
## fast allen ein Stahlgeländer (Belege in docs/bruecken_stadt.md, Abschnitt „Brüstungen aus der Typregel“).
## [Kachel, x, z, Umkreis, Farbe des Stahls oder "" (Mauer bleibt), Lage der Mauern x, z, x, z, wenn das Luftbild abweicht]
const RAIL_STYLE := [
	["408_5656", -2850.0, -995.0, 24.0, BridgeParts.TUBES[0], []],         # EÜ Flügelweg, Strecke 6248
	["412_5658", 1299.0, -2360.0, 22.0, "#3c4044", []],                    # EÜ Bischofsplatz
	["412_5658", 1229.0, -2236.0, 46.0, BridgeParts.TUBES[1], []],         # EÜ Eschenstraße, drei Bauwerke
	["412_5658", 1498.0, -2660.0, 26.0, BridgeParts.TUBES[2], []],         # EÜ Tannenstraße
	["416_5656", 5772.0, -1414.0, 34.0, "#5d6b62", []],                    # Mordgrundbrücke
	["418_5660", 7936.0, -4777.0, 16.0, "#34373a", []],                    # Große Hengstbrücke
	["418_5668", 8191.0, -12320.0, 14.0, "", [[8183.9, -12326.1, 8193.0, -12324.8], [8183.6, -12316.0, 8192.5, -12314.3]]],      # Lausaer Straße
	["418_5668", 7960.0, -12401.0, 28.0, "", []],                          # Untere Röderbrücke
]
## Bogenbrücken, von denen die Karte nur eine schwebende Platte kennt: Grundriss nach dem Luftbild, Bogen nach dem Foto geschätzt.
## at und dir legen die Achse fest, plan = [Lage längs, linker Rand, rechter Rand, Höhe des Wegs], wall = Anfang und Ende der Mauern,
## arch = [Mitte, halbe Spannweite, Kämpfer, Scheitel], foot = Unterkante im Boden. Belag: roads.gd, PATH_DECK
const VAULTS := {
	"DESNATPU10003eof": {"tile": "416_5660", "at": Vector2(6833.98, -5076.18), "dir": Vector2(0.9332, -0.3593),       # Kuhschwanzbrücke
		"plan": [[3.2, -1.20, 4.60, 92.24], [4.6, -1.25, 4.45, 92.27], [9.2, -0.60, 4.10, 92.50], [13.6, -0.10, 4.60, 92.30], [17.4, 0.0, 5.10, 92.24]],
		"wall": [4.4, 13.8], "arch": [9.5, 2.2, 89.3, 91.65], "foot": 88.7},
	"DESNATPU10003zJV": {"tile": "422_5666", "at": Vector2(11362.78, -10068.56), "dir": Vector2(0.6293, -0.7772),      # Brücke zur Grundmühle
		"plan": [[4.0, -0.30, 3.80, 97.28], [9.4, -0.30, 3.80, 97.55], [14.6, -0.30, 3.90, 97.28]],
		"wall": [4.2, 14.4], "arch": [9.4, 3.1, 94.7, 97.10], "foot": 94.2},
}


static func _vault(city: Dictionary, bm: Dictionary, v: Dictionary) -> void:
	var plan: Array = v["plan"]
	var along := Vector3((v["dir"] as Vector2).x, 0.0, (v["dir"] as Vector2).y)
	var across := Vector3(-along.z, 0.0, along.x)
	var org := Vector3((v["at"] as Vector2).x, 0.0, (v["at"] as Vector2).y)
	var mid: float = v["arch"][0]
	var half: float = v["arch"][1]
	var at := func(s: float, k: int) -> float:                 # Wert k des Grundrisses an der Stelle s, ohne Knicke
		var i := 0
		while i < plan.size() - 2 and s > float(plan[i + 1][0]):
			i += 1
		var p: Array = plan[maxi(i - 1, 0)]
		var a: Array = plan[i]
		var b: Array = plan[i + 1]
		var q: Array = plan[mini(i + 2, plan.size() - 1)]
		var L := float(b[0]) - float(a[0])
		return cubic_interpolate_in_time(a[k], b[k], p[k], q[k], (s - float(a[0])) / L, L, float(p[0]) - float(a[0]), float(q[0]) - float(a[0]))
	var stops: Array = []
	for i in 11:
		stops.append(lerpf(plan[0][0], mid - half, i / 10.0))
	for i in range(1, 20):
		stops.append(mid - half * cos(PI * i / 20.0))
	for i in 11:
		stops.append(lerpf(mid + half, plan[-1][0], i / 10.0))
	var top: Array = []
	var side: Array = []
	var quad := func(into: Array, p: Array, n: Vector3) -> void:
		if (p[1] - p[0]).cross(p[2] - p[0]).dot(n) > 0.0:      # Umlaufsinn der Kartendaten
			p = [p[3], p[2], p[1], p[0]]
		for k: int in [0, 1, 2, 0, 2, 3]:
			into.append_array([p[k].x, p[k].y, p[k].z])
	for i in stops.size() - 1:
		var s := [stops[i], stops[i + 1]]
		var rim := [[], []]                                     # je Rand zwei Punkte in Weghöhe
		var low := []
		var open: bool = s[0] > mid - half - 0.001 and s[1] < mid + half + 0.001
		for x: float in s:
			for e in 2:
				rim[e].append(org + along * x + across * at.call(x, 1 + e) + Vector3.UP * at.call(x, 3))
			var u := clampf((x - mid) / half, -1.0, 1.0)
			low.append(lerpf(v["arch"][2], v["arch"][3], sqrt(1.0 - u * u)) if open else float(v["foot"]))
		quad.call(top, [rim[0][0], rim[0][1], rim[1][1], rim[1][0]], Vector3.UP)
		var down := func(p: Vector3, y: float) -> Vector3: return Vector3(p.x, y, p.z)
		# Unter der Mauer endet die Stirn knapp über deren Fuß, sonst lägen zwei Flächen aufeinander
		var cut: float = 0.42 if s[0] > float(v["wall"][0]) and s[1] < float(v["wall"][1]) else 0.0
		for e in 2:
			var a: Vector3 = rim[e][0]
			var b: Vector3 = rim[e][1]
			quad.call(side, [down.call(a, low[0]), down.call(b, low[1]), b - Vector3.UP * cut, a - Vector3.UP * cut], across * (e * 2 - 1))
		if open:
			quad.call(side, [down.call(rim[0][0], low[0]), down.call(rim[0][1], low[1]), down.call(rim[1][1], low[1]), down.call(rim[1][0], low[0])],
				along * signf(mid - (s[0] + s[1]) * 0.5) * (absf(low[1] - low[0]) + 0.001) - Vector3.UP * (s[1] - s[0]))
		for e: Array in [[0, 0, -1.0], [stops.size() - 2, 1, 1.0]]:                     # Stirnflächen an den Wegenden
			if i == e[0]:
				var a: Vector3 = rim[0][e[1]]
				var b: Vector3 = rim[1][e[1]]
				quad.call(side, [down.call(a, v["foot"]), down.call(b, v["foot"]), b, a], along * float(e[2]))
	# Pfeilerflächen unter den Kämpfern
	for d: float in [-1.0, 1.0]:
		var x := mid + half * d
		var a: Vector3 = org + along * x + across * at.call(x, 1)
		var b: Vector3 = org + along * x + across * at.call(x, 2)
		quad.call(side, [a + Vector3.UP * float(v["foot"]), b + Vector3.UP * float(v["foot"]), b + Vector3.UP * float(v["arch"][2]), a + Vector3.UP * float(v["arch"][2])], along * -d)
	for k: String in ["bot", "top_conc", "top_walk", "curb"]:
		bm[k] = []
	bm["top"] = top
	bm["side"] = side
	var c := org + along * mid + across * 2.0
	var rails: Array = (city.get("bridge_rails", []) as Array).filter(func(r: Array) -> bool:
		return Vector2((float(r[0]) + float(r[2])) * 0.5 - c.x, (float(r[1]) + float(r[3])) * 0.5 - c.z).length() > 14.0)
	var n := ceili(float(v["wall"][1]) - float(v["wall"][0]))
	for e in 2:
		for i in n:
			var p: Array = []
			for k in 2:
				var x := lerpf(v["wall"][0], v["wall"][1], float(i + k) / n)
				p.append(org + along * x + across * (float(at.call(x, 1 + e)) + 0.2 - 0.4 * e) + Vector3.UP * at.call(x, 3))
			rails.append([p[0].x, p[0].z, p[1].x, p[1].z, p[0].y, "stone", "#8a8a86", 1.0, p[1].y])
	city["bridge_rails"] = rails


static func _rail_style(city: Dictionary, key: String) -> void:
	for e: Array in RAIL_STYLE:
		if e[0] != key:
			continue
		var at := Vector2(e[1], e[2])
		var mine: Array = []
		var rest: Array = []
		var axis := Vector2.ZERO                               # Hauptrichtung, doppelter Winkel: Hin- und Rückrichtung zählen gleich
		for r: Array in city.get("bridge_rails", []):
			var a := Vector2(r[0], r[1])
			var b := Vector2(r[2], r[3])
			if String(r[5]) != "stone" or ((a + b) * 0.5).distance_to(at) > float(e[3]):
				rest.append(r)
				continue
			mine.append(r)
			axis += Vector2.from_angle((b - a).angle() * 2.0) * a.distance_to(b)
		if mine.is_empty():
			continue
		for r: Array in mine:
			# Stücke quer zur Brücke stammen aus Versprüngen der Platte, sie standen auf dem Gleis oder ragten in die Fahrbahn
			if Vector2.from_angle(Vector2(float(r[2]) - float(r[0]), float(r[3]) - float(r[1])).angle() * 2.0).dot(axis) < 0.0:
				continue
			if e[4] != "":
				r[5] = "steel"
				r[6] = e[4]
			if (e[5] as Array).is_empty():
				rest.append(r)
		for w: Array in e[5]:
			rest.append([w[0], w[1], w[2], w[3], mine[0][4]] + (mine[0] as Array).slice(5))
		city["bridge_rails"] = rest
	for bm: Dictionary in city.get("bridge_meshes", []):
		var v: Dictionary = VAULTS.get(String(bm.get("id", "")), {})
		if not v.is_empty() and v["tile"] == key:
			_vault(city, bm, v)


## Brücke an der Weißeritzmündung (Fotos von 2005 und 2020, Luftbild vom 7. März 2025): Betonbogen mit rotem Stahlgeländer. Der
## Kartenbau hielt sie nach einer Typregel für eine Sandsteinbrücke und gab ihr eine massive Brüstung
const MOUTH := "DESNATPU10005yxB"
const MOUTH_AT := Rect2(-3016, -1451, 27, 22)          # nur Geländerstücke dieser Brücke
const MOUTH_RAIL := ["steel", "#a8354c", 1.1]
## Am Ostende hörte das Geländer der Karte zwei Meter vor Ufermauer und Böschung auf
const MOUTH_MORE := [[-2991.16, -1443.53, -2989.20, -1444.77, -5.1], [-2991.8, -1449.26, -2990.36, -1450.17, -5.1]]


static func _mouth(city: Dictionary, key: String) -> void:
	if key != "406_5656" and key != "408_5656":
		return
	for r: Array in city.get("bridge_rails", []):
		if String(r[5]) == "stone" and MOUTH_AT.has_point(Vector2(r[0], r[1])) and MOUTH_AT.has_point(Vector2(r[2], r[3])):
			for k in 3:
				r[5 + k] = MOUTH_RAIL[k]
	if key == "408_5656":
		for m: Array in MOUTH_MORE:
			(city["bridge_rails"] as Array).append(m + MOUTH_RAIL)
	# Die Platte steht nur in den Daten der westlichen Kachel. In der östlichen bliebe der Eintrag ohne Wirkung, die Änderung würde dort aber
	# das zwischengespeicherte Mauerwerk aller Brücken ungültig machen
	if key == "406_5656" and city.has("bridge_arches"):
		(city["bridge_arches"].get("lod2", []) as Array).erase(MOUTH)


static func prepare(tile: Tile) -> void:
	## Vor dem Bau der Kachel, aufgerufen aus ElbBridges.attach. Ändert nur die gelesenen Daten im Speicher
	var city: Dictionary = tile.city
	if BEDS.has(tile.key):
		city["height_caps"] = (city.get("height_caps", []) as Array) + (BEDS[tile.key] as Array)
	if BED_WALLS.has(tile.key) and city.has("barriers"):
		for w: Array in BED_WALLS[tile.key]:
			(city["barriers"] as Array).append({"kind": "retaining_wall", "h": null, "pts": w.duplicate(true), "mat": "", "bridge": false})
	if BACK_WALLS.has(tile.key) and city.has("barriers"):
		var bw: Array = BACK_WALLS[tile.key]
		(city["barriers"] as Array).append({"kind": "retaining_wall", "h": null, "pts": (bw[0] as Array).duplicate(true), "mat": "", "bridge": false,
			"thick": bw[1], "top": bw[2], "bot": bw[3]})
	for kb: Array in KERBS:
		if kb[0] == tile.key:
			_kerbs(city, kb)
	for sl: Array in SLABS:
		if sl[0] == tile.key:
			_slab(city, sl)
	RailDam.prepare(city, tile.key)
	RailDecks.prepare(city, tile.key)
	Hegereiter.prepare(city, tile.key)
	_mouth(city, tile.key)
	_rail_style(city, tile.key)
	StreamWalls.prepare(city, Rect2(Tile.center_of(tile.e_km, tile.n_km) - Vector2(1000, 1000), Vector2(2000, 2000)))
	Brook.prepare(city, tile.key)
	BridgeEnds.prepare(city, tile.key)
	var lamps: Array = city.get("lamps", [])
	for z: Array in LAMP_ZONES:
		if _here(z, tile.key):
			var ax := Vector2(z[4], z[5]).normalized()
			lamps = lamps.filter(func(p: Array) -> bool:
				var d := Vector2(float(p[0]) - float(z[2]), float(p[1]) - float(z[3]))
				var s := d.dot(ax)
				var t := d.dot(Vector2(-ax.y, ax.x))
				return s < float(z[6]) or s > float(z[7]) or t < float(z[8]) or t > float(z[9]))
	for z: Array in LAMP_SPOTS:
		if _here(z, tile.key):
			var spots: Array = z[2]
			lamps = lamps.filter(func(p: Array) -> bool:
				for q: Array in spots:
					if Vector2(float(p[0]) - float(q[0]), float(p[1]) - float(q[1])).length() < 1.0:
						return false
				return true)
			for r: Dictionary in city.get("roads", []):
				if ROAD_Y.has(int(r["id"])):
					for p: Array in r["pts"]:
						p[2] = minf(float(p[2]), ROAD_Y[int(r["id"])])
	if city.has("lamps"):
		city["lamps"] = lamps
	for on: Array in DECK_ROADS.get(tile.key, []):
		if not ResourceLoader.exists("res://assets/models/bruecken/%s.glb" % on[0]):
			continue
		for r: Dictionary in city.get("roads", []):
			if on.has(int(r["id"])):
				r["bridge"] = true
		for e: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):
			if on.has(int(e.get("wid", 0))):
				e["bridge"] = true
	if tile.key == "408_5654":
		_cones(city)
		city["bridges"] = (city.get("bridges", []) as Array).filter(func(b: Dictionary) -> bool: return int(b["id"]) != STUB)
		for r: Dictionary in city.get("roads", []):
			if int(r["id"]) == STUB:
				r["bridge"] = false
	for e: Dictionary in LIST:
		if e["tile"] == tile.key:
			Blocks.add(tile, e)


static func _kerbs(city: Dictionary, kb: Array) -> void:
	## Eckpunkte von Fahrbahn, Gehweg und Bordstein auf die Bordkanten aus KERBS schieben
	var org: Vector2 = kb[2]
	var ax: Vector2 = kb[3]
	var side := Vector2(-ax.y, ax.x)
	for m: Dictionary in city.get("bridge_meshes", []):
		if String(m.get("id", "")) != String(kb[1]):
			continue
		for key: String in ["top", "top_walk", "curb"]:
			var flat: Array = (m.get(key, []) as Array).duplicate()
			for i in range(0, flat.size() - 2, 3):
				var d := Vector2(float(flat[i]), float(flat[i + 2])) - org
				var s := d.dot(ax)
				var t := d.dot(side)
				if absf(t) < float(kb[4]) or absf(t) > float(kb[5]):
					continue
				for r: Array in kb[6]:
					if signf(t) == signf(float(r[1])) and s > float(r[0]) and s < float(r[2]):
						var q := org + ax * s + side * lerpf(float(r[1]), float(r[3]), (s - float(r[0])) / (float(r[2]) - float(r[0])))
						flat[i] = q.x
						flat[i + 2] = q.y
			m[key] = flat


static func _slab(city: Dictionary, sl: Array) -> void:
	## Platte an das Deck der Kartendaten anhängen: gleicher Belag, gleiche Kollision, gleicher Umlauf (von oben im Uhrzeigersinn)
	for m: Dictionary in city.get("bridge_meshes", []):
		if String(m.get("id", "")) != String(sl[1]):
			continue
		for part: Array in sl[2]:
			var flat: Array = (m.get(part[0], []) as Array).duplicate()
			var row: Array = part[1]
			for i in row.size() - 1:
				for p: Array in [row[i + 1][0], row[i][0], row[i][1], row[i + 1][0], row[i][1], row[i + 1][1]]:
					flat.append_array(p)
			m[part[0]] = flat


static func _cones(city: Dictionary) -> void:
	## Der Kartenbau stellt Leitkegel um jede Baufläche der Karte. Bei der Nossener Brücke umlaufen sie das ganze Bauwerk, auch
	## Böschungen und Gleise; die Absperrung bringt das Modell mit. Nur auf der gesperrten Fahrbahn östlich davon bleiben sie
	var life: Dictionary = city.get("life", {})
	var ax := Vector2(0.594, 0.804)
	var last := Vector2.INF
	var keep: Array = []
	for f: Array in life.get("furniture", []):
		if String(f[0]) == "traffic_cone":
			var p := Vector2(float(f[1]), float(f[2]))
			var s := (p - Vector2(-1185.0, 1327.0)).dot(ax)
			var q := (p - Vector2(-1185.0, 1327.0)).dot(Vector2(-ax.y, ax.x))
			# nur die Reihe zum Verkehr hin, alle 5 m ein Kegel; die zweite Reihe am Gehweg entfällt
			if s < 118.0 or q < -14.6 - (s - 118.0) * 0.175 or p.distance_to(last) < 4.5:
				continue
			last = p
		keep.append(f)
	life["furniture"] = keep


static func _here(z: Array, key: String) -> bool:
	return z[0] == key and ResourceLoader.exists("res://assets/models/bruecken/%s.glb" % z[1])


static func asphalt(tint: Color) -> Material:
	## Deckbelag mit der Textur der Straßen, der bei Regen nass wird
	var key := "bruecke_asphalt|%.2f|%.2f|%.2f" % [tint.r, tint.g, tint.b]
	var got := TexLib.get_shared(key)
	if got != null:
		return got
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/bridge_asphalt.gdshader")
	m.set_shader_parameter("albedo_tex", TexLib.texture("asphalt_worn", "albedo"))
	m.set_shader_parameter("normal_tex", TexLib.texture("asphalt_worn", "normal"))
	m.set_shader_parameter("rough_tex", TexLib.texture("asphalt_worn", "rough"))
	var lin := tint.srgb_to_linear()                     # wie die Farbe eines StandardMaterial3D
	m.set_shader_parameter("tint", Vector3(lin.r, lin.g, lin.b))
	m.set_shader_parameter("tile", TexLib.tile_size("asphalt_worn"))
	return TexLib.shared_material(key, m)


static func make(name: String, _e: Dictionary) -> Material:
	## Stoffe, die ElbBridges._make nicht kennt; null = unbekannt
	match name:
		"rahmen":
			# Straßenrahmen: heller, fleckiger Schutzanstrich auf Schaltafeln (Fotos 2020 bis 2022)
			var r := _concrete(0, Color("#c3c1b2"), 0.72)
			r.set_shader_parameter("panel", Vector2(2.5, 0.5))
			return r
		"rahmen_brett":
			return _concrete(5, Color("#bdbbab"), 0.55)
		"anstrich":
			var a := _concrete(1, Color("#dcdcd2"), 0.45)
			a.set_shader_parameter("joint_len", 9000.0)
			return a
		"beton_balken":
			return _concrete(5, Color("#a29b8d"), 0.75)
		"beton_stuetze":
			return _concrete(0, Color("#aaa595"), 0.8)
		"bossen":
			# graubrauner Elbsandstein der Dammmauern, dieselben Schichthöhen wie an der Autobahnbrücke
			var b := ShaderMaterial.new()
			b.shader = load("res://shaders/eb_bossage.gdshader")
			for t: String in ["albedo", "normal", "rough"]:
				b.set_shader_parameter("face_" + t, TexLib.texture("stone_face", t))
			b.set_shader_parameter("tile_m", TexLib.tile_size("stone_face"))
			b.set_shader_parameter("stone_col", Vector3(0.232, 0.186, 0.130))
			b.set_shader_parameter("warm_col", Vector3(0.285, 0.216, 0.138))
			b.set_shader_parameter("grey_col", Vector3(0.150, 0.132, 0.108))
			b.set_shader_parameter("mortar_col", Vector3(0.265, 0.238, 0.196))
			return b
		"quader":
			var q := _concrete(1, Color("#968a74"), 0.85)
			q.set_shader_parameter("joint_len", 9000.0)
			return q
		"stufe":
			var s := _concrete(1, Color("#a29b8c"), 0.8)
			s.set_shader_parameter("joint_len", 1.0)
			return s
		"gehweg_asphalt":
			return asphalt(Color(1.05, 1.05, 1.05))
		"asphalt_alt":
			# seit Jahrzehnten ausgeblichen, auf den Fotos heller als die erneuerten Stücke. Rückwurf 0,097, die Straße davor hat 0,079
			return asphalt(Color(1.2, 1.2, 1.2))
		"radweg":
			# rot eingefärbter Asphalt, verwittert: Rückwurf rund 0,08. Auf asphalt_new blieb er unter 0,03 und wirkte schwarz
			return asphalt(Color(1.47, 1.02, 0.91))
		"gruen":
			# Mittelstreifen: gedeckter als die Rasentextur, die neben dem Boden aus dem Luftbild giftgrün wirkte
			var gr := TexLib.tri_material("grass_wild", 1.0).duplicate() as StandardMaterial3D
			gr.albedo_color = Color(0.72, 0.76, 0.85)
			return gr
		"schutzdach_hell":
			return _steel(Color("#d9dcda"), 0.0, 0.42, 0.55)
		"tuer":
			return _steel(Color("#6fa3c4"), 0.0, 0.45, 0.5)
		"warnlicht_rot", "warnlicht_gelb":
			# Warnleuchten der Sperrung: brennen Tag und Nacht, nachts gedimmt, sonst überstrahlen sie die Schranke
			var wl := ShaderMaterial.new()
			wl.shader = load("res://shaders/bridge_warn.gdshader")
			wl.set_shader_parameter("lamp", Color(1.0, 0.045, 0.02) if name == "warnlicht_rot" else Color(1.0, 0.52, 0.05))
			return wl
		"rahmenstahl":
			return _steel(Color("#8a7340"), 0.1, 0.7, 0.9)
		"kappe_hell":
			return _concrete(1, Color("#b1ab9e"), 0.6)
		"beton_platte":
			return _concrete(0, Color("#968f82"), 0.75)
		"flussmauer":
			var fm := _concrete(0, Color("#978a78"), 0.95)
			fm.set_shader_parameter("panel", Vector2(3.0, 1.5))
			return fm
		"verblender":
			# glatter, heller Sandstein in Platten vor den Pfeilern der Hochstraße, kaum verwittert (Fotos 2016 bis 2024)
			var v := RenderUtil.kopie(BridgeMasonry.material())
			v.set_shader_parameter("fresh_col", Vector3(0.400, 0.352, 0.272))
			v.set_shader_parameter("aged_col", Vector3(0.300, 0.262, 0.203))
			v.set_shader_parameter("fresh_part", 0.30)
			v.set_shader_parameter("age", 0.16)
			return v
		"farbflaeche", "farbflaeche_1":
			# übermalte Stellen auf den Stützwänden der Rampen, ohne Motive und Schrift (make_farbflaechen.py). Zwei Lagen
			var ff := ShaderMaterial.new()
			ff.shader = load("res://shaders/eb_graffiti.gdshader")
			ff.set_shader_parameter("paint", load("res://assets/textures/bruecken/loebtau_farbe.png"))
			ff.set_shader_parameter("stones", 0.0)
			ff.set_shader_parameter("wear", 0.45)
			ff.render_priority = -3 if name.ends_with("_1") else -4
			return ff
		"rippen":
			# Ansicht der Kappe: schmale Bretter, senkrecht geschalt (Koordinaten im Modell gedreht), vom Tropfwasser dunkel
			return _concrete(5, Color("#9a9285"), 0.9)
		"wandblock":
			var wb := _concrete(1, Color("#aaa294"), 0.7)
			wb.set_shader_parameter("joint_len", 9000.0)
			return wb
		"wandpfosten_hell":
			return _steel(Color("#c3c8c7"), 0.35, 0.42, 0.3)
		"sockelblech":
			return _steel(Color("#dadddb"), 0.0, 0.42, 0.4)
		"tuer_grau":
			return _steel(Color("#8f9698"), 0.0, 0.5, 0.6)
		"dunkel":
			var d := StandardMaterial3D.new()
			d.albedo_color = Color(0.10, 0.095, 0.088)
			d.roughness = 0.95
			return d
	return null


static func _concrete(mode: int, c: Color, age: float) -> ShaderMaterial:
	return ElbBridges._concrete(mode, c, age)


static func _steel(c: Color, metal: float, rough: float, age: float) -> ShaderMaterial:
	return ElbBridges._steel(c, metal, rough, age)
