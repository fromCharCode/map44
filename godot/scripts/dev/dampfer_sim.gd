extends SceneTree
## Entwicklertest ohne Fenster und ohne Stadt: viele Fahrten mit zufälligem Ruder und Telegrafen zwischen den Liegeplätzen, dazu Ablegen und
## Wenden vor jedem Anleger. Gemessen wird, wie tief sich Umrisse überdecken und wie lange ein Schiff am Hindernis nicht vom Fleck kommt.
##   godot --headless --path . -s res://scripts/dev/dampfer_sim.gd -- [Zahl der Zufallsfahrten] [Anfangszahl]

var b: Boats
var rng := RandomNumberGenerator.new()
var tief_alle := {}
var schlimm: Array = []
var haenger := 0
var fahrzeit := 0.0


func _initialize() -> void:
	# zuerst alles übersetzen, was zum Schiffsbetrieb gehört: Fehler darin stehen dann schon im selben Protokoll
	for f: String in ["dampfer_fahrt", "dampfer_deck", "dampfer_maschine", "dampfer_anzeige", "dampfer_gaeste", "dampfer", "boats", "statik_liste", "dev/dampfer_test"]:
		var g := load("res://scripts/%s.gd" % f) as GDScript
		print("SKRIPT %s %s" % [f, "gut" if g and g.can_instantiate() else "FEHLER"])
	b = Boats.new()
	b.setup(11)
	DampferFahrt._hoehen = b.bruecken
	var platz := Node3D.new()
	for q: Dictionary in b.boats:
		q["node"] = platz
		q["jetzt"] = b.lage(q, 8.0 * 3600.0)
	var a := OS.get_cmdline_user_args()
	var zahl := int(a[0]) if a.size() > 0 else 20
	var saat := int(a[1]) if a.size() > 1 else 1
	for q: Dictionary in b.boats:
		if float(q["jetzt"]["s"]) < 22000.0:
			_ablegen(q)
	for key: String in ["dresden", "cosel", "diesbar"]:
		for s0: float in [21080.0, 21160.0, 21240.0, 21300.0, 21360.0, 21430.0]:
			for art in 4:
				_wenden(_schiff(key), s0, art)
	for i in zahl:
		rng.seed = saat + i
		_zufall(_schiff(["dresden", "cosel", "wehlen", "leipzig"][i % 4]), saat + i)
	schlimm.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
	for x: Array in schlimm.slice(0, 12):
		print("TIEF %.2f m  %s" % [x[0], x[1]])
	print("SIM Ende: %.0f min Fahrt, tiefste Überdeckung %.2f m, %d Fahrten über 0,3 m, %d Hänger" % [fahrzeit / 60.0, schlimm[0][0] if not schlimm.is_empty() else 0.0,
			schlimm.filter(func(x: Array) -> bool: return x[0] > 0.3).size(), haenger])
	platz.free()
	quit()


func _schiff(k: String) -> Dictionary:
	for q: Dictionary in b.boats:
		if q["key"] == k:
			return q
	return {}


## Unabhängig von der Rechnung der Fahrt: So tief steckt der Umriss in einem anderen Schiff oder Ponton
func _ueberdeckung(f: DampferFahrt) -> Array:
	var r := [0.0, ""]
	var eigen := DampferFahrt._lage_teile(f.b["key"], f.p, Vector2.from_angle(f.phi))
	for q: Dictionary in b.boats:
		if q == f.b:
			continue
		var l: Dictionary = q["jetzt"]
		var p := b.punkt(l["s"], l["n"])
		if p.distance_to(f.p) > 90.0:
			continue
		var ac := b._richtung(l["s"])
		for t: Array in DampferFahrt._lage_teile(q["key"], p, ac.rotated(l["w"])):
			for e: Array in eigen:
				var k := DampferFahrt._naehe(e, t, 0.0)
				if not k.is_empty() and -float(k[0]) > float(r[0]):
					r = [-float(k[0]), q["key"]]
	for st: Array in f._stege:
		if absf(float(st[0]) - f.s) < 60.0:
			for e: Array in eigen:
				var k := DampferFahrt._naehe(e, [st[1], st[2]], 0.0)
				if not k.is_empty() and -float(k[0]) - float(st[3]) > float(r[0]):
					r = [-float(k[0]) - float(st[3]), "Ponton %.0f" % st[0]]
	return r


var _max := 0.0
var _wo := ""
var _steht := 0.0
var _hang := 0.0
var _merk := Vector3.ZERO
var _kontakt := 0.0
var _was := {}


func _neu() -> void:
	_max = 0.0
	_wo = ""
	_steht = 0.0
	_hang = 0.0
	_kontakt = 0.0
	_was = {}


func _schritt(f: DampferFahrt, lenken: float) -> void:
	for i in 10:
		f.rechnen(0.02, lenken)
		if f.hinweis != "":
			_kontakt += 0.02
			_was[f.hinweis] = true
	fahrzeit += 0.2
	var u := _ueberdeckung(f)
	if u[0] > _max:
		_max = u[0]
		_wo = "%s bei s=%.0f n=%.0f w=%.0f Grad" % [u[1], f.s, f.n, rad_to_deg(f.phi - b._richtung(f.s).angle())]
	if Vector2(_merk.x, _merk.y).distance_to(f.p) > 2.0 or absf(angle_difference(_merk.z, f.phi)) > 0.1 or f.stufe == DampferFahrt.STOPP and lenken == 0.0:
		_merk = Vector3(f.p.x, f.p.y, f.phi)
		_steht = 0.0
	_steht += 0.2
	_hang = maxf(_hang, _steht)


func _fertig(was: String) -> void:
	schlimm.append([_max, was + ": " + _wo])
	if _hang > 60.0:
		haenger += 1
		print("HÄNGT %.0f s: %s, %s" % [_hang, was, str(_was.keys())])


func _fahrt(q: Dictionary, l: Dictionary) -> DampferFahrt:
	var f := DampferFahrt.new()
	f.setup(b, q, l)
	_neu()
	_merk = Vector3(f.p.x, f.p.y, f.phi)
	return f


func _ablegen(q: Dictionary) -> void:
	for art in 5:                                # drei Ruderlagen voraus, zwei zurück
		var lenken: float = [0.0, 0.35, 1.0, 0.0, 0.5][art]
		var voraus := art < 3
		var f := _fahrt(q, q["jetzt"])
		f.ablegen(float(q["heim"]["ufer"]), 1.0 if voraus else -1.0)
		for i in 6:
			f.telegraf(1 if voraus else -1)
		var t := 0.0
		while t < 90.0:
			t += 0.2
			# zur Flussmitte, das ist beim Liegen am linken Ufer mit Bug stromauf Backbord
			_schritt(f, -signf(float(q["heim"]["ufer"])) * lenken if t < 25.0 else 0.0)
		print("ABLEGEN %-9s %s Ruder %.2f: Berührung %.0f s %s, tiefste %.2f m, nach 90 s bei s%+.0f n%+.0f" % [q["key"], "voraus" if voraus else "zurück", lenken, _kontakt, str(_was.keys()), _max, f.s - float(q["heim"]["s"]), f.n - float(q["heim"]["n"])])
		_fertig("Ablegen %s %s %.2f" % [q["key"], "voraus" if voraus else "zurück", lenken])


func _wenden(q: Dictionary, s0: float, art: int) -> void:
	var auf := art % 2 == 0
	var f := _fahrt(q, {"s": s0, "n": 5.0, "w": 0.0 if auf else PI, "vs": 0.5 if auf else -0.5, "vn": 0.0, "vw": 0.0, "fest": false})
	while f.stufe != DampferFahrt.STOPP:
		f.telegraf(signi(DampferFahrt.STOPP - f.stufe))
	var t := 0.0
	var von := cos(f.phi - b._richtung(f.s).angle())
	while t < 900.0 and cos(f.phi - b._richtung(f.s).angle()) * von > -0.96:
		t += 0.2
		_schritt(f, 1.0 if art < 2 else -1.0)
	if t >= 900.0:
		print("NICHT GEWENDET %s ab s=%.0f Art %d" % [q["key"], s0, art])
	_fertig("Wenden %s ab s=%.0f Art %d in %.0f s, Berührung %.0f s" % [q["key"], s0, art, t, _kontakt])


func _zufall(q: Dictionary, nr: int) -> void:
	var auf := rng.randf() < 0.5
	var f := _fahrt(q, {"s": rng.randf_range(21050.0, 21480.0), "n": rng.randf_range(-25.0, 12.0), "w": 0.0 if auf else PI, "vs": 0.5 if auf else -0.5, "vn": 0.0, "vw": 0.0, "fest": false})
	var t := 0.0
	var wechsel := 0.0
	var ruder := 0.0
	while t < 600.0:
		t += 0.2
		if t > wechsel:
			wechsel = t + rng.randf_range(6.0, 45.0)
			ruder = [-1.0, -0.5, 0.0, 0.5, 1.0][rng.randi() % 5]
			var ziel := rng.randi_range(0, 6)
			while f.stufe != ziel:
				f.telegraf(signi(ziel - f.stufe))
		_schritt(f, ruder)
	_fertig("Zufall %d %s" % [nr, q["key"]])
