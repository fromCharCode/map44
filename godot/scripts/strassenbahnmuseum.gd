extends "res://scripts/bahnhof.gd"
## Straßenbahnmuseum in der alten Wagenhalle des Straßenbahnhofs Trachenberge: 17 historische Wagen auf Gleisen mit Gruben, sechs davon
## zum Einsteigen, Pulttafeln mit Daten, Ausstellung in der Nordhälfte. Modelle aus tools/blender/strassenbahn (halle_museum.py, wagen.py).
## Hallenmaße: u entlang der Trachenberger Straße nach Norden, v quer nach Osten, Ursprung an der Südwestecke auf dem Hallenboden.
## Jahreszahlen, Gewichte, Längen, Leistungen und Sitzplätze: Typenübersicht der Dresdner Verkehrsbetriebe.

const Teile := preload("res://scripts/strassenbahnmuseum_teile.gd")
const Hof := preload("res://scripts/strassenbahnmuseum_hof.gd")
const Halt := preload("res://scripts/strassenbahnmuseum_halt.gd")
const GID := "DESNATPU1000C1Gj"
const GID_VORDACH := "DESNATP1e80002OU"                # in der Karte ein eigenes, geschlossenes Gebäude vor den Toren
const ORT := Vector2(-16.6, -3986.8)
const RU := Vector2(0.3946, -0.9189)
const RV := Vector2(0.9189, 0.3946)
const SOK := -1.90                          # Hallenboden, bündig mit den Schienenköpfen vor dem Tor
const WAGENSICHT := 105.0                        # Die Wagen sind nur durch Tore und Fenster zu sehen, weiter weg lohnt ihr Aufwand nicht

const BAUTEN := Teile.BAUTEN
const S_HALLE := Teile.WAGENFARBEN
const S_HALLE2 := Teile.HALLENFARBEN
const S_EINFACH := Teile.EINFACH
const S_LEUCHTEN := Teile.LEUCHTEN
const DURCHSICHTIG := Teile.DURCHSICHTIG
const LICHT := [0.34, 0.26, 0.34]           # Tageslicht durch Fenster und Oberlichter, Lampen bei Tag und bei Nacht
const LICHT_HOF := [0.34, 0.26, 0.11]       # gelbe Wagen in der offenen Abstellhalle: nachts nur schwaches Licht

const UMRISS := [Vector2(-1.0, -0.2), Vector2(100.1, -0.2), Vector2(100.1, 32.7), Vector2(94.3, 32.7), Vector2(94.3, 85.0), Vector2(80.0, 77.0), Vector2(79.9, 72.5), Vector2(71.0, 72.5),
	Vector2(71.0, 67.8), Vector2(62.6, 67.8), Vector2(62.6, 63.6), Vector2(58.7, 63.6), Vector2(58.7, 59.1), Vector2(52.2, 59.1), Vector2(52.2, 49.8), Vector2(58.7, 49.8), Vector2(58.7, 32.9),
	Vector2(46.5, 32.9), Vector2(46.5, 45.2), Vector2(32.9, 45.2), Vector2(32.9, 37.3), Vector2(12.7, 37.3), Vector2(12.7, 33.7), Vector2(-1.0, 33.7)]
const GRUBENGLEISE := [6.1, 9.5, 12.8, 22.9, 27.1]

## Wagen: Titel der Tafel, Text
const WAGEN := {
	"tw_309": ["Triebwagen 309", "Deutsche Straßenbahngesellschaft, 1902. Offene Plattformen, Längsbänke. 8,42 m lang, 10,4 t, zwei Motoren mit je 37,5 kW, 18 Sitzplätze. Bis 1965 im Liniendienst, seit 1968 historischer Wagen."],
	"bw_87": ["Beiwagen 87", "Städtische Straßenbahn, 1911. Ein Beiwagen ohne Motor, mit offenen Plattformen. 6,0 t, 18 Sitzplätze."],
	"tw_937": ["Triebwagen 937", "Baujahr 1927, 18 Sitzplätze. Ausgerüstet für die Bergstrecke nach Bühlau, mit einer Fallklotzbremse als zusätzlicher Sicherheit."],
	"bw_307": ["Beiwagen 307", "Baujahr 1912. 7,7 t, 22 Sitzplätze. Geschlossene Plattformen schützen die Fahrgäste vor Wind und Regen."],
	"tw_1644": ["Triebwagen 1644", "Bauart MAN, gebaut 1925 bei Busch in Bautzen. 14,5 t, zwei Motoren mit je 37 kW, 26 Sitzplätze."],
	"bw_1135": ["Beiwagen 1135", "Baujahr 1918. 7,6 t, 26 Sitzplätze."],
	"tw_1716": ["Großer Hecht 1716", "Busch, Bautzen 1932. 15,50 m über die Kupplungen, 21,0 t, vier Motoren mit je 55 kW, 36 Sitzplätze. Die spitz zulaufenden Stirnseiten gaben dem Wagen seinen Namen."],
	"bw_1314": ["Beiwagen 1314", "Christoph & Unmack, Niesky 1929. 8,3 t, 30 Sitzplätze. Die Stirnseiten sind zugespitzt wie beim Hecht."],
	"tw_1820": ["Kleiner Hecht 1820", "Busch, Bautzen 1938. Die zweiachsige Bauart des Hechts: 14,5 t, zwei Motoren mit je 55 kW."],
	"bw_1219": ["Beiwagen 1219", "Gebaut 1926, 1938 zum Schwebeachswagen umgebaut. 8,0 t, 16 Sitzplätze."],
	"tw_1587": ["Triebwagen 1587", "Typ ET 57, Waggonbau Gotha 1959. 13,0 t, zwei Motoren mit je 60 kW, 22 Sitzplätze. Falttüren und gepolsterte Sitze."],
	"bw_1413": ["Beiwagen 1413", "Typ EB 57, Waggonbau Gotha. 8,6 t. Er hat den gleichen Wagenkasten wie der Triebwagen davor."],
	"tw_1734": ["Triebwagen 1734", "Typ T4-62, Waggonbau Gotha 1962. Vierachser mit 17,2 t, vier Motoren mit je 55 kW, 24 Sitzplätze. 1995 kam er aus Berlin zurück nach Dresden."],
	"bw_2015": ["Beiwagen 2015", "Typ B4-63, Waggonbau Gotha 1963. Vierachser mit 12,5 t, 23 Sitzplätze."],
	"tw_2000": ["Triebwagen 2000", "Typ T4D, ČKD Tatra, Prag 1967. 16,8 t, vier Motoren mit je 43 kW, 26 Sitzplätze. Von 1968 bis 1984 erhielt Dresden 572 Triebwagen und 249 Beiwagen dieser Bauart."],
	"bw_272": ["Beiwagen 272 105", "Typ B4D, ČKD Tatra, Prag 1971. 13,5 t, 28 Sitzplätze."],
}

## Einsteigen: Standplatz im Wagen, Platz neben der Tür draußen (beides im Maß des Wagens, x nach vorn, z nach rechts), halbe Länge
const EINSTIEG := {
	"tw_309": [Vector3(2.85, 0.72, 0.0), Vector3(3.03, 0.05, 1.70), 3.75],
	"bw_87": [Vector3(3.00, 0.79, 0.0), Vector3(3.04, 0.05, 1.70), 3.80],
	"bw_307": [Vector3(3.76, 0.73, 0.0), Vector3(3.76, 0.05, -1.62), 4.68],
	"tw_1716": [Vector3(5.45, 0.74, 0.0), Vector3(5.30, 0.05, 1.85), 7.23],
	"tw_1587": [Vector3(3.80, 0.80, 0.0), Vector3(3.80, 0.05, 1.70), 5.45],
	"tw_2000": [Vector3(5.30, 0.92, 0.45), Vector3(5.28, 0.05, 1.75), 7.00],
}

const ZAHLEN := [["Wagen", "Baujahr", "Gewicht", "Leistung", "Sitze"], ["309", "1902", "10,4 t", "75 kW", "18"], ["1644", "1925", "14,5 t", "74 kW", "26"], ["1716", "1932", "21,0 t", "220 kW", "36"],
	["1820", "1938", "14,5 t", "110 kW", "22"], ["1587", "1959", "13,0 t", "120 kW", "22"], ["1734", "1962", "17,2 t", "220 kW", "24"], ["2000", "1967", "16,8 t", "172 kW", "26"], ["226 001", "1985", "18,3 t", "180 kW", "28"]]

var _angebote: Array[StringName] = []
var _glocke: AudioStreamPlayer3D
var _im_wagen := ""


# --- Karte und Gelände --------------------------------------------------------------------------------------------

static func welt(u: float, v: float) -> Vector2:
	return ORT + RU * u + RV * v


static func lokal(p: Vector2) -> Vector2:
	return Vector2((p - ORT).dot(RU), (p - ORT).dot(RV))


static func bereich() -> Rect2:
	var r := Rect2(welt(-8.0, -3.0), Vector2.ZERO)
	for p: Vector2 in [Vector2(-8.0, 37.0), Vector2(105.0, -3.0), Vector2(105.0, 37.0)]:
		r = r.expand(welt(p.x, p.y))
	return r


static func licht(werkstoff: String) -> Array:
	return LICHT_HOF if werkstoff == "BhGelb" else LICHT


static func karte(city: Dictionary) -> void:
	var rand := PackedVector2Array()
	for p: Vector2 in UMRISS:
		rand.append(welt(p.x, p.y))
	Moderne.Altmarkt.karte(city, {"gid": GID, "gids": [GID, GID_VORDACH], "umriss": rand})
	# In der Halle liegen eigene Gleise über Gruben, die der Karte enden am Tor. Die Masten der Fahrleitung stehen nicht im Gebäude
	city["rails"] = (city.get("rails", []) as Array).filter(func(r: Dictionary) -> bool:
		return not (r["pts"] as Array).all(func(p: Array) -> bool:
			var q := lokal(Vector2(p[0], p[1]))
			return q.x > -1.2 and q.x < 40.0 and q.y > 0.0 and q.y < 34.0))
	city["tram_poles"] = (city.get("tram_poles", []) as Array).filter(func(p: Array) -> bool:
		var q := lokal(Vector2(p[0], p[1]))
		var h := Vector2(p[0], p[1]) - Hof.ECKE                 # in der Abstellhalle hängt der Fahrdraht am Dach
		var in_abstellhalle := h.dot(Hof.HU) > -0.5 and h.dot(Hof.HU) < 145.8 and h.dot(Hof.HV) > -0.5 and h.dot(Hof.HV) < 63.4
		return not in_abstellhalle and not (q.x > -1.0 and q.x < 100.0 and q.y > -0.3 and q.y < 33.5))
	for b: Dictionary in city["buildings"]:              # Haus am Gleisbogen: gelb verputzt
		if String(b.get("gid", "")) == "DESNATPU1000FZ2E":
			b["wall"] = "#d3b06a"
	# Der Zaun an der Trachenberger Straße läuft in der Karte quer über das Einfahrtgleis. Dort steht das Schiebetor offen
	var dazu := []
	for b: Dictionary in city.get("barriers", []):
		var pts: Array = b["pts"]
		if String(b["kind"]) != "fence" or pts.size() < 3 or Vector2(pts[0][0], pts[0][1]).distance_to(welt(-0.5, 1.2)) > 1.5:
			continue
		var rest: Dictionary = b.duplicate()
		var a := welt(-11.5, 1.45)
		var c := welt(-19.3, 1.30)
		var eins: Array = (pts[1] as Array).duplicate()
		var zwei: Array = (pts[1] as Array).duplicate()
		eins[0] = a.x
		eins[1] = a.y
		zwei[0] = c.x
		zwei[1] = c.y
		rest["pts"] = [zwei] + pts.slice(2)
		b["pts"] = [pts[0], eins]
		dazu.append(rest)
	(city["barriers"] as Array).append_array(dazu)


static func ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	## Unter dem Hallenboden tiefer, unter den Gruben ganz tief. Vor den Türen auf die Höhe des Bodens
	var bb := bereich()
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var q := lokal(Vector2(ox + x, oz + z))
			var i := z * w + x
			var ost := 33.0 if q.x < 36.2 else 14.1
			if q.x > 2.6 and q.x < 99.75 and q.y > -0.1 and q.y < ost:
				h[i] = SOK - 0.5
				if q.x > 6.5 and q.x < (55.5 if q.y < 15.0 else 35.0):
					for g: float in GRUBENGLEISE:
						if absf(q.y - g) < 1.9:
							h[i] = SOK - 1.8
				continue
			if q.x <= 2.6 and q.y > -0.3 and q.y < 34.0:              # Vorfeld unter dem Vordach
				h[i] = lerpf(SOK - 0.09, h[i], smoothstep(1.6, 6.5, -q.x))
			elif q.x >= 99.75 and absf(q.y - 12.25) < 4.0:            # Besuchereingang an der Nordseite
				h[i] = lerpf(SOK - 0.02, h[i], maxf(smoothstep(101.2, 104.5, q.x), smoothstep(1.4, 3.8, absf(q.y - 12.25))))
	return h


# --- Einbau ---------------------------------------------------------------------------------------------------------

static func beleben(moderne: Node3D) -> void:
	var b := (load("res://scripts/strassenbahnmuseum.gd") as GDScript).new() as Node3D
	b.name = "StrassenbahnmuseumLeben"
	for e: Dictionary in BAUTEN:                          # Wagen: nur aus der Nähe und ohne eigenen Schatten
		if not String(e["name"]).begins_with("Strab_"):
			continue
		var im_freien := String(e["name"]) == "Strab_tw_226"
		for n: Node in moderne.get_node(NodePath(String(e["name"]))).find_children("*", "GeometryInstance3D", true, false):
			var g := n as GeometryInstance3D
			if im_freien:
				continue
			if String(g.name).begins_with("schattenkoerper"):      # nur für den Schatten da, mit ausgeschaltetem Schatten stünde er sichtbar über dem Wagen
				g.visible = false
				continue
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.visibility_range_end = minf(g.visibility_range_end, WAGENSICHT) if g.visibility_range_end > 0.0 else WAGENSICHT
	b.call("_einrichten")
	moderne.add_child(b)
	# Uhr am Giebel über den Toren und Normaluhr auf dem Platz
	var u := Basis(Vector3.UP, deg_to_rad(78.0))
	var q := welt(-0.965, 23.8)
	var flaechen := [[Vector3(q.x, SOK + 7.1, q.y), -RU, 0.37]]
	for s: float in [1.0, -1.0]:
		var n := u * Vector3(0.0, 0.0, s)
		flaechen.append([Vector3(Halt.PLATZ.x, 1.56, Halt.PLATZ.y) + n * 0.142, Vector2(n.x, n.z), 0.44, Vector3(Halt.PLATZ.x, 0.34, Halt.PLATZ.y) + n * 0.178])
	Halt.uhren(moderne, flaechen)
	Halt.daecher(moderne)


func _einrichten() -> void:
	mitte = ORT
	achse = RU
	grad = 0.0
	_schriften()
	_pulte()
	_waende()
	_besucher()
	for p: Vector2 in [Vector2(10.0, 7.8), Vector2(26.0, 7.8), Vector2(42.0, 7.8), Vector2(55.0, 7.8), Vector2(11.0, 22.0), Vector2(27.0, 22.0), Vector2(70.0, 7.0), Vector2(88.0, 7.0)]:
		_lampe(_halle(p.x, p.y, 4.3), 14.0)
	var t := Node3D.new()                                # in der Halle regnet es nicht (Gruppe wertet env_manager.gd aus)
	t.add_to_group("trocken")
	t.transform = Transform3D(Basis(Vector3(RV.x, 0.0, RV.y) * 32.6, Vector3.UP * 9.0, Vector3(-RU.x, 0.0, -RU.y) * 99.6), _halle(49.9, 16.3, 4.5))
	add_child(t)


## Punkt in der Halle, y über dem Boden
func _halle(u: float, v: float, y: float) -> Vector3:
	var p := welt(u, v)
	return Vector3(p.x, SOK + y, p.y)


func _wagen(k: String) -> Transform3D:
	for e: Dictionary in BAUTEN:
		if String(e["name"]) == "Strab_" + k:
			return Transform3D(Basis(Vector3.UP, deg_to_rad(float(e["yaw"]))), Vector3(float(e["x"]), float(e["y"]), float(e["z"])))
	return Transform3D.IDENTITY


func _richtung(r: Vector2) -> Basis:
	return Basis(Vector3.UP, atan2(r.x, r.y))


func _schriften() -> void:
	for k: String in Teile.SCHILDER:
		var x := _wagen(k)
		for s: Array in Teile.SCHILDER[k]:
			var t := x * Transform3D(Basis(Vector3.UP, deg_to_rad(float(s[2]))), s[1])
			var l := _text(t.origin, t.basis, s[3], 38.0, s[4])
			l.text = s[0]
			l.shaded = true
	var sued := _richtung(-RU)
	var schrift := Color(0.05, 0.05, 0.05)
	var a := _text(_halle(-0.99, 7.2, 5.86), sued, 0.46, 260.0, schrift)
	a.text = "Straßenbahnmuseum"
	a.shaded = true
	var b := _text(_halle(-0.99, 7.2, 5.30), sued, 0.26, 180.0, schrift)
	b.text = "Dresden"
	b.shaded = true
	var c := _text(_halle(-7.0, 1.462, 1.16), _richtung(-RV), 0.15, 70.0, schrift)
	c.text = "Eingang"
	c.shaded = true
	var e := _text(_halle(-7.0, 1.462, 0.84), _richtung(-RV), 0.15, 70.0, schrift)
	e.text = "Straßenbahnmuseum"
	e.shaded = true
	var n := _text(_halle(100.03, 13.55, 2.35), _richtung(RU), 0.16, 50.0, Color(0.07, 0.09, 0.16))
	n.text = "38"
	n.shaded = true


# --- Tafeln -----------------------------------------------------------------------------------------------------------

func _zeilen(p: Vector3, dreh: Basis, hoch: float, breite: float, weit: float, text: String) -> Label3D:
	var l := _text(p, dreh, hoch, weit, Color(0.06, 0.06, 0.06))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	l.line_spacing = 2.0
	if breite > 0.0:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.width = breite / l.pixel_size
	l.text = text
	return l


func _pulte() -> void:
	## Die Pulte stehen im Modell der Halle, hier kommt nur der Text darauf
	for k: String in Teile.PULTE:
		var e: Array = Teile.PULTE[k]
		var schmal: bool = e[2]
		var r: Vector2 = {"s": -RU, "w": -RV, "o": RV}[e[1]]
		var platte := _richtung(r) * Basis(Vector3.RIGHT, deg_to_rad(-32.0))
		var m := _halle((e[0] as Vector2).x, (e[0] as Vector2).y, 1.06) + platte.z * 0.012
		var links := -0.20 if schmal else -0.49
		_zeilen(m + platte * Vector3(links, 0.29 if schmal else 0.31, 0.0), platte, 0.030 if schmal else 0.048, 0.0, 14.0, WAGEN[k][0])
		_zeilen(m + platte * Vector3(links, 0.21 if schmal else 0.19, 0.0), platte, 0.018 if schmal else 0.029, 0.40 if schmal else 0.98, 9.0, WAGEN[k][1])


func _waende() -> void:
	var texte := [
		["150 Jahre Straßenbahn", "Am 26. September 1872 fuhr die erste Pferdebahn zwischen Blasewitz und dem Pirnaischen Platz.\n\n1893 folgte die erste elektrische Linie, von Blasewitz nach Laubegast. In den Jahren bis 1900 wurden die Pferdebahnlinien auf elektrischen Betrieb umgestellt.\n\nDie Spurweite ist seit der Pferdebahn die gleiche: 1450 Millimeter."],
		["Triebwagen im Vergleich", ""],
		["Der Hecht", "Busch in Bautzen baute für Dresden einen langen, schnellen Wagen mit spitz zulaufenden Stirnseiten. Der Große Hecht von 1932 ist über die Kupplungen 15,50 Meter lang und leistet mit vier Motoren 220 Kilowatt.\n\n1938 kam der Kleine Hecht dazu, ein Zweiachser mit der gleichen Form und 110 Kilowatt.\n\nIn der Halle stehen beide: 1716 und 1820."],
		["Wagen aus Gotha", "Nach dem Krieg kamen neue Wagen vom Waggonbau Gotha. Der zweiachsige Typ ET 57 (Wagen 1587) fuhr mit dem passenden Beiwagen EB 57 (Wagen 1413).\n\nDer vierachsige T4-62 (Wagen 1734) von 1962 und der Beiwagen B4-63 (Wagen 2015) von 1963 stehen auf dem vierten Gleis."],
		["Tatra in Dresden", "Mit dem Triebwagen 2000 begann 1967 die Zeit der Tatrawagen. Zwischen 1968 und 1984 erhielt Dresden 572 Triebwagen T4D und 249 Beiwagen B4D aus Prag.\n\nDer T6A2 von 1985 (Wagen 226 001) ist ihr Nachfolger mit kantigem Wagenkasten. Er steht draußen auf dem Hof."],
		["Zweiachser, Vierachser", "Kurze Wagen stehen auf zwei Achsen, die fest im Rahmen sitzen. Wird der Wagen länger, kommt er so nicht mehr um die engen Kurven.\n\nVierachser ruhen deshalb auf zwei Drehgestellen. In der Halle zeigt das der Vergleich von Wagen 1820 mit Wagen 1716."],
	]
	for i in Teile.WAENDE.size():
		var w: Vector2 = Teile.WAENDE[i]
		for s in 2:
			var q := -1.0 if s == 0 else 1.0
			var dreh := _richtung(RV * q)
			var m := _halle(w.x, w.y + q * 0.028, 0.0)
			var t: Array = texte[i * 2 + s]
			_zeilen(m + dreh * Vector3(-1.08, 2.14, 0.0), dreh, 0.085, 0.0, 30.0, t[0])
			if String(t[1]) != "":
				_zeilen(m + dreh * Vector3(-1.08, 1.90, 0.0), dreh, 0.042, 2.16, 16.0, t[1])
				continue
			for sp in 5:
				var spalte := PackedStringArray()
				for z: Array in ZAHLEN:
					spalte.append(z[sp])
				_zeilen(m + dreh * Vector3(-1.08 + sp * 0.45, 1.90, 0.0), dreh, 0.048, 0.0, 16.0, "\n".join(spalte)).line_spacing = 16.0


func _besucher() -> void:
	var z := RandomNumberGenerator.new()
	z.seed = 1902
	var wer := {}
	var stellen := _steller(wer, z)
	# u, v, Blickrichtung (u, v)
	for e: Array in [[12.4, 3.5, 0.1, 1.0], [13.3, 3.2, 0.2, 1.0], [24.6, 3.3, -0.4, 1.0], [19.6, 17.0, -0.3, -1.0], [20.6, 17.4, -0.4, -1.0], [16.5, 19.6, 0.2, 1.0], [30.6, 17.6, 0.6, -1.0], [33.8, 19.4, 1.0, 0.1],
		[66.5, 3.0, 0.1, -1.0], [71.5, 8.6, 0.0, -1.0], [72.6, 8.9, -0.2, -1.0], [77.0, 5.2, 0.0, -1.0], [87.4, 8.6, 0.1, -1.0], [96.9, 10.1, -1.0, 0.0], [-4.5, 10.5, 1.0, 0.2], [-5.0, 11.4, 1.0, 0.0]]:
		stellen.call("steht%d" % z.randi_range(0, 1), e[0], e[1], SOK if float(e[0]) > -1.0 else SOK - 0.06, Vector2(e[2], e[3]))
	_figuren(wer, z)


# --- Erlebnisse -------------------------------------------------------------------------------------------------------

func _ready() -> void:
	_takt(_lampen_stellen)
	for k: String in EINSTIEG:
		var id := StringName("strab_" + k)
		var titel: String = WAGEN[k][0]
		Erlebnisse.anmelden(id, {
			"ort": _platz.bind(k, 1),
			"reichweite": 1.9,
			"text": func() -> String: return "In den %s steigen" % titel.replace("Großer", "Großen") if titel.begins_with("Gro") else "In den %s steigen" % titel,
			"start": _einsteigen.bind(k),
			"ende": _aussteigen.bind(k),
			"aktiv": _drinnen.bind(k),
			"eingabe": _klingeln.bind(k),
			"anzeige": func() -> Dictionary: return {"linie": titel.get_slice(" ", titel.get_slice_count(" ") - 1), "ziel": "Sonderfahrt", "halt": "", "rest": "", "wunsch": false, "hinweis": "Hupe: klingeln, Eingabe: aussteigen"},
			"ende_text": "aussteigen",
		})
		_angebote.append(id)


func _exit_tree() -> void:
	for id: StringName in _angebote:
		Erlebnisse.abmelden(id)
	_angebote.clear()


func _platz(k: String, was: int) -> Vector3:
	return _wagen(k) * (EINSTIEG[k][was] as Vector3)


func _einsteigen(main: Node, k: String) -> void:
	_im_wagen = k
	var x := _wagen(k).basis.x
	main.walker.start(_platz(k, 0), atan2(-x.x, -x.z))


func _aussteigen(main: Node, k: String) -> void:
	_im_wagen = ""
	var x := _wagen(k).basis.x
	main.walker.start(_platz(k, 1), atan2(-x.x, -x.z))


## Wer durch die offene Tür hinausgeht, ist ausgestiegen
func _drinnen(k: String) -> bool:
	if _im_wagen != k or not is_inside_tree():
		return false
	var haupt := get_tree().current_scene
	var w := haupt.get("walker") as Node3D if haupt != null else null
	if w == null or not bool(w.get("active")):
		return false
	var q := _wagen(k).affine_inverse() * w.global_position
	return absf(q.z) < 1.25 and absf(q.x) < float(EINSTIEG[k][2]) + 0.3 and q.y > 0.2


func _klingeln(_delta: float, k: String) -> bool:
	if Input.is_action_just_pressed("horn"):
		if _glocke == null:
			_glocke = AudioStreamPlayer3D.new()
			_glocke.stream = load("res://assets/audio/tram/tram_bell_1.ogg")
			_glocke.max_distance = 60.0
			_glocke.unit_size = 6.0
			add_child(_glocke)
		_glocke.position = _wagen(k) * Vector3(float(EINSTIEG[k][2]) - 0.6, 0.5, 0.0)
		_glocke.play()
	return false
