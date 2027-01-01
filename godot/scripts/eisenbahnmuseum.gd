extends "res://scripts/bahnhof.gd"
## Eisenbahnmuseum im ehemaligen Bahnbetriebswerk Dresden-Altstadt unter der Nossener Brücke: Ringlokschuppen, Drehscheibe zum Bedienen,
## vier Dampflokomotiven, auf deren Führerstand man steigen kann, Tafeln mit Texten. Modelle aus tools/blender/bahn (em_*.py, lok_*.py).
## Winkel wie dort: von Osten nach Süden, vom Hof aus gesehen steht Stand 1 links.

const GID := "DESNATPU1000Bw1Y"
const ORT := Vector2(-1321.6, 1229.5)      # Mitte der Drehscheibe
const HOF := 8.10
const SOK := 8.12
const GRUBE := 6.92                         # Boden der Grube am Rand

const BAUTEN := [
	{"file": "../bahn/em_anlage.glb", "x": -1321.6, "y": 0.0, "z": 1229.5, "yaw": 0.0, "name": "Eisenbahnmuseum", "gruppe": "Eisenbahnmuseum", "gids": [GID], "fern": {},
		"gegen": [Vector4(45.0, 40.0, 60.0, 60.0), Vector4(10.0, 9.0, 10.0, 12.0)]},
	{"file": "../bahn/lok_62.glb", "x": -1311.37, "y": SOK, "z": 1267.93, "yaw": 104.9, "name": "Lok62015", "gruppe": "Eisenbahnmuseum", "gids": [], "fern": {}},
	{"file": "../bahn/lok_19.glb", "x": -1324.12, "y": SOK, "z": 1271.94, "yaw": 86.6, "name": "Lok19017", "gruppe": "Eisenbahnmuseum", "gids": [], "fern": {}},
	{"file": "../bahn/lok_03.glb", "x": -1330.57, "y": SOK, "z": 1271.71, "yaw": 78.0, "name": "Lok03001", "gruppe": "Eisenbahnmuseum", "gids": [], "fern": {}},
]

# Das Hallenlicht reicht von der Torseite nach Süden, der Hof davor bekommt nur Himmel und Sonne
const RAUM := Vector4(-1321.6, 1291.0, 1.0, 0.0)
const Z := {"halle": RAUM}
const M_HALLE := {
	"EmKalk": [Color(0.335, 0.310, 0.262), 0.90, 0.0, 0.9, 0, Z],
	"EmDecke": [Color(0.150, 0.122, 0.092), 0.90, 0.0, 0.6, 1, {"platte": Vector2(6.0, 0.16), "fuge": 0.008, "wechsel": 0.14, "halle": RAUM}],
	"EmBoden": [Color(0.098, 0.093, 0.085), 0.70, 0.0, 1.0, 10, {"platte": Vector2(3.0, 3.0), "fuge": 0.010, "wechsel": 0.10, "versatz": 0.0, "halle": RAUM}],
	"EmBeton": [Color(0.205, 0.195, 0.174), 0.88, 0.0, 0.9, 10, {"platte": Vector2(2.6, 1.3), "fuge": 0.006, "wechsel": 0.08, "versatz": 0.0, "halle": RAUM}],
	"EmQuader": [Color(0.285, 0.245, 0.185), 0.90, 0.0, 1.0, 5, {"platte": Vector2(0.90, 0.42), "halle": RAUM}],
	"EmZiegel": [Color(0.265, 0.105, 0.064), 0.86, 0.0, 0.6, 11, {"platte": Vector2(0.250, 0.165), "fuge": 0.005, "wechsel": 0.12, "farbe2": Vector3(0.185, 0.072, 0.047), "farbe3": Vector3(0.330, 0.150, 0.092), "halle": RAUM}],
	"EmStahl": [Color(0.036, 0.038, 0.041), 0.50, 0.0, 0.4, 0, Z],
	"EmTor": [Color(0.030, 0.032, 0.033), 0.55, 0.0, 0.6, 0, Z],
	"EmBlech": [Color(0.170, 0.190, 0.185), 0.55, 0.0, 0.7, 0, Z],
	"EmGrau": [Color(0.360, 0.365, 0.350), 0.60, 0.0, 0.9, 0, {}],
	"EmGelaender": [Color(0.540, 0.545, 0.530), 0.50, 0.0, 0.5, 0, {}],
	"EmSchiene": [Color(0.210, 0.175, 0.150), 0.35, 0.6, 0.5, 0, Z],
	"EmNut": [Color(0.022, 0.020, 0.018), 0.95, 0.0, 0.2, 0, Z],
	"EmBohle": [Color(0.135, 0.100, 0.070), 0.85, 0.0, 0.7, 8, {"farbe2": Vector3(0.075, 0.055, 0.040), "halle": RAUM}],
	"EmSchotter": [Color(0.46, 0.41, 0.36), 0.95, 0.0, 0.8, 2, {}],
	"EmRot": [Color(0.360, 0.030, 0.020), 0.45, 0.0, 0.3, 0, Z],
	"EmBlau": [Color(0.030, 0.105, 0.300), 0.50, 0.0, 0.5, 0, {}],
	"EmKranz": [Color(0.520, 0.510, 0.470), 0.85, 0.0, 0.7, 0, {}],
	"EmNummer": [Color(0.560, 0.550, 0.500), 0.60, 0.0, 0.2, 0, {}],
	"EmBretter": [Color(0.175, 0.115, 0.075), 0.85, 0.0, 0.7, 8, {"farbe2": Vector3(0.100, 0.066, 0.045)}],
	"EmRahmen": [Color(0.190, 0.060, 0.040), 0.65, 0.0, 0.5, 0, {}],
	"EmInnen": [Color(0.400, 0.380, 0.290), 0.75, 0.0, 0.4, 0, {}],
	"EmSignal": [Color(0.620, 0.620, 0.590), 0.50, 0.0, 0.2, 0, {}],
	"LokSchwarz": [Color(0.0165, 0.0165, 0.0175), 0.34, 0.0, 0.25, 0, Z],
	"LokRot": [Color(0.360, 0.026, 0.017), 0.40, 0.0, 0.35, 0, Z],
	"LokStahl": [Color(0.215, 0.215, 0.210), 0.36, 0.60, 0.30, 0, Z],
	"LokMessing": [Color(0.620, 0.420, 0.140), 0.30, 0.85, 0.15, 0, Z],
	"LokKupfer": [Color(0.600, 0.260, 0.140), 0.34, 0.85, 0.20, 0, Z],
	"LokWeiss": [Color(0.500, 0.500, 0.465), 0.40, 0.0, 0.10, 0, Z],
	"LokInnen": [Color(0.215, 0.275, 0.215), 0.50, 0.0, 0.30, 0, Z],
	"LokHolz": [Color(0.165, 0.105, 0.065), 0.70, 0.0, 0.40, 8, {"farbe2": Vector3(0.090, 0.056, 0.036), "halle": RAUM}],
	"LokKohle": [Color(0.0130, 0.0130, 0.0140), 0.42, 0.0, 0.20, 0, Z],
}
const DRAUSSEN := Vector4(-1321.6, 9000.0, 1.0, 0.0)      # Hallenzone weit weg: die Fläche wird nass und bekommt kein Hallenlicht
const LICHT := [0.22, 0.12, 0.30]          # Tageslicht unter dem Aufsatz, Lampen bei Tag und bei Nacht
const EINFACH := {
	"EmPappe": [Color(0.056, 0.055, 0.054), 0.92, 0.0],
	"EmGlas": [Color(0.120, 0.140, 0.140), 0.12, 0.0, {"deckt": 0.42}],
	"EmGlasHell": [Color(0.440, 0.480, 0.480), 0.30, 0.0, {"deckt": 0.80}],
	"LokGlas": [Color(0.050, 0.060, 0.060), 0.05, 0.0, {"deckt": 0.24}],
}
const M_LEUCHTEN := {
	"EmLampe": [Color(0.720, 0.710, 0.670), Color(1.0, 0.88, 0.68), 0.80, 4.5],
	"LokLampe": [Color(0.560, 0.560, 0.530), Color(1.0, 0.92, 0.76), 0.20, 1.0],
}
const DURCHSICHTIG := ["EmGlas", "EmGlasHell", "LokGlas"]

# Gleise, an denen die Bühne einrastet: [Winkel, Name]. Die gegenüberliegende Richtung zählt mit
const RASTEN := [[48.8, "Stand 1"], [57.2, "Stand 2"], [66.6, "Stand 3"], [75.1, "Stand 4"], [83.8, "Stand 5"], [93.4, "Stand 6"], [102.0, "Stand 7"], [110.6, "Stand 8 und Einfahrt"],
	[126.0, "Freigleis West"], [138.4, "Freigleis Südwest"], [15.8, "Freigleis Ost"], [30.7, "Freigleis Südost"]]
const TEMPO := 5.0                          # Grad je Sekunde, am Umfang ein Meter je Sekunde

# Lokomotiven: Länge, Ende des Führerhauses hinter dem vorderen Puffer, Höhe des Bodens, Texte
const LOKS := {
	"19 017": [22.632, 12.75, 2.05, "Schnellzuglokomotive, sächsische Gattung XX HV\nHartmann, Chemnitz 1922. Bauart 1'D1' h4v, vier Zylinder.\nTreibräder 1905 mm, Länge über Puffer 22,6 m,\nHöchstgeschwindigkeit 120 km/h.", "Schnellzuglok, Baujahr 1922"],
	"03 001": [23.905, 13.70, 2.15, "Einheitslokomotive für Schnellzüge\nBorsig, Berlin 1930. Bauart 2'C1' h2.\nTreibräder 2000 mm, Länge über Puffer 23,9 m.\nDie erste Maschine ihrer Baureihe.", "Schnellzuglok, Baujahr 1930"],
	"62 015": [17.140, 12.05, 2.10, "Tenderlokomotive für Personenzüge\nHenschel, Kassel 1929. Bauart 2'C2' h2t.\nTreibräder 1750 mm, Länge über Puffer 17,1 m,\nHöchstgeschwindigkeit 100 km/h.", "Tenderlok, Baujahr 1929"],
	"89 6009": [14.368, 6.75, 1.35, "Preußische T 3, eine Tenderlokomotive\nHumboldt, Köln 1902. Seit 1953 mit Schlepptender.\nTreibräder 1100 mm, Länge über Puffer 14,4 m,\nHöchstgeschwindigkeit 40 km/h.", "Preußische T 3 von 1902"],
}

var _buehne: Node3D
var _winkel := 110.6                        # Richtung der Bühne in Grad
var _v := 0.0
var _bedient := false
var _blick_davor := 0                 # Kamera zu Fuß vor dem Aufsteigen
var _standlampe: OmniLight3D
var _angebote: Array[StringName] = []


# --- Karte und Gelände --------------------------------------------------------------------------------------------

static func _punkt(r: float, w: float) -> Vector2:
	return ORT + Vector2.from_angle(deg_to_rad(w)) * r


static func umriss() -> Array:
	var r := []
	for i in 14:
		r.append(_punkt(60.5, lerpf(38.0, 119.0, i / 13.0)))
	for i in 19:
		r.append(_punkt(15.2, lerpf(124.0, 392.0, i / 18.0)))
	return r


static func bereich() -> Rect2:
	return Rect2(ORT + Vector2(-38.0, -20.0), Vector2(90.0, 86.0))


static func karte(city: Dictionary) -> void:
	Moderne.Altmarkt.karte(city, {"gid": GID, "gids": [GID], "umriss": umriss()})
	var bleibt := []
	for r: Dictionary in city.get("rails", []):
		var pts: Array = r["pts"]
		if String(r["kind"]) == "tram" or bool(r["bridge"]):
			bleibt.append(r)
			continue
		var innen := true                                # Gleise auf dem Hof und im Schuppen bringt das Modell mit, ebenso die Bühne
		var nah := INF
		for p: Array in pts:
			var d := Vector2(p[0], p[1]) - ORT
			var w := rad_to_deg(d.angle())
			var a := d.length()
			nah = minf(nah, a)
			if not (a < 12.2 or (a < 60.0 and w > 40.0 and w < 120.0)):
				innen = false
		if innen:
			continue
		if nah < 12.5 or (nah > 58.0 and nah < 59.5):    # an der Grube und an den Rücktoren auf Hofhöhe
			for p: Array in pts:
				var a := (Vector2(p[0], p[1]) - ORT).length()
				var b := absf(a - nah)
				p[2] = lerpf(SOK - SCHIENE, float(p[2]), smoothstep(6.0, 22.0, b))
		bleibt.append(r)
	city["rails"] = bleibt
	# Der Zaun der Karte schließt den Fußweg von der Treppe der Nossener Brücke zur Drehscheibe ab. Hier steht er offen
	for b: Dictionary in city.get("barriers", []):
		var pts: Array = b["pts"]
		if String(b["kind"]) == "fence" and pts.size() > 6 and Vector2(pts[0][0], pts[0][1]).distance_to(ORT + Vector2(13.0, -13.0)) < 2.5:
			b["pts"] = pts.slice(2)
	for k: String in ["trees", "props"]:                 # Kohlekran und Bansen
		city[k] = (city.get(k, []) as Array).filter(func(p: Array) -> bool: return not Rect2(ORT + Vector2(35.0, 13.0), Vector2(14.0, 14.0)).has_point(Vector2(p[0], p[1])))


static func ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	## Unter der Grube tief, unter Hof und Schuppen knapp unter dem Fußboden des Modells, ringsum sanfter Übergang
	var bb := bereich()
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var q := Vector2(ox + x, oz + z) - ORT
			var a := q.length()
			var g := rad_to_deg(q.angle())
			var i := z * w + x
			if a < 12.9:
				h[i] = 6.2
				continue
			var kreis := 1.0 - smoothstep(15.0, 19.0, a)
			var quer := maxf(maxf(36.5 - g, g - 123.5), 0.0) * PI / 180.0 * a      # Abstand vom Sektor des Schuppens in Metern
			var sektor := (1.0 - smoothstep(0.0, 4.0, quer)) * (1.0 - smoothstep(59.5, 65.0, a))
			var platz := Vector2(maxf(absf(q.x - 42.0) - 7.0, 0.0), maxf(absf(q.y - 20.0) - 6.0, 0.0)).length()
			h[i] = lerpf(h[i], 7.92, 1.0 - smoothstep(0.0, 3.5, platz))
			h[i] = lerpf(h[i], 7.66 if a < 15.0 else 7.72, maxf(kreis, sektor if a < 58.0 else 0.0))
			if a >= 58.0:
				h[i] = lerpf(h[i], 8.02, sektor)
	return h


## Hof, Grube, Bühne und Außenwände tragen dieselben Werkstoffe wie der Schuppen, nur ohne Hallenzone. Im Modell hängt ein A am Namen
## (bahnlib.py: aussen)
static func aussen(mats: Dictionary, hallen: Dictionary) -> void:
	for nm: String in M_HALLE:
		if (M_HALLE[nm][5] as Dictionary).has("halle"):
			var m := (mats[nm] as ShaderMaterial).duplicate() as ShaderMaterial
			m.set_shader_parameter("halle", DRAUSSEN)
			mats[nm + "A"] = m
			hallen[nm + "A"] = M_HALLE[nm]


# --- Einbau ---------------------------------------------------------------------------------------------------------

static func beleben(moderne: Node3D) -> void:
	var b := (load("res://scripts/eisenbahnmuseum.gd") as GDScript).new() as Node3D
	b.name = "EisenbahnmuseumLeben"
	b.call("_einrichten")
	moderne.add_child(b)


func _einrichten() -> void:
	mitte = ORT
	achse = Vector2.RIGHT
	grad = 0.0
	_drehscheibe()
	_schriften()
	_tafeln_stellen()
	_besucher()
	for w: float in [66.0, 80.0, 94.0, 108.0]:
		for r: float in [38.0, 50.0]:
			var p := _punkt(r, w)
			_lampe(Vector3(p.x, HOF + 5.2, p.y), 13.0)
	# Der Schuppen ist ein Ringstück: zwei Kästen längs der Stirnwände, zwei breite dazwischen
	for e: Array in [[43.2, 7.0, 14.0], [68.4, 0.0, 23.5], [91.1, 0.0, 23.5], [116.2, -7.0, 14.0]]:
		var w := deg_to_rad(float(e[0]))
		var m := ORT + Vector2.from_angle(w) * 43.0 + Vector2.from_angle(w + PI * 0.5) * float(e[1])
		_trocken(Vector3(m.x, HOF + 4.4, m.y), Vector3(31.2, 9.4, float(e[2])), -float(e[0]))


func _drehscheibe() -> void:
	## Bühne und die kleine 89 6009 darauf hängen an einem Knoten, der sich mit allen Kollisionen dreht
	var halter := Altstadt.new()
	halter.name = "Drehbuehne"
	halter.position = Vector3(ORT.x, SOK, ORT.y)
	halter._setzen({"file": Moderne.MODELLE + "../bahn/em_buehne.glb", "x": 0.0, "y": 0.0, "z": 0.0, "yaw": 0.0, "name": "Buehne"})
	halter._setzen({"file": Moderne.MODELLE + "../bahn/lok_89.glb", "x": -2.6, "y": 0.0, "z": 0.0, "yaw": 180.0, "name": "Lok896009"})
	halter.set_process(false)
	halter.rotation.y = -deg_to_rad(_winkel)
	add_child(halter)
	_buehne = halter


## Lage einer Lok: Bezugsknoten der Bühne oder Welt
func _lok(nr: String) -> Transform3D:
	if nr == "89 6009":
		return (_buehne.transform if not _buehne.is_inside_tree() else _buehne.global_transform) * Transform3D(Basis(Vector3.UP, PI), Vector3(-2.6, 0.0, 0.0))
	for e: Dictionary in BAUTEN:
		if String(e["name"]) == "Lok" + nr.replace(" ", ""):
			return Transform3D(Basis(Vector3.UP, deg_to_rad(float(e["yaw"]))), Vector3(float(e["x"]), float(e["y"]), float(e["z"])))
	return Transform3D.IDENTITY


func _schriften() -> void:
	var w := deg_to_rad(80.0)
	var aussen := Vector2.from_angle(w)
	var blick := Basis(Vector3.UP, atan2(-aussen.x, -aussen.y))
	var m := aussen * 32.75                    # frei vor den Rauchabzügen, die sonst einzelne Buchstaben verdecken
	var l := _text(Vector3(ORT.x + m.x, 18.30, ORT.y + m.y), blick, 0.74, 380.0, Color(0.72, 0.70, 0.64))
	l.text = "EISENBAHNMUSEUM"
	for i in 8:
		var r := Vector2.from_angle(deg_to_rad([48.1, 57.5, 66.55, 75.6, 84.55, 93.5, 102.5, 111.6][i]))
		var p := r * (28.3 * cos(deg_to_rad(4.5)) - 0.10)
		var n := _text(Vector3(ORT.x + p.x, 13.41, ORT.y + p.y), Basis(Vector3.UP, atan2(-r.x, -r.y)), 0.28, 45.0, Color(0.03, 0.03, 0.03))
		n.text = str(i + 1)
	# Nummernschilder der Loks: vorn auf der Rauchkammertür, seitlich am Führerhaus und am Tender
	for nr: String in LOKS:
		var d: Array = LOKS[nr]
		var klein := nr == "89 6009"
		var halb: float = d[0] * 0.5
		var x := _lok(nr)
		var farbe := Color(0.62, 0.60, 0.55) if klein else Color(0.70, 0.52, 0.22)
		var stirn: float = {"19 017": 1.79, "03 001": 1.59, "62 015": 1.59, "89 6009": 0.97}[nr]
		var orte := [[Vector3(halb - stirn + 0.03, 1.85 if klein else 2.66, 0.0), PI * 0.5, 0.13],
			[Vector3(halb - float(d[1]), 1.86 if klein else 2.62, 1.40 if klein else 1.505), 0.0, 0.15], [Vector3(halb - float(d[1]), 1.86 if klein else 2.62, -1.40 if klein else -1.505), PI, 0.15]]
		for o: Array in orte:
			var t := x * Transform3D(Basis(Vector3.UP, o[1]), o[0])
			var s := _text(t.origin, t.basis, o[2], 40.0, farbe)
			s.text = nr
			s.shaded = true
			if klein:                                    # fährt mit der Bühne
				remove_child(s)
				s.transform = _buehne.transform.affine_inverse() * t
				_buehne.add_child(s)


# --- Tafeln und Besucher ----------------------------------------------------------------------------------------------

func _tafeln_stellen() -> void:
	_tafel_text(_punkt(17.0, 262.0), 262.0 + 180.0, "Bahnbetriebswerk Dresden-Altstadt", "Gegründet 1872. Zeitweise waren hier bis zu 120 Dampflokomotiven zu Hause. Am 17. April 1945 wurde die Anlage bei einem Luftangriff zerstört. Das Heizhaus 1 mit seinen acht Ständen steht seit 1953. Der planmäßige Betrieb mit Dampf endete am 25. September 1977. Seit dem 18. Mai 2002 ist das Bahnbetriebswerk Eisenbahnmuseum, seit 2006 betreut es ein Verein.")
	_tafel_text(_punkt(15.6, 128.0), 128.0, "Drehscheibe", "Die Bühne ist 23 m lang. Auf ihr werden Lokomotiven gewendet und auf die acht Stände des Heizhauses und die Freigleise verteilt. Bedient wird sie aus dem Häuschen, das auf der Bühne mitfährt.")
	_tafel_text(_punkt(26.0, 122.5), 122.5, "Heizhaus 1", "Acht Stände, gebaut 1953. Über jedem Stand führt ein Rauchabzug durch das Dach, denn auch im Schuppen standen die Maschinen unter Dampf. Der Aufsatz in der Mitte bringt Licht und lüftet.")
	for e: Array in [["62 015", 75.1], ["19 017", 93.4], ["03 001", 102.0]]:
		var w: float = e[1]
		var seite := Vector2.from_angle(deg_to_rad(w + 90.0))
		_tafel_text(_punkt(34.5, w) + seite * 2.05, w - 90.0 + 180.0, e[0], LOKS[e[0]][3])
	_tafel_text(_punkt(15.6, 100.0 + 45.0), 145.0, "89 6009", LOKS["89 6009"][3])


func _tafel_text(p: Vector2, richtung: float, titel: String, text: String) -> void:
	## Pulttafel; richtung: wohin die Schrift blickt, Winkel wie überall in dieser Datei
	var r := Vector2.from_angle(deg_to_rad(richtung))
	var dreh := Basis(Vector3.UP, atan2(r.x, r.y))
	var y := HOF if p.distance_to(ORT) > 27.0 else HOF - 0.03
	var platte := dreh * Basis(Vector3.RIGHT, deg_to_rad(-32.0))
	var m := Vector3(p.x, y + 1.05, p.y)
	var teile := [[Vector3(1.06, 0.70, 0.03), Transform3D(platte, m), "LokWeiss"], [Vector3(1.12, 0.76, 0.02), Transform3D(platte, m - platte.z * 0.02), "EmStahl"],
		[Vector3(0.06, 1.0, 0.06), Transform3D(dreh, Vector3(p.x, y + 0.5, p.y) - dreh.z * 0.05), "EmStahl"]]
	for t: Array in teile:
		var q := BoxMesh.new()
		q.size = t[0]
		q.material = Moderne._mats.get(t[2])
		var mi := MeshInstance3D.new()
		mi.mesh = q
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 60.0
		mi.transform = t[1]
		add_child(mi)
	var kopf := _text(m + platte * Vector3(-0.48, 0.27, 0.018), platte, 0.045, 14.0, Color(0.05, 0.05, 0.05))
	kopf.text = titel
	kopf.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	var l := _text(m + platte * Vector3(-0.48, 0.21, 0.018), platte, 0.026, 10.0, Color(0.06, 0.06, 0.06))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.width = 0.96 / l.pixel_size
	l.line_spacing = 2.0
	l.text = text
	var koerper := StaticBody3D.new()
	var form := CollisionShape3D.new()
	var kasten := BoxShape3D.new()
	kasten.size = Vector3(0.9, 1.2, 0.35)
	form.shape = kasten
	koerper.collision_layer = 1
	koerper.transform = Transform3D(dreh, Vector3(p.x, y + 0.6, p.y))
	koerper.add_child(form)
	add_child(koerper)


func _besucher() -> void:
	var z := RandomNumberGenerator.new()
	z.seed = 1872
	var wer := {}
	var stellen := _steller(wer, z)
	# Winkel, Abstand, Blickwinkel
	for e: Array in [[69.0, 33.0, 40.0], [70.6, 32.6, 40.0], [88.2, 36.5, 20.0], [97.7, 31.5, 100.0], [97.9, 32.8, 10.0], [107.5, 33.6, 190.0], [118.0, 24.0, 250.0], [119.8, 24.6, 235.0], [132.0, 15.0, 300.0], [88.5, 51.0, 330.0]]:
		var p := _punkt(e[1], e[0]) - ORT
		var b := Vector2.from_angle(deg_to_rad(float(e[2])))
		stellen.call("steht%d" % z.randi_range(0, 1), p.x, p.y, HOF, b)
	for e: Array in [[98.2, 40.2], [98.2, 41.3], [89.2, 40.4]]:
		var p := _punkt(e[1], e[0]) - ORT
		var b := Vector2.from_angle(deg_to_rad(float(e[0]) - 90.0))
		stellen.call("sitzt%d" % z.randi_range(0, 3), p.x, p.y, HOF + 0.47, b)
	_figuren(wer, z)


# --- Erlebnisse -------------------------------------------------------------------------------------------------------

func _ready() -> void:
	set_physics_process(false)
	_takt(_lampen_stellen)
	_anmelden(&"em_drehscheibe", {
		"ort": func() -> Vector3: return _buehne.global_transform * Vector3(7.4, 0.0, 3.0),
		"reichweite": 2.6,
		"text": func() -> String: return "Drehscheibe bedienen",
		"start": _bedienen,
		"ende": _loslassen,
		"eingabe": _drehen,
		"anzeige": func() -> Dictionary: return {"linie": "Drehscheibe", "ziel": _gleis(), "halt": "", "rest": "", "wunsch": false, "hinweis": "Links und rechts: drehen, Eingabe: loslassen"},
		"ende_text": "loslassen",
	})
	_anmelden(&"em_grube", {
		"ort": _in_der_grube,
		"reichweite": 1.0,
		"text": func() -> String: return "Aus der Grube klettern",
		"start": _klettern,
		"ende": func(_main: Node) -> void: pass,
		"aktiv": func() -> bool: return false,
	})
	for nr: String in LOKS:
		_anmelden(StringName("em_lok_" + nr.replace(" ", "")), {
			"ort": _einstieg.bind(nr),
			"reichweite": 2.7,
			"text": func() -> String: return "Auf den Führerstand der %s steigen" % nr,
			"start": _aufsteigen.bind(nr),
			"ende": _absteigen.bind(nr),
			"anzeige": func() -> Dictionary: return {"linie": nr, "ziel": LOKS[nr][4], "halt": "", "rest": "", "wunsch": false, "hinweis": "Eingabe: absteigen"},
			"ende_text": "absteigen",
		})


func _anmelden(id: StringName, angebot: Dictionary) -> void:
	Erlebnisse.anmelden(id, angebot)
	_angebote.append(id)


func _exit_tree() -> void:
	for id: StringName in _angebote:
		Erlebnisse.abmelden(id)
	_angebote.clear()
	var w := _figur()
	if _bedient and w != null:
		w.set("override_input", false)
	_bedient = false


func _figur() -> Node3D:
	var haupt := get_tree().current_scene if is_inside_tree() else null
	return haupt.get("walker") as Node3D if haupt != null else null


## Mitte des Führerhauses: Boden (oben) oder Fuß des Tritts
func _stand(nr: String, oben: bool, seite := 0.0) -> Vector3:
	var d: Array = LOKS[nr]
	return _lok(nr) * Vector3(float(d[0]) * 0.5 - float(d[1]) - (0.35 if oben else 0.6), float(d[2]) + 0.05 if oben else (0.05 if nr == "89 6009" else HOF - SOK + 0.05), seite)


func _einstieg(nr: String) -> Vector3:
	return _stand(nr, false)


func _aufsteigen(main: Node, nr: String) -> void:
	var x := _lok(nr).basis.x
	var gier := atan2(-x.x, -x.z)
	main.walker.start(_stand(nr, true), gier)
	_blick_davor = main.cam_rig.walk_mode
	main.cam_rig.walk_mode = 2                    # im engen Führerhaus aus den Augen, sonst steckt die Kamera im Kessel oder in der Wand
	main.cam_rig.walk_yaw = gier                  # die Kamera behielte sonst ihre Richtung von draußen und sähe meist auf die Kohlen
	main.cam_rig.walk_pitch = -0.55 if nr == "89 6009" else -0.34      # die kleine Preußin hat einen niedrigen Kessel
	# Unter dem Dach ist es stockdunkel, die Armaturen brauchen eine Lampe. Ohne Schatten, sie brennt nur bei Besuch
	_standlampe = OmniLight3D.new()
	_standlampe.omni_range = 3.2
	_standlampe.light_color = Color(1.0, 0.90, 0.74)
	_standlampe.light_energy = 0.7
	(_buehne if nr == "89 6009" else self).add_child(_standlampe)
	_standlampe.global_position = _stand(nr, true, 0.25) + _lok(nr).basis.x.normalized() * 0.1 + Vector3(0.0, 1.72, 0.0)


func _absteigen(main: Node, nr: String) -> void:
	var x := _lok(nr).basis.x
	var auf := nr == "89 6009"
	main.walker.start(_stand(nr, false, 1.80 if auf else 2.05), atan2(-x.x, -x.z))
	main.cam_rig.walk_mode = _blick_davor
	if is_instance_valid(_standlampe):
		_standlampe.queue_free()


func _in_der_grube() -> Vector3:
	var w := _figur()
	if w == null or not bool(w.get("active")):
		return Vector3.INF
	var p := w.global_position
	return p if p.y < 7.6 and Vector2(p.x, p.z).distance_to(ORT) < 11.7 else Vector3.INF


func _klettern(main: Node) -> void:
	var p: Vector3 = main.walker.global_position
	var r := Vector2(p.x, p.z) - ORT
	r = (r.normalized() if r.length() > 0.5 else Vector2.UP) * 12.6
	main.walker.start(Vector3(ORT.x + r.x, HOF + 0.05, ORT.y + r.y), atan2(-r.x, -r.y))


func _gleis() -> String:
	var r := _rast()
	return "%s, verriegelt" % RASTEN[r][1] if r >= 0 and is_zero_approx(_v) and absf(_abstand(r)) < 0.05 else "Bühne dreht" if not is_zero_approx(_v) else "zwischen den Gleisen"


func _abstand(r: int) -> float:
	return wrapf(float(RASTEN[r][0]) - _winkel, -90.0, 90.0)


func _rast() -> int:
	var best := -1
	for i in RASTEN.size():
		if absf(_abstand(i)) < 1.6 and (best < 0 or absf(_abstand(i)) < absf(_abstand(best))):
			best = i
	return best


func _bedienen(main: Node) -> void:
	_bedient = true
	main.walker.override_input = true       # die Richtungstasten drehen jetzt die Bühne
	main.walker.test_dir = Vector2.ZERO
	set_physics_process(true)


func _loslassen(main: Node) -> void:
	_bedient = false
	main.walker.override_input = false


var _hebel := 0.0


func _drehen(_delta: float) -> bool:
	_hebel = Input.get_axis("walk_left", "walk_right")
	return true


func _physics_process(dt: float) -> void:
	## läuft nur, solange jemand am Fahrschalter steht oder die Bühne noch ausrollt
	var ziel := _hebel * TEMPO if _bedient else 0.0
	if is_zero_approx(ziel):                 # Hebel auf null: ins nächste Gleis einrasten, wenn es nah genug liegt
		var r := _rast()
		if r >= 0:
			var a := _abstand(r)
			ziel = clampf(a * 2.0, -1.2, 1.2)
			if absf(a) < 0.02:
				ziel = 0.0
				_v = 0.0
	_v = move_toward(_v, ziel, dt * 2.4)
	if absf(_v) < 0.001:
		_v = 0.0
		if not _bedient:
			_hebel = 0.0
			set_physics_process(false)
		return
	var d := _v * dt
	_winkel = wrapf(_winkel + d, -180.0, 180.0)
	_buehne.rotation.y = -deg_to_rad(_winkel)
	# Wer auf der Bühne oder der Lok steht, dreht sich mit
	var w := _figur()
	if w != null and bool(w.get("active")):
		var q := w.global_position - _buehne.global_position
		var l := q.rotated(Vector3.UP, deg_to_rad(_winkel))
		if absf(l.x) < 11.7 and l.z > -2.3 and l.z < 4.4 and q.y > -0.5 and q.y < 5.0:
			w.global_position = _buehne.global_position + q.rotated(Vector3.UP, -deg_to_rad(d))
