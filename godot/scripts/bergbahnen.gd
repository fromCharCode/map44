class_name Bergbahnen
extends Node3D
## Betrieb einer Dresdner Bergbahn: zwei Wagen an einem Zugseil, der eine fährt hinauf, während der andere hinunterfährt. Achse, Fahrplan
## und Wagen stehen in der Datei der Bahn: Schwebebahn (zwei Fahrschienen) oder Standseilbahn (eingleisig mit Ausweiche).
##
## Die Spieluhr löst die Abfahrt aus (Aushang der Talstation), die Fahrt selbst läuft in echter Zeit, damit die Wagen
## auch bei schneller Uhr nicht rasen. Außerhalb der Betriebszeit steht in jeder Station ein Wagen. Bewegt werden zwei Knoten je Bild.

const RAMPE := 22.0          # Sekunden für Anfahren und Bremsen
const NAH := 48.0
const MITTEL := 170.0
const WEIT := 3000.0
const FERNLICHT := Color(0.55, 0.44, 0.30)          # erleuchtete Fenster eines Wagens, schwächer als eine Straßenlaterne
const WAGEN_SB := {"datei": "sb_wagen", "neigung": 0.33, "drehzapfen": 2.35}          # Schwebebahn

var achse := PackedVector3Array()
var t0 := 0.0
var leuchtend: Array[MeshInstance3D] = []          # Netze mit Licht im Betrieb (loschwitz.gd)
var _plan := {}
var _neigung := 0.0          # Neigung, für die der Wagenkasten gebaut ist
var _zapfen := 0.0           # Laufwerke vor und hinter der Wagenmitte, auf der Schiene gemessen
var _weg := PackedFloat32Array()          # Schienenweg bis zum Achspunkt i
var _von := 0.0
var _bis := 0.0
var _wagen: Array[Node3D] = []
var _fahrt := -1.0           # Sekunden seit der Abfahrt, < 0: Halt
var _oben := 1               # Wagen, der oben steht oder nach oben fährt
var _takt := -1              # zuletzt gesehene Abfahrt des Tages
var _minute := -1
var _zeiger: Array = []
var _lichter: Array[OmniLight3D] = []
var _fern: Array[MeshInstance3D] = []          # Lichtpunkte der Wagen für Betrachter am Elbufer
var _welt: World
var _gaeste: Array[Node3D] = []          # Fahrgäste, nur während der Betriebszeit
var _ruf := -1.0             # Fahrgast eingestiegen: Sekunden bis zur Abfahrt, < 0 = kein Ruf


func einrichten(datei: String) -> void:
	add_to_group("bergbahn")
	_plan = JSON.parse_string(FileAccess.get_file_as_string(datei))
	t0 = _plan["t0"]
	for p: Array in _plan["achse"]:
		achse.append(Vector3(p[0], p[1], p[2]))
	_weg.append(0.0)
	for i in achse.size() - 1:
		_weg.append(_weg[i] + achse[i].distance_to(achse[i + 1]))
	_von = _weg_bei(_plan["halt_tal"])
	_bis = _weg_bei(_plan["halt_berg"])
	var wg: Dictionary = _plan.get("wagen", WAGEN_SB)
	_neigung = wg["neigung"]
	_zapfen = float(wg["drehzapfen"]) * sqrt(1.0 + _neigung * _neigung)
	var root := (load(Loschwitz.DIR + wg["datei"] + ".glb") as PackedScene).instantiate() as Node3D
	for seite: String in ["links", "rechts"]:
		var netze := {}
		for s: String in ["nah", "mittel", "fern"]:
			netze[s] = (root.get_node("%s_%s" % [seite, s]) as MeshInstance3D).mesh
		var w := Node3D.new()
		w.name = "Wagen_" + seite
		leuchtend.append_array(Loschwitz.stufen(w, netze, Vector3.ZERO, seite, NAH, MITTEL, WEIT))
		add_child(w)
		_wagen.append(w)
	root.free()
	for i in 2:
		_gaeste.append(Mitfahrt.wagen_besetzen(_wagen[i], String(wg["datei"]), i))
	for l: Array in _plan.get("lichter", []):
		var ort := Vector3(l[0], l[1], l[2])
		_licht(self, ort, l[3], l[4])
		if l.size() > 5:          # Straßenlampe: brennt die ganze Nacht und ist wie jede Laterne von weit her zu sehen
			_lichter[-1].set_meta("dauer", true)
			add_child(FarLights.build(PackedVector3Array([ort]), PackedColorArray([Color(1.0, 0.72, 0.42)])))
	for w in _wagen:
		var y := float(_plan.get("wagenlicht", -2.6))
		_licht(w, Vector3(0.0, y, 0.0), 6.5, 0.7)
		var fern := FarLights.build(PackedVector3Array([Vector3(-1.2, y - 0.4, 0.0), Vector3(1.2, y - 0.4, 0.0)]), PackedColorArray([FERNLICHT, FERNLICHT]))
		fern.visible = false
		w.add_child(fern)
		_fern.append(fern)
	_stellen()


func _licht(an: Node3D, ort: Vector3, weite: float, kraft: float) -> void:
	var l := OmniLight3D.new()
	l.position = ort
	l.omni_range = weite
	l.light_energy = kraft
	l.set_meta("kraft", kraft)
	l.light_color = Color(1.0, 0.86, 0.64)
	l.shadow_enabled = false
	l.distance_fade_enabled = true
	l.distance_fade_begin = 110.0
	l.distance_fade_length = 40.0
	l.visible = false
	an.add_child(l)
	_lichter.append(l)


func _beleuchten(jetzt: float) -> void:
	## Licht in Hallen und Wagen, solange die Bahn fährt (halbe Stunde vor der ersten bis zur Ankunft der letzten Fahrt), danach ist es dunkel
	if _welt == null:
		var n := get_parent()
		while n != null and not n is World:
			n = n.get_parent()
		_welt = n as World
	var offen := jetzt > float(_plan["betrieb"][0]) * 3600.0 - 1800.0 and jetzt < float(_plan["betrieb"][1]) * 3600.0 + 900.0
	licht(offen or _fahrt >= 0.0, _welt.night if _welt != null else 0.0)


func licht(an: bool, nacht: float) -> void:
	for n in leuchtend:
		n.set_instance_shader_parameter("betrieb", 1.0 if an else 0.0)
	for l in _lichter:
		l.visible = (an or l.has_meta("dauer")) and nacht > 0.05
		l.light_energy = float(l.get_meta("kraft")) * nacht
	for f in _fern:
		f.visible = an
	for g in _gaeste:
		g.visible = an


func _weg_bei(t: float) -> float:
	var i := clampi(int(t - t0), 0, achse.size() - 2)
	return lerpf(_weg[i], _weg[i + 1], t - t0 - i)


func _punkt(s: float, quer: float) -> Vector3:
	## Punkt auf der Schiene nach Schienenweg, quer zur Achse versetzt. Auf eingleisiger Strecke gilt der Versatz nur in der Ausweiche
	var i := clampi(_weg.bsearch(s) - 1, 1, achse.size() - 3)
	var u := (s - _weg[i]) / (_weg[i + 1] - _weg[i])
	var f := (achse[i + 1] - achse[i - 1]).lerp(achse[i + 2] - achse[i], u)
	f.y = 0.0
	if _plan.has("weichen"):
		var w: Array = _plan["weichen"]
		var t := t0 + i + u
		quer *= smoothstep(float(w[0]), float(w[1]), t) * (1.0 - smoothstep(float(w[2]), float(w[3]), t))
	return achse[i].lerp(achse[i + 1], u) + f.normalized().cross(Vector3.UP) * quer


func _anteil(zeit: float) -> float:
	## Weganteil nach zeit Sekunden: weich anfahren, gleichmäßig fahren, weich bremsen
	var t: float = _plan["fahrzeit"]
	var z := clampf(zeit, 0.0, t)
	var v := 1.0 / (t - RAMPE)
	if z > t - RAMPE:
		return 1.0 - _anteil(t - z)
	if z < RAMPE:
		return v * (z * 0.5 - RAMPE / TAU * sin(PI * z / RAMPE))
	return v * (z - RAMPE * 0.5)


func _stellen() -> void:
	var a := _anteil(_fahrt) if _fahrt >= 0.0 else 1.0
	for i in 2:
		var hinauf := i == _oben
		var s := lerpf(_von, _bis, a if hinauf else 1.0 - a)
		var quer: float = _plan["abstand"] * (-1.0 if i == 0 else 1.0)
		var p := _punkt(s - _zapfen, quer)
		var q := _punkt(s + _zapfen, quer)
		var d := q - p
		var flach := Vector3(d.x, 0.0, d.z)
		var b := Basis.looking_at(flach.normalized())
		_wagen[i].transform = Transform3D(b * Basis(Vector3.RIGHT, atan2(d.y, flach.length()) - atan(_neigung)), (p + q) * 0.5)


func _abfahrt(jetzt: float) -> Vector2:
	## Letzte Abfahrt des Tages vor der Uhrzeit: laufende Nummer und Sekunden seither; Nummer -1 vor der ersten
	var ab: Array = _plan["abfahrt_minuten"]
	var erste: float = float(_plan["betrieb"][0]) * 3600.0
	var letzte: float = float(_plan["betrieb"][1]) * 3600.0
	var nr := -1
	var seit := 1e6
	for h in range(int(_plan["betrieb"][0]), int(_plan["betrieb"][1]) + 1):
		for m: float in ab:
			var z := h * 3600.0 + m * 60.0
			if z < erste or z > letzte or z > jetzt:
				continue
			nr += 1
			seit = jetzt - z
	return Vector2(nr, seit)


# --- Mitfahren (mitfahrt.gd) ------------------------------------------------------------------------------------------

func faehrt() -> bool:
	return _fahrt >= 0.0


## Weganteil der laufenden Fahrt 0..1 und Restzeit in Sekunden
func fortschritt() -> Vector2:
	return Vector2(_anteil(_fahrt), float(_plan["fahrzeit"]) - _fahrt) if _fahrt >= 0.0 else Vector2(1.0, 0.0)


func wagen(i: int) -> Node3D:
	return _wagen[i]


## Steht dieser Wagen oben oder fährt er gerade hinauf?
func oben(i: int) -> bool:
	return i == _oben


func in_betrieb() -> bool:
	var jetzt := fposmod(Timetable.now(), 86400.0) / 3600.0
	return jetzt >= float(_plan["betrieb"][0]) and jetzt <= float(_plan["betrieb"][1])


func betrieb() -> Vector2:
	return Vector2(_plan["betrieb"][0], _plan["betrieb"][1])


## Sitzt ein Fahrgast im Wagen, wartet die Bahn nicht den ganzen Takt ab, sondern fährt nach wenigen Sekunden
func rufen(sekunden: float) -> void:
	if _fahrt < 0.0:
		_ruf = sekunden


func ruf() -> float:
	return _ruf


func _process(delta: float) -> void:
	var jetzt := fposmod(Timetable.now(), 86400.0)
	if _ruf >= 0.0:
		_ruf -= delta
		if _ruf < 0.0 and _fahrt < 0.0:
			_oben = 1 - _oben
			_fahrt = 0.0
	var minute := int(jetzt / 60.0)
	if _fahrt >= 0.0:
		_fahrt += delta
		if _fahrt >= float(_plan["fahrzeit"]):
			_fahrt = -1.0
			_stellen()
	if minute != _minute:
		var sprung := _minute < 0
		_minute = minute
		_uhren(jetzt)
		var ab := _abfahrt(jetzt)
		if sprung:
			# Beim Laden steht die Bahn so, wie sie nach Fahrplan stehen müsste
			_oben = posmod(int(ab.x), 2)
			_fahrt = ab.y if ab.y < float(_plan["fahrzeit"]) else -1.0
			_stellen()
		elif int(ab.x) != _takt and ab.x >= 0.0 and ab.y < 120.0 and _fahrt < 0.0:
			_oben = 1 - _oben
			_fahrt = 0.0
		_takt = int(ab.x)
		_beleuchten(jetzt)
	if _fahrt < 0.0:
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.global_position.distance_squared_to(_wagen[0].position) > WEIT * WEIT:
		return
	_stellen()


func _uhren(jetzt: float) -> void:
	## Zeiger der Stationsuhren, einmal je Spielminute
	if not _plan.get("uhren", true):
		return
	if _zeiger.is_empty():
		for n in get_parent().get_children():
			if not n.is_in_group("bergbahn_uhr"):
				continue
			var r := float(String(n.name).get_slice("_", 2)) * 0.01
			var paar: Array = []
			for z: Array in [[0.60, 0.055], [0.88, 0.036]]:
				var arm := Node3D.new()
				var mi := MeshInstance3D.new()
				var box := BoxMesh.new()
				box.size = Vector3(r * z[1] * 1.6, r * z[0] * 1.15, 0.006)
				box.material = Loschwitz._mats["Schwarz"]
				mi.mesh = box
				mi.position = Vector3(0.0, r * z[0] * 0.43, 0.004)
				mi.visibility_range_end = 70.0
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				arm.add_child(mi)
				n.add_child(arm)
				paar.append(arm)
			_zeiger.append(paar)
	for p: Array in _zeiger:
		(p[0] as Node3D).rotation.z = -TAU * jetzt / 43200.0
		(p[1] as Node3D).rotation.z = -TAU * jetzt / 3600.0
