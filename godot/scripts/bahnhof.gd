class_name Bahnhof
extends Node3D
## Leben im Hauptbahnhof: wartende Züge, Zugzielanzeiger mit Abfahrten nach der Spieluhr, die große Abfahrtstafel im Mittelschiff und
## Reisende auf den Bahnsteigen. Das Gebäude selbst baut moderne.gd. Gerechnet wird wie dort in Hallenkoordinaten: s entlang der Halle
## nach Ostsüdost, v quer nach Südsüdwest.

const MODELLE := "res://assets/models/bahn/"
const FLUR := 2.70                  # Querbahnsteig und Kopfbahnsteige
const SCHIENE := 0.17               # Schienenkopf über dem Gleisbett (roads.gd)
const SICHT := 420.0                # weiter weg verdecken Dach und Wände die Züge ganz

# Werkstoffe der Züge, von moderne.gd in seine Tabellen übernommen. Unter dem Membrandach gilt das Hallenlicht aus moderne_halle.gdshader
const HALLE := {
	"ZugRot": [Color(0.400, 0.021, 0.012), 0.30, 0.0, 0.25, 0, {}],
	"ZugGrau": [Color(0.400, 0.400, 0.385), 0.40, 0.0, 0.40, 0, {}],
	"ZugDach": [Color(0.165, 0.170, 0.175), 0.60, 0.0, 0.60, 0, {}],
	"ZugGummi": [Color(0.020, 0.020, 0.021), 0.70, 0.0, 0.10, 0, {}],
	"ZugTuer": [Color(0.480, 0.480, 0.460), 0.35, 0.0, 0.20, 0, {}],
	"ZugDreh": [Color(0.045, 0.042, 0.038), 0.80, 0.0, 0.50, 0, {}],
	"ZugRad": [Color(0.120, 0.110, 0.100), 0.55, 0.3, 0.40, 0, {}],
	"ZugGelb": [Color(0.560, 0.330, 0.020), 0.50, 0.0, 0.20, 0, {}],
	"ZugGitter": [Color(0.050, 0.050, 0.052), 0.70, 0.0, 0.40, 0, {}],
	"ZugFenster": [Color(0.014, 0.018, 0.021), 0.06, 0.0, 0.05, 0, {}],
	"ZugSitz": [Color(0.030, 0.050, 0.130), 0.80, 0.0, 0.10, 0, {}],
}
const LEUCHTEN := {
	"ZugLicht": [Color(0.70, 0.70, 0.68), Color(1.0, 0.95, 0.84), 1.2, 6.0],
	"ZugInnen": [Color(0.40, 0.40, 0.38), Color(1.0, 0.92, 0.78), 0.35, 1.6],
}

# Gleise der Halle: Nummer -> [v, Lage (0 Mittelhalle, 1 Südhalle, -1 Nordhalle)]
const GLEISE := {1: [53.3, 1], 2: [41.5, 1], 3: [35.0, 1], 5: [19.1, 0], 6: [10.6, 0], 7: [-0.1, 0], 8: [-4.4, 0], 9: [-13.9, 0], 10: [-18.1, 0], 11: [-28.1, 0],
	12: [-41.1, -1], 13: [-50.1, -1], 14: [-62.2, -1]}

# Wartende Züge: Gleis, vorderes Ende (s), Fahrzeuge von dort nach Westen; "-" = umgedreht
const ZUEGE := [
	[7, 31.2, ["steuer", "wagen", "wagen", "lok-"]],
	[9, 30.6, ["lok", "wagen", "wagen", "steuer-"]],
	[13, 70.0, ["steuer", "wagen", "wagen", "lok-"]],
	[2, 8.0, ["lok", "wagen", "wagen", "steuer-"]],
]
const HALB := {"lok": [9.34, 9.34], "wagen": [13.40, 13.40], "steuer": [13.62, 13.40]}      # vom Ursprung bis zum vorderen und hinteren Puffer

# Abfahrten: Gleis, Linie, Ziel, über, Minute, Takt in Minuten, erste und letzte Stunde. Linien und Gleise nach dem Stand von 2024,
# die Minuten sind gesetzt
const PLAN := [
	[1, "EC", "Praha hl.n.", "Bad Schandau, Děčín", 8, 120, 6, 20], [2, "RE 15", "Hoyerswerda", "Coswig, Großenhain", 52, 120, 5, 21],
	[2, "RE 18", "Cottbus Hbf", "Großenhain, Ruhland", 112, 120, 6, 20], [3, "ICE", "Frankfurt (Main)", "Leipzig, Erfurt", 18, 120, 6, 20],
	[3, "IC", "Köln Hbf", "Leipzig, Hannover", 78, 120, 5, 19], [3, "EC", "Hamburg-Altona", "Berlin Hbf", 49, 120, 6, 19],
	[5, "S 8", "Kamenz", "Neustadt, Radeberg", 36, 60, 5, 23], [7, "RE 50", "Leipzig Hbf", "Riesa, Wurzen", 0, 60, 4, 22],
	[8, "RB 60", "Görlitz", "Bischofswerda, Bautzen", 38, 60, 5, 22], [8, "RB 61", "Zittau", "Bischofswerda, Ebersbach", 98, 120, 6, 20],
	[9, "S 3", "Tharandt", "Freital", 15, 30, 5, 23], [9, "RB 30", "Zwickau Hbf", "Freiberg, Chemnitz", 26, 60, 4, 22],
	[10, "RE 1", "Görlitz", "Bautzen, Löbau", 8, 120, 6, 20], [10, "RE 2", "Liberec", "Bischofswerda, Zittau", 68, 120, 5, 19],
	[11, "RE 3", "Hof Hbf", "Chemnitz, Zwickau", 56, 60, 5, 21], [12, "RE 19", "Altenberg", "Heidenau, Glashütte", 42, 120, 6, 18],
	[13, "S 1", "Schöna", "Pirna, Bad Schandau", 1, 30, 4, 23], [13, "S 2", "Pirna", "Heidenau", 16, 30, 5, 21],
	[14, "S 1", "Meißen Triebischtal", "Radebeul, Coswig", 12, 30, 4, 23], [14, "S 2", "Flughafen", "Neustadt, Klotzsche", 27, 30, 5, 21],
]

# Bahnsteige der Mittelhalle: v-Mitte und die Gleise links und rechts, vom Querbahnsteig aus gesehen
const STEIGE := [[-23.1, 10, 11], [-9.15, 8, 9], [5.25, 6, 7], [14.85, 5, 6], [23.05, 0, 5]]

static var _schrift: Font

var mitte := Vector2(66.35, 1117.64)      # Ursprung der Hallenkoordinaten, gleich Moderne.BAHNHOF (dort nachzuschlagen wäre ein Ringschluss)
var achse := Vector2(0.879983, 0.475004)
var grad := -28.3595                 # Gier der Längsachse
var plan: Array = PLAN
var _tafeln: Array = []              # [Zeile, rechtes Feld, Gleise]
var _gross: Array[Label3D] = []      # Spalten der Abfahrtstafel
var _minute := -1
var _raeume: Array = []            # die trockenen Kästen, in ihnen stehen die nächsten Leute als gute Figuren (hallenleute.gd)
var _lampen: Array[OmniLight3D] = []
var _dunkel := -1.0


static func einbauen(moderne: Node3D) -> void:
	var b := Bahnhof.new()
	b.name = "BahnhofLeben"
	b._zuege(ZUEGE)
	b._zielanzeiger()
	# Die große Tafel hängt am Beginn der Tonne quer im Mittelschiff, zu lesen für alle, die unter der Kuppel stehen
	b._abfahrtstafel(b.ort(98.6, -3.6, 7.9), 90.0, 1.0, 4.6)
	b._reisende()
	b._lampen_hbf()
	# Mittelhalle, Nord- und Südhalle, Empfangsgebäude
	b._trocken(b.ort(-32.0, -3.5, 16.0), Vector3(195.0, 29.0, 61.0))
	b._trocken(b.ort(0.0, -49.5, 11.0), Vector3(260.0, 19.0, 32.0))
	b._trocken(b.ort(0.0, 42.0, 11.0), Vector3(260.0, 19.0, 31.0))
	b._trocken(b.ort(95.0, -3.5, 16.0), Vector3(60.0, 29.0, 56.0))
	moderne.add_child(b)


func _ready() -> void:
	_takt(_auffrischen)
	_takt(_lampen_stellen)


func _takt(was: Callable) -> void:
	var t := Timer.new()
	t.wait_time = 1.0
	t.autostart = true
	t.timeout.connect(was)
	add_child(t)
	was.call()


# --- Lampen für Menschen und Züge ---------------------------------------------------------------------------------

func _lampen_hbf() -> void:
	for s: float in [114.0, 94.0, 74.0]:
		_lampe(ort(s, -3.6, FLUR_HBF + 5.5), 17.0)
	for v: float in [-20.0, -3.6, 13.0]:
		_lampe(ort(48.0, v, BODEN_HBF + 5.5), 15.0)
	for s: float in [22.0, -6.0, -34.0]:
		for v: float in [-23.1, -9.15, 5.25, 19.0]:
			_lampe(ort(s, v, BODEN_HBF + 4.6), 13.0)
	for s: float in [30.0, 0.0, -30.0]:
		for v: float in [-36.5, 30.0]:
			_lampe(ort(s, v, 11.3), 14.0)


const FLUR_HBF := 2.70
const BODEN_HBF := 1.95


## Kasten, in dem kein Regen fällt (env_manager.gd fragt die Gruppe ab): Mitte, Länge längs der Achse, Höhe, Breite
func _trocken(m: Vector3, groesse: Vector3, gier := grad) -> void:
	var t := Node3D.new()
	t.add_to_group("trocken")
	t.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(gier)) * Basis.from_scale(groesse), m)
	add_child(t)
	_raeume.append(t.transform)


## Die Räume leuchten aus ihrem Werkstoff, Menschen und Fahrzeuge blieben darin bei Nacht schwarz. Punktlichter ohne Schatten hellen
## sie auf, nur im Dunkeln und nur in der Nähe
func _lampe(p: Vector3, weite: float, kraft := 1.0) -> void:
	var l := OmniLight3D.new()
	l.position = p
	l.omni_range = weite
	l.light_color = Color(1.0, 0.93, 0.82)
	l.light_specular = 0.2
	l.light_energy = 0.0
	l.visible = false
	l.shadow_enabled = false
	l.distance_fade_enabled = true
	l.distance_fade_begin = 55.0
	l.distance_fade_length = 20.0
	l.set_meta("kraft", kraft)
	add_child(l)
	_lampen.append(l)


func _lampen_stellen() -> void:
	var flut := maxf(Landmarks._night_last, 0.0)
	if absf(flut - _dunkel) < 0.01:
		return
	_dunkel = flut
	for l in _lampen:
		l.visible = flut > 0.02
		l.light_energy = float(l.get_meta("kraft")) * flut


# --- Lage ------------------------------------------------------------------------------------------------------

func ort(s: float, v: float, y: float) -> Vector3:
	var p := mitte + achse * s + Vector2(-achse.y, achse.x) * v
	return Vector3(p.x, y, p.y)


func lage(gleis: int) -> Array:
	return GLEISE[gleis]


func hoehe_schiene(s: float, halle: int) -> float:
	return (Moderne.BODEN if halle == 0 else Moderne.hoehe_gleis(s, halle > 0)) + SCHIENE


# --- Züge ------------------------------------------------------------------------------------------------------

func _zuege(zuege: Array) -> void:
	var stellen := {}
	for z: Array in zuege:
		var g: Array = lage(z[0])
		var s: float = z[1]
		var von := s
		for w: String in z[2]:
			var art := w.trim_suffix("-")
			var um := w.ends_with("-")
			var h: Array = HALB[art]
			var m := s - float(h[1] if um else h[0])
			var a := ort(m + 9.0, g[0], hoehe_schiene(m + 9.0, g[1]))
			var b := ort(m - 9.0, g[0], hoehe_schiene(m - 9.0, g[1]))
			var x := (a - b).normalized() * (-1.0 if um else 1.0)
			var q := x.cross(Vector3.UP).normalized()
			if not stellen.has(art):
				stellen[art] = []
			(stellen[art] as Array).append(Transform3D(Basis(x, q.cross(x), q), (a + b) * 0.5))
			s -= float(h[0]) + float(h[1])
		_zugkoerper(von, s, g)
	for art: String in stellen:
		_fahrzeuge(art, stellen[art])


func _zugkoerper(s1: float, s0: float, g: Array) -> void:
	# ein Quader je Zug genügt: Man geht daran entlang, hinein kommt man nicht
	var koerper := StaticBody3D.new()
	var form := CollisionShape3D.new()
	var kasten := BoxShape3D.new()
	kasten.size = Vector3(s1 - s0, 4.4, 2.86)
	form.shape = kasten
	koerper.collision_layer = 1
	koerper.position = ort((s0 + s1) * 0.5, g[0], hoehe_schiene((s0 + s1) * 0.5, g[1]) + 2.3)
	koerper.rotation.y = deg_to_rad(grad)
	koerper.add_child(form)
	add_child(koerper)


func _fahrzeuge(art: String, stellen: Array) -> void:
	## je Fahrzeugart und Werkstoff ein Aufruf für alle Züge; aus der Ferne die flache Stufe des Modells
	var datei := MODELLE + "zug_%s.glb" % art
	if not ResourceLoader.exists(datei):
		return
	var root := (load(datei) as PackedScene).instantiate()
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var nm := String(mi.name)
		if not (nm.begins_with("haupt") or nm.begins_with("nah") or nm.begins_with("grob")):
			continue
		var netz := mi.mesh.duplicate() as Mesh
		for i in netz.get_surface_count():
			var m := netz.surface_get_material(i)
			if m != null and Moderne._mats.has(m.resource_name):
				netz.surface_set_material(i, Moderne._mats[m.resource_name])
		var mm := MultiMesh.new()
		mm.mesh = netz
		RenderUtil.fill_multimesh(mm, stellen)
		var k := MultiMeshInstance3D.new()
		k.multimesh = mm
		k.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if nm.begins_with("grob"):
			k.visibility_range_begin = 140.0
			k.visibility_range_end = SICHT
		else:
			k.visibility_range_end = 140.0 if not nm.begins_with("nah") else 60.0
		add_child(k)
	root.free()


# --- Anzeigen ---------------------------------------------------------------------------------------------------

func _zielanzeiger() -> void:
	for st: Array in STEIGE:
		var m: float = st[0]
		var links: int = st[1]
		var rechts: int = st[2]
		# Vorderseite zum Querbahnsteig, Rückseite für alle, die auf dem Bahnsteig stehen. Schmale Bahnsteige tragen keine Tafel
		if absf(m - 14.85) > 0.1 and absf(m - 23.05) > 0.1:
			_tafel(33.0, m, FLUR, 3.0, 0.8, [links, rechts], 1.0)
			_tafel(33.0, m, FLUR, 3.0, 0.8, [rechts, links], -1.0)
		else:
			_tafel(33.0, m, FLUR, 3.0, 0.8, [rechts], 1.0)
			_tafel(33.0, m, FLUR, 3.0, 0.8, [rechts], -1.0)
	# Seitenhallen: Tafeln an jeder dritten Leuchte (hbf_dach.py, seitendeck), beide Hallenhälften einzeln geteilt
	for e: Array in [[-56.05, -1, [14, 13]], [-35.8, -1, [12]], [47.5, 1, [1, 2]], [28.8, 1, [3]]]:
		for h: Array in [[-130.6, 4.0], [4.0, 130.4]]:
			var ende: float = 100.0 if float(e[0]) == 28.8 and h[1] > 100.0 else h[1]
			var n := int((ende - h[0]) / 15.0)
			for i in range(1, n, 3):
				var s: float = h[0] + (ende - h[0]) * (i + 0.5) / n
				var y := Moderne.hoehe_gleis(s, e[1] > 0) + 0.72
				var gl: Array = e[2]
				_tafel(s - 5.0, e[0], y, 2.4, 0.62, gl, 1.0)
				gl = gl.duplicate()
				gl.reverse()
				_tafel(s - 5.0, e[0], y, 2.4, 0.62, gl, -1.0)


func _tafel(s: float, v: float, y: float, br: float, h: float, gleise: Array, blick: float) -> void:
	## Schrift vor den blauen Feldern des Modells: links die nächsten Züge, rechts die Gleisnummer. blick: 1 nach Osten, -1 nach Westen
	var dreh := Basis(Vector3.UP, deg_to_rad(grad + 90.0 * blick))
	var wo := func(u: float) -> Vector3: return ort(s + 0.102 * blick, v + (br * 0.5 - u) * blick, y + 2.55 + h * 0.5)
	var b0 := br * 0.62 - 0.10
	var b1 := br * 0.32 - 0.10
	var t := _text(wo.call(0.10 + b0 * 0.5) as Vector3, dreh, h * 0.098, 38.0)
	t.width = (b0 - 0.10) / t.pixel_size
	var r := _text(wo.call(br * 0.68 + b1 * 0.5) as Vector3, dreh, h * (0.40 if gleise.size() == 1 else 0.30), 60.0)
	r.text = " | ".join(gleise.map(func(q: int) -> String: return str(q)))
	_tafeln.append([t, gleise])


func _text(p: Vector3, dreh: Basis, hoch: float, weit: float, farbe := Color(0.86, 0.90, 1.0)) -> Label3D:
	if _schrift == null:
		_schrift = load("res://assets/fonts/NotoSans-CondensedSemiBold.ttf")
	var l := Label3D.new()
	l.font = _schrift
	l.font_size = 56
	l.outline_size = 0
	l.pixel_size = hoch / 40.0         # Versalhöhe rund 40 von 56 Punkten
	l.modulate = farbe
	l.double_sided = false
	l.shaded = false
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	l.line_spacing = -6.0
	l.visibility_range_end = weit
	l.transform = Transform3D(dreh, p)
	add_child(l)
	return l


func _abfahrtstafel(m: Vector3, gier: float, k: float, seil: float) -> void:
	## große Tafel mit den nächsten Abfahrten, k = Maßstab, seil = Länge der Aufhängung
	var dreh := Basis(Vector3.UP, deg_to_rad(grad + gier))
	var teile := [[Vector3(9.4, 3.5, 0.34), Vector3.ZERO, "ZugGummi"], [Vector3(9.1, 3.2, 0.02), Vector3(0.0, 0.0, 0.17), "HAnzeige"],
		[Vector3(0.06, seil / k, 0.06), Vector3(-3.6, 1.7 + seil * 0.5 / k, 0.0), "HMast"], [Vector3(0.06, seil / k, 0.06), Vector3(3.6, 1.7 + seil * 0.5 / k, 0.0), "HMast"]]
	for t: Array in teile:
		var q := BoxMesh.new()
		q.size = (t[0] as Vector3) * k
		q.material = Moderne._mats.get(t[2])
		var mi := MeshInstance3D.new()
		mi.mesh = q
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 120.0
		mi.transform = Transform3D(dreh, m + dreh * (t[1] as Vector3) * k)
		add_child(mi)
	var kopf := _text(m + dreh * Vector3(-4.3, 1.30, 0.19) * k, dreh, 0.24 * k, 90.0, Color(1.0, 1.0, 1.0))
	kopf.text = "Abfahrt"
	kopf.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	for sp: Array in [[-4.3, HORIZONTAL_ALIGNMENT_LEFT], [-3.25, HORIZONTAL_ALIGNMENT_LEFT], [-1.75, HORIZONTAL_ALIGNMENT_LEFT], [1.15, HORIZONTAL_ALIGNMENT_LEFT], [4.3, HORIZONTAL_ALIGNMENT_RIGHT]]:
		var l := _text(m + dreh * Vector3(sp[0], 0.95, 0.19) * k, dreh, 0.165 * k, 70.0)
		l.horizontal_alignment = sp[1]
		l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
		l.line_spacing = 4.0
		_gross.append(l)
	var uhr := _text(m + dreh * Vector3(4.3, 1.30, 0.19) * k, dreh, 0.24 * k, 90.0, Color(1.0, 1.0, 1.0))
	uhr.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_gross.append(uhr)


func abfahrten(jetzt: int, gleise: Array, hoechstens: int) -> Array:
	## die nächsten Züge ab der Minute jetzt des Tages: [Minute des Tages, Zeile aus PLAN]
	var aus: Array = []
	for z: Array in plan:
		if not gleise.is_empty() and not gleise.has(z[0]):
			continue
		var t: int = int(z[6]) * 60 + int(z[4])
		var ende: int = int(z[7]) * 60 + 59
		if t < jetzt:
			t += ceili(float(jetzt - t) / int(z[5])) * int(z[5])
		for _i in hoechstens:
			if t > ende:
				break
			aus.append([t, z])
			t += int(z[5])
	aus.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	return aus.slice(0, hoechstens)


static func _zeit(m: int) -> String:
	return "%02d:%02d" % [floori(m / 60.0) % 24, m % 60]


func _auffrischen() -> void:
	var jetzt := int(Timetable.hours * 60.0) % 1440
	if jetzt == _minute:
		return
	_minute = jetzt
	for t: Array in _tafeln:
		var gl: Array = t[1]
		var zeilen := PackedStringArray()
		for q in gl.size():
			var L := abfahrten(jetzt, [gl[q]], 1 if gl.size() > 1 else 2)
			for a: Array in L:
				var z: Array = a[1]
				zeilen.append(("Gl. %d  " % gl[q] if gl.size() > 1 else "") + "%s  %s" % [_zeit(a[0]), z[1]])
				zeilen.append(String(z[2]))
		if zeilen.is_empty():
			zeilen.append("Kein Zugverkehr")
		(t[0] as Label3D).text = "\n".join(zeilen)
	var sp := ["", "", "", "", ""]
	for a: Array in abfahrten(jetzt, [], 7):
		var z: Array = a[1]
		for i in 5:
			sp[i] += String([_zeit(a[0]), z[1], z[2], z[3], str(z[0])][i]) + "\n"
	for i in 5:
		_gross[i].text = sp[i]
	_gross[5].text = _zeit(jetzt)


# --- Reisende ---------------------------------------------------------------------------------------------------

func _reisende() -> void:
	## Die Figuren sind die Fahrgäste der Dampferflotte (boats.gd), samt ihrer Fernstufen
	var z := RandomNumberGenerator.new()
	z.seed = 1898                       # Eröffnungsjahr, die Verteilung bleibt damit bei jedem Start gleich
	var wer := {}
	var stellen := _steller(wer, z)
	# auf den Bahnsteigen: Wartende mit Blick zum Gleis, meist nahe am Querbahnsteig, zwei Handbreit hinter dem Leitstreifen
	for b: Array in [[-26.4, -19.8, 0], [-12.2, -6.1, 0], [1.6, 8.9, 0], [-60.5, -51.6, -1], [-39.4, -34.4, -1], [27.0, 33.6, 1], [43.2, 51.8, 1]]:
		for _i in 9:
			var s := 28.0 - absf(z.randfn(0.0, 42.0)) if b[2] == 0 else clampf(z.randfn(20.0, 45.0), -100.0, 95.0)
			var rechts := z.randf() < 0.5
			if b[0] == -39.4:
				rechts = false
			elif b[0] == 27.0:
				rechts = true
			var v: float = b[1] - z.randf_range(1.7, 2.3) if rechts else b[0] + z.randf_range(1.7, 2.3)
			var y: float = FLUR if b[2] == 0 else Moderne.hoehe_gleis(s, b[2] > 0) + 0.72
			stellen.call("steht%d" % z.randi_range(0, 1), s, v, y, Vector2(z.randf_range(-0.6, 0.6), 1.0 if rechts else -1.0))
			if z.randf() < 0.35:        # zu zweit, einander zugewandt
				stellen.call("steht%d" % z.randi_range(0, 1), s + 0.85, v, y, Vector2(-1.0, 0.2))
	# Querbahnsteig und Mittelschiff: kleine Gruppen abseits der Laufwege, einige lesen die Abfahrtstafel
	for q: Array in [[39.0, -16.0], [40.5, 9.5], [50.5, 0.5], [51.0, -3.5], [60.5, -9.0], [61.0, 5.0], [49.0, 17.5], [48.5, -26.0]]:
		for i in z.randi_range(1, 3):
			var w := TAU * i / 3.0 + z.randf()
			stellen.call("steht%d" % z.randi_range(0, 1), q[0] + cos(w) * 0.6, q[1] + sin(w) * 0.6, FLUR, Vector2(-cos(w), -sin(w)))
	for _i in 7:
		var s := z.randf_range(103.5, 113.0)
		stellen.call("steht%d" % z.randi_range(0, 1), s, z.randf_range(-9.0, 1.5), boden_mitte(s), Vector2(-1.0, 0.0))
	_figuren(wer, z)


func _steller(wer: Dictionary, z: RandomNumberGenerator) -> Callable:
	return func(haltung: String, s: float, v: float, y: float, blick: Vector2) -> void:
		if not wer.has(haltung):
			wer[haltung] = []
		var d := achse * blick.x + Vector2(-achse.y, achse.x) * blick.y
		(wer[haltung] as Array).append(Transform3D(Basis(Vector3.UP, atan2(d.x, d.y) + z.randf_range(-0.35, 0.35)).scaled(Vector3.ONE * z.randf_range(0.95, 1.05)), ort(s, v, y)))


func _figuren(wer: Dictionary, z: RandomNumberGenerator) -> void:
	Hallenleute.einrichten(self, wer, _raeume, z)


static func boden_mitte(s: float) -> float:
	## Rampe vom Querbahnsteig hinunter zum Portal (hbf_empfang.py, innen)
	return lerpf(FLUR, 1.50, clampf((s - 65.0) / (124.45 - 65.0), 0.0, 1.0))
