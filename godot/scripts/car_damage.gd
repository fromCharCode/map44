class_name CarDamage
extends RefCounted
## Schaden eines Fahrzeugs. Diese Klasse sammelt Treffer ein, lässt Verformung (DamageField) und Oberfläche (DamageMask)
## auf einem Arbeitsthread rechnen und verteilt das Ergebnis: Aussehen (DamageLook), Kollisionskörper (DamageShell),
## Bauteile, Scheiben, Leuchten und Mechanik. Angelegt wird das alles erst beim ersten Treffer.
##
## Zwei Eingänge: impact() für einen Stoß, dessen Folge für die Bewegung schon verrechnet ist, und contact() für den
## Aufprall auf ein festes Hindernis, bei dem der Wagen sich über mehrere Physikschritte hineinschiebt (DamageCrush).

const MIN_SPEED := 1.6            # m/s: darunter gibt es nur Schrammen
const PAINT := &"paint"
const FLAT_DROP := 0.075          # m, um die ein platter Reifen zusammensackt (Shader: dmg_flat in damage_core)
const HUB_R := 0.155              # Bremsscheibe: darauf steht die Achse, wenn das Rad fehlt
const NU := 21
const NV := 5
const PLASTIC := [7, 8, 17, 18, 19, 20, 21]

var car: Node3D
var model: Node3D
var file := ""
var parts := {}                   # Bauteilnummer -> {"hp": 0..1, "gone": bool, "c": Vector3}
var total := 0.0                  # 0..1 Gesamtschaden
var front := 0.0                  # Schaden vorn (Motor)
var rear := 0.0
var left := 0.0
var right := 0.0
var glass_level := 0              # 0 heil, 1 Risse, 2 mindestens eine Scheibe zerfallen
var glass_dmg := 0.0
var head_dmg := 0.0               # Anteil ausgefallener Scheinwerfer (0..1)
var lamp := {8: 0.0, 9: 0.0, 10: 0.0, 11: 0.0}      # Schaden je Leuchte: vorn links/rechts, hinten links/rechts
var wheel_dmg := {"FL": 0.0, "FR": 0.0, "RL": 0.0, "RR": 0.0}
var wheel_lost := {"FL": false, "FR": false, "RL": false, "RR": false}
const HEAVY := 5000.0             # ab dieser Masse (kg) zählt ein Fahrzeug als Bus oder Lkw
# Steifigkeit gegenüber einem Pkw (= 1): Busse und Lkw mit steifem Rahmen, Bahnen mit durchgehendem Wagenkasten. Die Werte sind
# geschätzt und nicht gemessen. Beurteilt werden sie am Eindruck: 50 km/h deutlich schlimmer als 30, der Pkw stärker als der Bus.
# Bestätigt an: shots/schaden/b5g_bus_seite50_nah.jpg und b5g_bahn_seite50_schraeg.jpg (50 km/h), dazu 30 km/h aus demselben Lauf
const HARD_BUS := 2.2
const HARD_TRAM := 3.0
const GLIDE := 0.35               # Reibwert der Karosserie an Wand und Blech (geschätzt). Ohne eigenen Wert klebte der Wagen an Mauern
var hard := 1.0
var wheel_pos := {}               # k -> Vector3 (Fahrzeug-Koordinaten)
var wheel_off := {"FL": Vector3.ZERO, "FR": Vector3.ZERO, "RL": Vector3.ZERO, "RR": Vector3.ZERO}   # Versatz der Radmitte

var field := DamageField.new()
var mask := DamageMask.new()
var look := DamageLook.new()
var shell := DamageShell.new()
var hinges := DamageParts.new()
var mech := DamageMech.new()
var sound := DamageSound.new()
var crush: DamageCrush
var last_depth := 0.0             # Eindringtiefe des letzten Treffers (m), für Anzeige und Prüfstand
var last_ms := 0.0                # Rechenzeit des letzten Treffers auf dem Arbeitsthread
var cost := {}                    # Hauptthread je Teilschritt, längste Dauer in ms (Prüfstand)
var on_change := Callable()       # wird nach jedem ausgewerteten Treffer aufgerufen

var _ready := false
var _ids := false                 # Netz mit Bauteilnummern vorhanden
var _meta := {}
var _ticker: Ticker
var _jobs: Array = []
static var _vorlauf := 0         # 1 = die erste Verformung überhaupt wird gerechnet, solange allein (siehe parallel.gd), 2 = vorbei
var _late: Array = []             # Treffer, die auf Rechenzeit warten (Argumente von strike)
var _task := -1
var _out := {}
var _cur := {}
var _pending: Array = []          # Kontakte aus dem Physikschritt
var _scr_ops: Array = []          # noch nicht gezeichnete Kratzbahn
var _scr_d := 0.0                 # Weg seit dem letzten Strich (m)
var _scr_run := 0.0               # Weg der ganzen Schramme (m)
var _scr_t := -1000
var _scr_fx := 0
var _scr_side := ""
var _todo: Array[Callable] = []   # offene Schritte nach einem Ergebnis
var _mix := 1.0
var _judged := true               # Folgen des laufenden Treffers (Haube, Knicke, Scheiben) stehen fest
var _burn := 0.0
var _was := PackedFloat32Array()  # Scheibenschaden vor dem Treffer
var _flag := PackedVector4Array()
var _part := PackedVector4Array()
var _pane := PackedVector4Array()
var _hood := Vector4(0, 0.5, 0, 0)
var _hood_new := Vector4(0, 0.5, 0, 0)
var _lid := Vector4(0, 0.5, 0, 0)
var _lid_new := Vector4(0, 0.5, 0, 0)
var _kinks: Array = []            # Knicklinien schwerer Treffer, siehe _crease()
var _calm := 0.0
var _calm_new := 0.0
var _rip := PackedVector4Array([Vector4.ZERO, Vector4.ZERO])      # Einrisse der Haubenkante: x, z der Kante, Länge, halbe Breite
var _lamp_on := Vector4.ONE       # Helligkeit der vier Leuchten, siehe _flicker()
var _shed: Array[String] = []     # abgerissene Räder, die noch als Körper erzeugt werden müssen
var _feet := PackedVector3Array() # tiefste Punkte der Hülle, sie tragen den Wagen, wo die Räder es nicht mehr tun
var _feet_t := 0.0
var _tail: Node3D                 # Nachläufer hinter dem Gelenk (Gelenkbus, Sattelzug)
var _windows: Array = []          # Busscheiben, siehe DamageLook.bus_panes()
var _box := PackedVector4Array()
var _coat: Array = []             # Netze und Materialien, die im nächsten Bild noch zu tauschen sind
var _fine := DamageFine.new()     # feineres Netz an der Trefferstelle von Bus, Bahn und Lkw
var _fine_from := 0               # seit wann der Schaden auf das feinere Netz wartet (ms)
var _hit_from := -1               # Zeitpunkt des ältesten Treffers, der noch nicht ganz zu sehen ist (ms)
var _model_key := ""              # Name des Modells in glass_bus.json
var _crumbs: Array = []           # [Ort im Wagen, Fläche] frisch zerfallener Busscheiben
var _rng := RandomNumberGenerator.new()
var _held := 0                    # Bilder, die dieser Wagen schon auf Rechenzeit wartet

const KINKS := 8                  # Platz im Shader (DMG_KINKS)
const HOLD := 12                  # so viele Bilder darf ein Schritt höchstens warten
const FINE_WAIT := 300            # so lange wartet der Schaden an Bus und Bahn höchstens auf das feinere Netz (ms), Funken und Staub verdecken es
const STEP := 500                 # µs, so lange dauert ein größerer Schritt höchstens (Treffer annehmen, Bauteile bewerten)
const AIR := 0.10                 # Luft zum Gegner im Augenblick des Kontakts (m), etwa ein Physikschritt bei 35 km/h

static var budget := 1000         # µs je Bild für alle beschädigten Fahrzeuge zusammen
static var spent := 0             # davon im laufenden Bild verbraucht
static var _spent_in := -1


## Passt in diesem Bild noch ein größerer Schritt hinein? Bei einem Massenunfall addieren sich sonst die Schritte aller Beteiligten
static func room() -> bool:
	var f := Engine.get_process_frames()
	if f != _spent_in:
		_spent_in = f
		spent = 0
	return spent + STEP <= budget


static func _spend(t0: int) -> void:
	room()
	spent += Time.get_ticks_usec() - t0


## Hängt am Wagen und gibt Bild- und Physiktakt weiter. So braucht kein Fahrzeugskript einen eigenen Aufruf.
class Ticker extends Node:
	var dmg: CarDamage

	func _process(delta: float) -> void:
		var t0 := Time.get_ticks_usec()
		dmg._tick(delta)
		CarDamage._spend(t0)

	func _physics_process(delta: float) -> void:
		var t0 := Time.get_ticks_usec()
		dmg._phys(delta)
		CarDamage._spend(t0)


## Beim Laden der Stadt nacheinander alles bereitlegen, was der erste Treffer braucht: Netze, Effekte und die übersetzten
## Shader. Später hält der Knoten die Schadensfassungen der Autos in der Nähe des Spielers bereit.
class Warmup extends Node:
	var dmg: CarDamage
	var step := 0
	var t := 0.0
	var show: Node3D
	var _last := 0
	var _worst := 0

	func _process(delta: float) -> void:
		var now := Time.get_ticks_msec()
		if step in [2, 3] and _last > 0:
			_worst = maxi(_worst, now - _last)
		_last = now
		match step:
			0:
				if DamageLook.ready_for(dmg.file):
					DamageLook.pin = dmg.file
					DamageLook.model_set(dmg.file)
					step = 1
			1:
				DamageLook.big()
				DamageFx.of(dmg.car).warm()
				step = 2
			2:
				# einmal mit allen Schadensmaterialien zeichnen, winzig unter der Straße: danach sind sie übersetzt
				show = DamageLook.sample(dmg.model, DamageLook.model_set(dmg.file))
				if show != null:
					dmg.car.add_child(show)
					show.position = Vector3(0, -0.6, 0)
					show.scale = Vector3.ONE * 0.01
				t = 0.0
				step = 3
			3:
				t += delta
				if t > 1.0:
					if show != null:
						show.queue_free()
					t = 0.0
					step = 4
					if _worst > 400 and OS.is_debug_build():
						# Übersetzt Metal die Schadensshader zum ersten Mal, steht das Bild. Das darf nur beim Laden geschehen
						print("SCHADEN: Shader beim Laden vorbereitet, längstes Bild %d ms, fertig %d ms nach dem Start" % [_worst, now])
			4:
				t += delta
				if dmg.car.global_transform.basis.y.y < 0.4 and not dmg._ready:
					dmg.tumble()                     # Überschlag ohne vorherigen Treffer
				if t > 0.5:
					t = 0.0
					_near()

	func _near() -> void:
		var q := PhysicsShapeQueryParameters3D.new()
		var s := SphereShape3D.new()
		s.radius = 28.0
		q.shape = s
		q.transform = dmg.car.global_transform
		q.collision_mask = 4
		for h in dmg.car.get_world_3d().direct_space_state.intersect_shape(q, 24):
			var o: Object = h["collider"]
			if o == null:
				continue
			if "model_file" in o:
				DamageLook.ready_for(String(o.get("model_file")))
			elif o is StaticBody3D:
				# geparkte Autos: eine Kachel ist ein Körper, das Modell steht an der einzelnen Form (parked_cars.gd)
				var b := o as StaticBody3D
				var n := b.shape_owner_get_owner(b.shape_find_owner(int(h["shape"]))) as Node
				if n != null and n.has_meta("pk"):
					DamageLook.ready_for(String(n.get_meta("pk")[0][0]))


func setup(c: Node3D, p_model: Node3D, wheel_locals: Dictionary) -> void:
	car = c
	model = p_model
	wheel_pos = wheel_locals.duplicate()
	if wheel_pos.is_empty():
		for k in wheel_dmg:
			var n := model.find_child("Wheel_" + k, true, false) as Node3D
			if n != null:
				wheel_pos[k] = n.position
	_tail = model.find_child("Rear", true, false) as Node3D
	mech.dmg = self                       # Haftung und Leistung werden auch am heilen Wagen abgefragt
	if c is PlayerCar:
		file = PlayerCar.MODEL_FILE
	elif "model_file" in c:
		file = String(c.get("model_file"))
	_rng.seed = hash(file) + int(c.get_instance_id() % 9973)
	if c is PlayerCar:
		var w := Warmup.new()
		w.dmg = self
		c.add_child(w)


func _notification(what: int) -> void:
	# der Arbeitsthread rechnet noch mit den Feldern dieses Objekts
	if what == NOTIFICATION_PREDELETE and _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)


func _ensure() -> void:
	if _ready:
		return
	var t0 := Time.get_ticks_usec()
	_ready = true
	var st := DamageLook.model_set(file)
	if not st.is_empty() and not DamageLook.fits(model, st["meta"]):
		push_warning("Schadensfassung von %s ist veraltet, bitte tools/damage/build.py laufen lassen" % file)
		st = {}
	_time("a_modell", t0)
	_ids = not st.is_empty()
	var lo := Vector3(-0.95, 0.15, -2.3)
	var hi := Vector3(0.95, 1.5, 2.3)
	var hull := {}
	if _ids:
		_meta = st["meta"]
		lo = Vector3(_meta["lo"][0], _meta["lo"][1], _meta["lo"][2])
		hi = Vector3(_meta["hi"][0], _meta["hi"][1], _meta["hi"][2])
		hull = _meta["hull"]
	else:
		var box := _model_box()
		lo = box.position
		hi = box.end
		# der Quader reicht bis zu den Außenspiegeln, die Wand steht bei Bus und Bahn 30 bis 40 cm weiter innen
		hull = DamageLook.skin(model)
		_model_key = DamageLook.key_of(model)
		if hull.is_empty():
			hull = _box_hull(lo, hi)
	field.setup(lo, hi, hull)
	mask.setup(field.lo, field.size, not (car is PlayerCar))
	_time("a_raster", t0)
	var seed := _rng.randf()
	_coat = [st, seed]
	_flag.resize(DamageLook.NPARTS)
	_pane.resize(DamageLook.NPANES)
	_was = PackedFloat32Array()
	_was.resize(DamageLook.NPANES)
	_burn = 0.0
	_part.resize(DamageLook.NPARTS * 3)
	parts.clear()
	for i in DamageLook.NPARTS:
		_set_xf(i, Transform3D.IDENTITY)
		var p: Dictionary = _meta.get("parts", {}).get(str(i), {})
		if not p.is_empty():
			var a := Vector3(p["lo"][0], p["lo"][1], p["lo"][2])
			var b := Vector3(p["hi"][0], p["hi"][1], p["hi"][2])
			parts[i] = {"hp": 1.0, "gone": false, "c": (a + b) * 0.5, "lo": a, "hi": b}
			var pts := PackedVector3Array()
			for q: Array in p.get("pts", []):
				pts.append(Vector3(q[0], q[1], q[2]))
			parts[i]["pts"] = pts
	for i in DamageLook.NPANES:
		var p: Dictionary = _meta.get("panes", {}).get(str(i), {})
		if not p.is_empty():
			_pane[i] = Vector4(p["c"][0], p["c"][1], p["c"][2], 0.0)
	_push()
	if body() != null:
		shell.setup(body())
	_time("a_koerper", t0)
	if not _ids:
		_windows = DamageLook.bus_panes(file)
		if not _windows.is_empty():
			_box.resize(8)
			_box.fill(Vector4.ZERO)
			_box[0].w = 1.0
	hinges.setup(self)
	mech.setup(self)
	mech.on_blast = _blast
	_ticker = Ticker.new()
	_ticker.dmg = self
	_ticker.process_physics_priority = 10              # nach dem Fahrwerk des Wagens
	car.add_child(_ticker)
	_time("anlegen", t0)


## Netze und Materialien tauschen. Das geschieht erst im Bild nach dem Aufprall: bis die Verformung gerechnet ist, sieht der
## Wagen ohnehin noch heil aus, und der Physikschritt bleibt kurz.
func _dress() -> void:
	var t0 := Time.get_ticks_usec()
	look.attach(model, _coat[0], field, _coat[1])
	_coat = []
	_push()
	if not _box.is_empty():
		look.put("dmg_box", _box)
	_time("a_aussehen", t0)


func _model_box() -> AABB:
	var out := AABB()
	var first := true
	for mi in DamageLook.pieces(model):
		if String(mi.name).begins_with("Wheel"):
			continue
		var b := _straight(mi) * mi.mesh.get_aabb()
		out = b if first else out.merge(b)
		first = false
	return out


## Lage eines Knotens im Modell bei gestrecktem Zug. Gelenkbus und Sattelzug knicken am Knoten „Rear“; Verschiebungsgitter und
## Shader rechnen in der gestreckten Lage, so wie das Modell gebaut ist
func _straight(n: Node3D) -> Transform3D:
	var out := Transform3D.IDENTITY
	var up: Node = n
	while up != model and up is Node3D:
		var t := (up as Node3D).transform
		if up.name == &"Rear" or up.name == &"Bellows":
			t.basis = Basis()
		out = t * out
		up = up.get_parent()
	return out


## Umrechnung von der Welt in die gestreckte Lage des Modells für einen Treffer an dieser Stelle (Weltkoordinaten)
func frame(at: Vector3) -> Transform3D:
	var inv := model.global_transform.affine_inverse()
	if _tail == null:
		return inv
	var q := inv * at
	var rest := _straight(_tail)
	if q.z <= rest.origin.z and absf(q.x) < 1.6:
		return inv                                       # an der Haut des Vorderwagens; innen am Knick überdecken sich beide Teile
	var f := rest * _tail.global_transform.affine_inverse()
	return f if (f * at).z > rest.origin.z else inv


## Gegenrichtung: von der gestreckten Lage an dieser Stelle in die Welt
func _world(p: Vector3) -> Transform3D:
	if _tail == null:
		return model.global_transform
	var rest := _straight(_tail)
	return _tail.global_transform * rest.affine_inverse() if p.z > rest.origin.z else model.global_transform


## Ersatz für Modelle ohne vermessene Hülle: der umschließende Quader
static func _box_hull(lo: Vector3, hi: Vector3) -> Dictionary:
	var out := {}
	for k in DamageField.SIDES:
		var s: Array = DamageField.SIDES[k]
		var d := PackedFloat32Array()
		d.resize(16)
		d.fill(lo[s[0]] if float(s[1]) > 0.0 else hi[s[0]])
		out[k] = {"nu": 4, "nv": 4, "u0": lo[s[2]], "u1": hi[s[2]], "v0": lo[s[3]], "v1": hi[s[3]], "d": d}
	return out


func _set_xf(i: int, t: Transform3D) -> void:
	for r in 3:
		_part[i * 3 + r] = Vector4(t.basis.x[r], t.basis.y[r], t.basis.z[r], t.origin[r])


## Fahrzeug als Physikkörper: der Spielerwagen selbst oder das Wrack, an dem das Modell gerade hängt
func body() -> RigidBody3D:
	if car is RigidBody3D:
		return car as RigidBody3D
	return model.get_parent() as RigidBody3D


## Das Modell hängt an einem neuen Körper (Verkehrsauto wird zum Wrack): eingedrückte Kollisionsform mitnehmen
func rebody() -> void:
	if _ready and body() != null:
		shell.move_to(body())


## Schaden eines Bahnabschnitts, beim ersten Treffer angelegt und am Körper gemerkt
static func of_tram(b: AnimatableBody3D) -> CarDamage:
	if b.has_meta("schaden"):
		return b.get_meta("schaden")
	var d := CarDamage.new()
	var m: Node3D = null
	for c in b.get_children():
		if c is Node3D and not (c is CollisionShape3D):
			m = c as Node3D
			break
	d.setup(b, m, {})
	d.hard = HARD_TRAM
	b.set_meta("schaden", d)
	return d


## Steifigkeit eines Gegners
static func hard_of(o: Object) -> float:
	if o is AICar:
		return HARD_BUS if (o as AICar).mass_kg() > HEAVY else 1.0
	return HARD_TRAM if o is AnimatableBody3D else 1.0


## Stoßrichtung zwischen zwei Fahrzeugen, waagerecht vom Gegner zu mir: die Normale der getroffenen Fläche. Die Linie durch beide
## Mitten (mid) taugt dafür nicht. Weit neben der Mitte zeigt sie am Fahrzeug entlang: Ein Bus bekam die Beule am Heck statt in
## der Wand, und wer ein stehendes Auto nur streifte, hatte einen Frontschaden
static func push_dir(state: PhysicsDirectBodyState3D, i: int, mid: Vector3) -> Vector3:
	var n := state.get_contact_local_normal(i)
	n.y = 0.0
	if n.length() < 0.3:
		mid.y = 0.0
		return mid.normalized()
	n = n.normalized()
	return n if n.dot(state.transform.origin - state.get_contact_collider_position(i)) >= 0.0 else -n


## Stoß zwischen zwei Fahrzeugen in der Ebene, bezogen auf die Mitte der berührten Breite: Der erste gemeldete Kontaktpunkt liegt
## zufällig an einem Ende, bei halber Überdeckung bliebe der Wagen damit gerade. v1, w1: eigene Bewegung vor dem Kontakt; mid2, v2,
## m2: Mitte, Geschwindigkeit und Masse des Gegners. Rückgabe: Richtung n zu mir, Angriffspunkt at, Annäherung v dort, wirksame
## Masse m (außermittig weicht der Wagen durch Drehung aus, das Blech bekommt weniger ab), Drehrate je Stoßeinheit für beide
static func push(state: PhysicsDirectBodyState3D, i: int, rb: RigidBody3D, v1: Vector3, w1: Vector3, mid2: Vector3, v2: Vector3, m2: float) -> Dictionary:
	var com := state.transform * rb.center_of_mass
	var n := push_dir(state, i, com - mid2)
	if n.length() < 0.5:
		return {}
	var at := state.get_contact_collider_position(i)
	var along := Vector3(-n.z, 0.0, n.x)
	var lo := at.dot(along)
	var hi := lo
	for j in state.get_contact_count():
		if state.get_contact_collider_id(j) == state.get_contact_collider_id(i) and absf(state.get_contact_local_normal(j).dot(n)) > 0.7:
			var s := state.get_contact_collider_position(j).dot(along)
			lo = minf(lo, s)
			hi = maxf(hi, s)
	at += along * ((lo + hi) * 0.5 - at.dot(along))
	var r1 := at - com
	var r2 := at - mid2
	r1.y = 0.0
	r2.y = 0.0
	var k1 := r1.cross(n).y
	var k2 := r2.cross(n).y if m2 < HEAVY else 0.0          # Bus und Lkw bleiben stehen
	var i1 := DamageCrush.yaw_inertia(rb)
	var i2 := m2 * (4.5 * 4.5 + 1.8 * 1.8) / 12.0
	return {"n": n, "at": at, "v": (v2 - v1 - w1.cross(r1)).dot(n), "m": 1.0 / (1.0 / rb.mass + k1 * k1 / i1 + 1.0 / m2 + k2 * k2 / i2),
		"spin1": k1 / i1, "spin2": -k2 / i2}


## Eigene Bewegung nach dem Stoß p (aus push) mit der Stärke j setzen. Der Löser hat gegen einen unbeweglichen Körper gerechnet, von
## ihm bleibt nur die Reibung längs der Fläche, soweit sie zu j passt
static func bounce(state: PhysicsDirectBodyState3D, rb: RigidBody3D, v1: Vector3, w1: Vector3, p: Dictionary, j: float) -> void:
	var n: Vector3 = p["n"]
	var along := Vector3(-n.z, 0.0, n.x)
	var lv := state.linear_velocity
	var rub := clampf((lv - v1).dot(along) * rb.mass, -GLIDE * j, GLIDE * j)
	var v := v1 + (n * j + along * rub) / rb.mass
	v.y = lv.y
	state.linear_velocity = v
	var r: Vector3 = p["at"] - state.transform * rb.center_of_mass
	r.y = 0.0
	state.angular_velocity.y = w1.y + float(p["spin1"]) * j + r.cross(along).y * rub / DamageCrush.yaw_inertia(rb)


static var _pushes: Array = []           # [Weltpunkt, wirksame Masse, Uhr in ms] der letzten Stöße


## Wirksame Masse eines Stoßes für den Gegner merken: player_impact() und knock() übergeben nur dessen Geschwindigkeitsänderung
static func note(at: Vector3, m: float) -> void:
	_pushes.append([at, m, Time.get_ticks_msec()])
	if _pushes.size() > 8:
		_pushes.pop_front()


## Gemerkte wirksame Masse eines Stoßes an dieser Stelle, sonst der übergebene Ersatzwert
static func noted(at: Vector3, other: float) -> float:
	var best := other
	var near := 2.5
	for e in _pushes:
		var d := (e[0] as Vector3).distance_to(at)
		if d < near and Time.get_ticks_msec() - int(e[2]) < 300:
			near = d
			best = e[1]
	return best


## Lackfarbe eines Gegners, sie bleibt als Abrieb zurück
static func paint_of(o: Object) -> Color:
	var root := o as Node
	if root == null:
		return Color(0.42, 0.41, 0.39)
	if o is AICar and (o as AICar).model_root != null:
		root = (o as AICar).model_root
	var b := root.find_child("Body", true, false) as MeshInstance3D
	if b != null and b.mesh != null:
		for i in b.mesh.get_surface_count():
			var m := b.get_active_material(i) as ShaderMaterial
			if m != null:
				var c: Variant = m.get_shader_parameter(PAINT)
				if c is Color:
					return c
	return Color(0.42, 0.41, 0.39)


func set_part_xf(i: int, t: Transform3D) -> void:
	_set_xf(i, t)
	# Scheiben und Leuchten tragen die Nummer ihres Bauteils, Spiegel und Schilder an der Tür schwingen mit
	for k in {3: [13], 4: [14], 7: [15, 17], 2: [16]}.get(i, []):
		if parts.has(k) and hinges.state.has(k) and hinges.state[k]["s"] == DamageParts.FIX:
			_set_xf(k, t)


func hide_part(i: int) -> void:
	parts[i]["gone"] = true
	_flag[i].x = 1.0
	look.put("dmg_flag", _flag)
	if i == 13 or i == 14:
		_view_glass(i, true)


## Spiegelglas der Fahrersicht (CarCockpit) ausblenden oder wieder zeigen. Es sitzt starr am heilen Platz des Spiegels
func _view_glass(i: int, lost: bool) -> void:
	var cp: Object = car.get("cockpit") if car is PlayerCar else null
	if cp != null and cp.has_method("mirror_lost"):
		cp.call("mirror_lost", "L" if i == 13 else "R", lost)


## Scheibe an einer Stelle reißen lassen; at = Null nimmt eine zufällige Stelle
func crack(pane: int, at: Vector3, amount: float) -> void:
	var p := _pane[pane]
	if p.w >= amount:
		return
	if p.w < 0.01 and at != Vector3.ZERO:
		p = Vector4(at.x, at.y, at.z, 0.0)
	p.w = amount
	_pane[pane] = p
	glass_level = maxi(glass_level, 2 if amount >= 1.0 and pane != 0 else 1)
	look.put("dmg_pane", _pane)


func wheel_node(k: String) -> Node3D:
	return model.find_child("Wheel_" + k, true, false) as Node3D


## Wo Rauch und Flammen austreten: vordere Haubenkante, mit der Verformung mitgewandert
func engine_point() -> Vector3:
	var p := Vector3(0, float(_meta.get("hood_y0", 0.85)) + 0.02, lerpf(float(_meta.get("hood_front", -1.9)), float(_meta.get("hood_rear", -0.9)), 0.22))
	return p + field.at(p) * 0.8 + Vector3(0, _hood_new.x * 0.55, 0)


## Wie weit der Wagen von selbst zur Seite zieht (rad am Lenkrad, positiv = links): verbogene Aufhängung, platter Reifen,
## fehlendes Rad. Nimmt mit dem Tempo ab, sonst wäre er auf der Landstraße nicht mehr zu halten.
func pull(speed: float) -> float:
	if not _ready:
		return 0.0
	var p := 0.07 * (float(wheel_dmg["FL"]) - float(wheel_dmg["FR"])) + 0.030 * (float(mech.tyre["FL"]) - float(mech.tyre["FR"])) + 0.010 * (float(mech.tyre["RL"]) - float(mech.tyre["RR"]))
	p += 0.05 * (float(wheel_lost["FL"]) - float(wheel_lost["FR"])) + 0.012 * (left - right)
	return p / (1.0 + pow(speed / 13.0, 2.0))


## Helligkeit einer Leuchte (8 VL, 9 VR, 10 HL, 11 HR) mit Ausfall und Wackelkontakt, 0..1
func lamp_light(i: int) -> float:
	return _lamp_on[i - 8]


## Wackelkontakt: angeschlagene Leuchten gehen in Schüben kurz aus, dazwischen brennen sie ruhig
func _flicker() -> void:
	var now := Time.get_ticks_msec() * 0.001
	var v := Vector4.ONE
	for i in 4:
		var w: float = lamp[8 + i]
		if w > 0.6:
			v[i] = 0.0
		elif w > 0.25:
			var burst := sin(now * 0.9 + i * 2.1) + sin(now * 2.3 + i * 4.7) > 0.7
			if burst and _rng.randf() < 0.5:
				v[i] = _rng.randf_range(0.0, 0.6)
			elif burst:
				v[i] = _lamp_on[i]
	if v != _lamp_on:
		_lamp_on = v
		look.put("dmg_lamp", v)


## Abgerissenes Rad als eigener Körper: rollt davon und bleibt irgendwo liegen
func _shed_wheel(k: String) -> void:
	var node := wheel_node(k)
	if node == null or not car.is_inside_tree():
		return
	var b := body()
	var v := b.linear_velocity if b != null else Vector3.ZERO
	var side := model.global_transform.basis.x * (-1.0 if k.ends_with("L") else 1.0)
	var c := DamageDebris.add_wheel(car.get_parent(), node, v * 0.8 + side * _rng.randf_range(1.0, 2.6) + Vector3.UP * _rng.randf_range(0.4, 1.6), model.global_transform.basis.x * (-v.length() / 0.33), get_instance_id())
	if car is CollisionObject3D:
		c.add_collision_exception_with(car as CollisionObject3D)
	DamageSound.shot(DamageFx.of(car), "leicht", node.global_position, 0.8, 0.8)


## Verpuffung nach langem Brand: Hauben und Türen fliegen auf, alle Scheiben sind weg, der Wagen macht einen Satz.
## Personen sind davon nicht betroffen.
func _blast() -> void:
	if not car.is_inside_tree():
		return
	_ensure()
	var fx := DamageFx.of(car)
	var at := model.global_transform * engine_point()
	fx.blast(at)
	DamageSound.shot(fx, "schwer", at, 1.5, 0.45)
	DamageSound.shot(fx, "glas", at, 1.1, 0.8)
	for i in DamageLook.NPANES:
		var pd: Dictionary = _meta.get("panes", {}).get(str(i), {})
		if pd.is_empty() or _pane[i].w >= 1.0:
			continue
		_pane[i].w = 1.0
		_was[i] = 1.0
		if i < 8:
			fx.glass(model.global_transform * Vector3(pd["c"][0], pd["c"][1], pd["c"][2]), Vector3.ZERO, float(pd["area"]))
		if lamp.has(i):
			lamp[i] = 1.0
	glass_level = 2
	head_dmg = 1.0
	for i in [1, 2]:
		if hinges.state.has(i):
			hinges.drop(i, 34.0)
	for i in [3, 4, 5, 6]:
		if parts.has(i) and not bool(parts[i]["gone"]):
			parts[i]["hp"] = minf(float(parts[i]["hp"]), 0.35)
	hinges.judge(12.0)
	_push()
	var b := body()
	if b != null:
		b.apply_impulse(Vector3.UP * b.mass * 2.4, model.global_transform.basis * Vector3(_rng.randf_range(-0.5, 0.5), 0.0, -0.9))
	if on_change.is_valid():
		on_change.call()


## Brandherd im heilen Wagen: Mitte des Motorraums unter der Haube
func seat() -> Vector3:
	return Vector3(0, float(_meta.get("hood_y0", 0.85)), lerpf(float(_meta.get("hood_front", -1.9)), float(_meta.get("hood_rear", -0.9)), 0.42))


## Wie weit der Brand an dieser Stelle (Lage im heilen Wagen) ist: 0 unberührt, 1 verbrannt. Gleiche Reichweite wie
## dmg_char() im Shader, damit Scheiben und Reifen platzen, wenn der verkohlte Lack bei ihnen ankommt
func scorch(p: Vector3) -> float:
	if _burn < 0.01:
		return 0.0
	var d := (p - seat()) / _burn_scale()
	d *= Vector3(0.95, 0.55 if d.y > 0.0 else 1.30, 0.80 if d.z > 0.0 else 1.0)
	var reach := 0.22 + 3.5 * _burn
	return 1.0 - smoothstep(reach * 0.78, reach * 0.94, d.length())


func _burn_scale() -> float:
	return maxf(field.size.z / 5.4, 1.0)            # lange Wagen (Busse) brauchen mehr Weg bis zum Heck


## Spalte, aus denen ein Motorraumbrand austritt, vom Brandherd nach außen geordnet: Haubenkanten, Windlauf, Grill; ohne Haube
## auch der offene Motorraum. Lage im verformten Wagen
func fire_gaps() -> PackedVector3Array:
	var out := PackedVector3Array()
	if not _ids:
		for i in 6:
			out.append(engine_point() + Vector3((i % 3 - 1) * 0.35, 0.0, 0.12 * (i / 3)))
		return out
	var zf: float = _meta["hood_front"]
	var zr: float = _meta["hood_rear"]
	var y0: float = _meta["hood_y0"]
	var y1: float = _meta["hood_y1"]
	var l: Array[Vector3] = []
	for x in [-0.50, -0.30, -0.10, 0.10, 0.30, 0.50]:
		l.append(Vector3(x, y0 - 0.02, zf + 0.05))
	for sx in [-1.0, 1.0]:
		for t in [0.25, 0.50, 0.75]:
			l.append(Vector3(sx * 0.62, lerpf(y0, y1, t) - 0.03, lerpf(zf, zr, t)))
		l.append(Vector3(sx * 0.40, y1 - 0.02, zr - 0.02))
		l.append(Vector3(sx * 0.24, y0 - 0.24, zf - 0.02))
		l.append(Vector3(sx * (float(_meta["half_width"]) - 0.02), 2.0 * float(_meta["wheel_r"]) - 0.04, float(_meta["axle_f"]) + 0.05))      # Radhaus, das Feuer schlägt oben am Reifen heraus
	if parts.has(1) and bool(parts[1]["gone"]):
		for x in [-0.32, 0.0, 0.32]:
			l.append(Vector3(x, y0 - 0.14, lerpf(zf, zr, 0.35)))
			l.append(Vector3(x, y1 - 0.18, lerpf(zf, zr, 0.68)))
	var c := seat()
	l.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(c) < b.distance_squared_to(c))
	for p in l:
		out.append(p + field.at(p) * 0.8)
	return out


## Brandschaden 0..1. Lack und Kunststoff färbt der Shader, hier folgen Scheiben, Leuchten und Reifen
func set_burn(v: float) -> void:
	if absf(v - _burn) < 0.004 and (v == 0.0) == (_burn == 0.0):
		return
	_burn = v
	var c := seat()
	look.put("dmg_seat", Vector4(c.x, c.y, c.z, _burn_scale()))
	look.put("dmg_burn", v)
	if v < 0.01 or not car.is_inside_tree():
		return
	for k in wheel_pos:
		if bool(wheel_lost.get(k, false)):
			continue
		var w := scorch(wheel_pos[k])
		if w > 0.02:
			look.char_wheel(wheel_node(k), w, wheel_radius(k))
			if w > 0.75:
				mech.burst(k)
	if not _ids:
		return
	for i in 12:
		var pd: Dictionary = _meta.get("panes", {}).get(str(i), {})
		if pd.is_empty():
			continue
		var at := Vector3(pd["c"][0], pd["c"][1], pd["c"][2])
		var w := scorch(at)
		if i >= 8:
			lamp[i] = maxf(float(lamp[i]), w)
		elif i == 0 and w > 0.3:
			crack(0, at + Vector3(_rng.randf_range(-0.3, 0.3), -0.12, 0.0), 0.4 + 0.5 * w)      # Verbundglas reißt in der Hitze, die Folie hält
		elif i > 0 and w > 0.6 and _pane[i].w < 1.0:
			crack(i, Vector3.ZERO, 1.0)
			_was[i] = 1.0
			DamageFx.of(car).glass(model.global_transform * at, Vector3.ZERO, float(pd["area"]))
			mech.events.append(["glas", 0.6])
	head_dmg = 0.5 * (smoothstep(0.5, 0.6, lamp[8]) + smoothstep(0.5, 0.6, lamp[9]))


func wheel_radius(k: String) -> float:
	var p: Vector3 = wheel_pos.get(k, Vector3.ZERO)
	return clampf(p.y, 0.24, 0.55) if p.y > 0.0 else 0.345


## So viel tiefer steht die Radmitte über der Straße, wenn der Reifen platt ist (m)
func flat_drop(k: String) -> float:
	return FLAT_DROP * float(mech.tyre[k])


## Radstellung nach einem Treffer: Versatz, Sturz und Vorspur aus der Verformung an der Radmitte
func pose_wheel(k: String, node: Node3D) -> void:
	var d: Vector3 = wheel_off[k]
	if d == Vector3.ZERO:
		return
	var sx := -1.0 if k.ends_with("L") else 1.0
	var tilt := clampf(-sx * d.length() * 0.55, -0.28, 0.28)
	# das schräge Rad steht auf einer Laufflächenkante: um diesen Betrag anheben, sonst schneidet sie in die Straße
	var r := wheel_radius(k)
	node.position += Vector3(d.x * 0.6, r * cos(tilt) + 0.105 * sin(absf(tilt)) - r, d.z * 0.8)
	node.transform.basis = Basis(Vector3.FORWARD, tilt) * Basis(Vector3.UP, clampf(sx * d.z * 0.5, -0.3, 0.3)) * node.transform.basis


## Klänge aus Bauteilen und Mechanik abholen, Dauergeräusche nachführen
func _noise(delta: float) -> void:
	if not car.is_inside_tree():
		return
	var xf := model.global_transform
	if (not hinges.bangs.is_empty() or not mech.events.is_empty()) and (car is PlayerCar or room()):
		# ein Einzelklang je Bild: springen nach einem Treffer mehrere Teile auf, folgen sie dicht aufeinander
		var fx := DamageFx.of(car)
		if not hinges.bangs.is_empty():
			var hit: Array = hinges.bangs.pop_front()
			var heavy: bool = int(hit[2]) <= 8
			DamageSound.shot(fx, "leicht" if heavy else "dumpf", hit[0], clampf(float(hit[1]) * 0.12, 0.06, 0.6), _rng.randf_range(1.0, 1.25) if heavy else _rng.randf_range(1.5, 1.9))
			while hinges.bangs.size() > 5:
				hinges.bangs.pop_front()
		else:
			var e: Array = mech.events.pop_front()
			match String(e[0]):
				"glas":
					DamageSound.shot(fx, "glas", xf * Vector3(0, 1.0, 0), 0.55 * float(e[1]), _rng.randf_range(0.92, 1.1))
				"reifen":
					DamageSound.shot(fx, "dumpf", xf * Vector3(0, 0.3, 0), 1.2, 0.62)
	var b := body()
	var v := b.linear_velocity.length() if b != null else 0.0
	# Schleifen: frische Kratzbahn, hängender Stoßfänger, nackte Felge oder Achsstummel auf der Straße
	var scr := 0.0
	if Time.get_ticks_msec() - _scr_t < 120:
		scr = clampf(v / 14.0, 0.0, 0.8)
	var drag := hinges.dragging()
	for k in wheel_lost:
		drag = drag or bool(wheel_lost[k])
	if drag:
		scr = maxf(scr, clampf((v - 0.6) / 12.0, 0.0, 0.7))
	var flat := 0.0
	for k in mech.tyre:
		if float(mech.tyre[k]) > 0.5 and not bool(wheel_lost[k]):
			flat = clampf(v / 9.0, 0.0, 0.7)
	sound.loop(model, "scrape", Vector3(0, 0.3, 0), scr, 0.8 + v * 0.018, delta)
	# acht Schläge je Schleifensekunde, ein Rad mit 2 m Umfang schlägt einmal je Umdrehung
	sound.loop(model, "flat", Vector3(0, 0.3, 0), flat, v / 16.0, delta)
	# lose Hauben, Türen und Stoßfänger klappern im Fahrtwind, ein gestauchtes Heck hat den Auspuff aufgerissen
	var rattle := 0.0
	for i in hinges.state:
		if int(hinges.state[i]["s"]) == DamageParts.LOOSE:
			rattle += 0.16
	sound.loop(model, "rattle", Vector3(0, 0.6, 0), clampf(rattle, 0.0, 0.5) * clampf((v - 1.5) / 14.0, 0.0, 1.0), 0.9 + v * 0.008, delta)
	var blow := smoothstep(0.30, 0.65, rear) if not mech.dead and car is PlayerCar else 0.0
	sound.loop(model, "exhaust", Vector3(0, 0.25, field.size.z * 0.36), blow * 0.65, clampf(float(car.get("rpm")) / 2400.0, 0.35, 2.6) if blow > 0.0 else 1.0, delta)
	# ein harter Frontschaden verspannt Motor und Getriebe: es heult mit der Fahrgeschwindigkeit
	sound.loop(model, "gear", engine_point() + Vector3(0, -0.4, 0.5), smoothstep(0.50, 0.80, front) * clampf((v - 1.0) / 8.0, 0.0, 0.45) if not mech.dead else 0.0, 0.35 + v * 0.045, delta)
	sound.loop(model, "hiss", engine_point(), mech.steam * 0.5, 1.0, delta)
	sound.loop(model, "fire", engine_point(), clampf(mech.flames() * 1.6, 0.0, 0.9), 1.0, delta)


## Splitter, Glas und Funken im Moment des Treffers
func _burst(r: Dictionary, job: Dictionary) -> void:
	var depth: float = r["depth"]
	if depth < 0.015 or not car.is_inside_tree():
		return
	var fx := DamageFx.of(car)
	var xf := _world(job["at"])
	var at: Vector3 = xf * (job["at"] as Vector3)
	var b := body()
	var v := b.linear_velocity if b != null else Vector3.ZERO
	var power := clampf(float(job["sev"]) / 18.0, 0.05, 1.0)
	fx.sparks(at, xf.basis * -(job["dir"] as Vector3), power, v)
	fx.chips(at, v, Color(0.03, 0.03, 0.033), power)
	if bool(job.get("wall", false)):
		fx.dust(at, v, power)
	if not (car is PlayerCar):
		# beim Spielerwagen spielt car_audio.gd den Aufprall ab
		DamageSound.shot(fx, "schwer" if float(job["sev"]) > 6.0 else "leicht", at, clampf(float(job["sev"]) / 12.0, 0.25, 1.1), _rng.randf_range(0.94, 1.06))
	while not _crumbs.is_empty():
		var e: Array = _crumbs.pop_back()
		fx.glass(_world(e[0]) * (e[0] as Vector3), v, float(e[1]))
		if mech.events.size() < 3:
			mech.events.append(["glas", 1.0])
	for i in DamageLook.NPANES:
		if _pane[i].w >= 0.75 and _was[i] < 0.75 and i != 0 and i != 13:
			var pd: Dictionary = _meta["panes"].get(str(i), {})
			if not pd.is_empty():
				fx.glass(xf * Vector3(pd["c"][0], pd["c"][1], pd["c"][2]), v, float(pd["area"]) * (1.0 if i < 8 else 2.2))
				mech.events.append(["glas", clampf(float(pd["area"]) * 3.0, 0.3, 1.0)])
		_was[i] = _pane[i].w


func make_debris(i: int, xf: Transform3D, mass: float, vel: Vector3, spin: Vector3) -> void:
	var st: Dictionary = look.set_data
	if st.is_empty() or not st["parts"].has(i):
		return
	var t0 := Time.get_ticks_usec()
	var snap := field.give()
	var p: Dictionary = parts[i]
	var box := AABB(p["lo"], (p["hi"] as Vector3) - (p["lo"] as Vector3))
	box.position += field.at(p["c"])
	# Körper aus den verschobenen Außenpunkten, damit das Teil so aufliegt, wie man es sieht
	var pts := PackedVector3Array()
	for q: Vector3 in p.get("pts", PackedVector3Array()):
		pts.append(q + field.at(q))
	if not pts.is_empty():
		box = AABB(pts[0], Vector3.ZERO)
		for q in pts:
			box = box.expand(q)
	var cache := {}
	var pick := func(src: Material) -> Material: return look.part_material(src, i, snap, cache)
	var b := DamageDebris.add(car.get_parent(), st["parts"][i], pick, xf, box, mass, vel, spin, pts, get_instance_id())
	if car is CollisionObject3D:
		b.add_collision_exception_with(car as CollisionObject3D)
	_time("truemmer", t0)


func _push() -> void:
	look.put("dmg_flag", _flag)
	look.put("dmg_part", _part)
	look.put("dmg_pane", _pane)
	if _meta.has("wheel_r"):
		look.put("dmg_axle", Vector4(_meta["axle_f"], _meta["axle_r"], _meta["wheel_r"], float(_meta["half_width"]) - 0.32))


## Zurück in den Neuzustand: Netze, Werkstoffe, Körper, Brand, Dampf, Klänge und alles, was von diesem Wagen auf der Straße liegt.
## Scherben, Tropfen und Bremsspuren bleiben, sie gehören zur Unfallstelle. Prüfung: scripts/dev/repair_check.gd
func repair() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
	_todo.clear()
	_jobs.clear()
	_late.clear()
	_scr_ops.clear()
	_pending.clear()
	crush = null
	total = 0.0
	front = 0.0
	rear = 0.0
	left = 0.0
	right = 0.0
	glass_level = 0
	glass_dmg = 0.0
	head_dmg = 0.0
	last_depth = 0.0
	for k in lamp:
		lamp[k] = 0.0
	for k in wheel_dmg:
		wheel_dmg[k] = 0.0
		wheel_lost[k] = false
		wheel_off[k] = Vector3.ZERO
	if not _ready:
		return
	_ready = false
	_view_glass(13, false)
	_view_glass(14, false)
	_fine.clear()
	_hit_from = -1
	look.detach()
	shell.restore()
	mech.reset()
	field.clear()
	mask.clear()
	parts.clear()
	_flag.clear()
	_pane.clear()
	_part.clear()
	_hood = Vector4(0, 0.5, 0, 0)
	_hood_new = _hood
	_lid = _hood
	_lid_new = _hood
	_judged = true
	_kinks.clear()
	_rip = PackedVector4Array([Vector4.ZERO, Vector4.ZERO])
	_calm = 0.0
	_calm_new = 0.0
	_mix = 1.0
	_burn = 0.0
	_was = PackedFloat32Array()
	_shed.clear()
	_windows = []
	_box.clear()
	_coat = []
	_crumbs.clear()
	_lamp_on = Vector4.ONE
	hinges.state.clear()
	hinges.falling.clear()
	hinges.bangs.clear()
	DamageDebris.clear_of(get_instance_id())
	sound.stop()
	if _ticker != null and is_instance_valid(_ticker):
		# queue_free wirkt erst am Bildende, bis dahin darf er nicht mehr auf die geleerten Felder zugreifen
		_ticker.set_process(false)
		_ticker.set_physics_process(false)
		_ticker.queue_free()
	_ticker = null
	if on_change.is_valid():                            # Scheinwerfer und Räder hängen am Fahrzeugskript
		on_change.call()


## Einschlag in Fahrzeug-Koordinaten. dir = Richtung, in die die Karosserie gedrückt wird (nach innen), sev in m/s
func impact(local_pos: Vector3, local_dir: Vector3, sev: float) -> void:
	sev = clampf(sev, 0.0, 30.0)
	if sev < 0.3:
		return
	_ensure()
	var d := local_dir.normalized()
	var side := _side_of(d)
	var sd: Array = DamageField.SIDES[side]
	var h: Dictionary = field.hull[side]
	var top: float = DamageCrush.LAW.get(side, [0, 0, 0.25])[2]
	var depth := clampf(0.004 * sev + 0.0016 * sev * sev, 0.0, top)
	var r := clampf(0.22 + 0.03 * sev, 0.22, 0.75)
	var job := _grid(side, h)
	var dent := PackedFloat32Array()
	dent.resize(NU * NV)
	for j in NV:
		for i in NU:
			var u := lerpf(job["u0"], job["u1"], i / float(NU - 1)) - local_pos[sd[2]]
			var v := lerpf(job["v0"], job["v1"], j / float(NV - 1)) - local_pos[sd[3]]
			dent[j * NU + i] = depth * exp(-(u * u + v * v * 1.4) / (r * r))
	job["dent"] = dent
	job["dir"] = d
	job["sev"] = sev
	job["at"] = local_pos
	_enqueue(job)


static func _side_of(d: Vector3) -> String:
	if absf(d.y) > 0.8:
		return "top"
	if absf(d.z) >= absf(d.x) * 0.9:
		return "front" if d.z > 0.0 else "rear"
	return "left" if d.x > 0.0 else "right"


func _grid(side: String, h: Dictionary) -> Dictionary:
	return {"side": side, "nu": NU, "nv": NV, "u0": h["u0"], "u1": h["u1"], "v0": h["v0"], "v1": h["v1"], "slope": 1.0 if side in ["front", "rear"] else 0.55,
		"soft": 0.55 if side in ["front", "rear"] else 0.42, "fold": 1.0 if side in ["front", "rear"] else 0.55, "seed": _rng.randf(), "ops": [], "rub": Color(0.42, 0.41, 0.39)}


## Kontakt mit einem festen Hindernis aus dem Physikschritt. v, w: Geschwindigkeit vor dem Kontakt, n zeigt zum Wagen
func contact(world_p: Vector3, n: Vector3, v: Vector3, w: Vector3) -> void:
	if crush == null and _pending.is_empty():
		_pending.append([world_p, n, v, w])


## Läuft gerade ein Aufprall, dessen Kräfte CarDamage selbst verrechnet?
func busy() -> bool:
	return crush != null or not _pending.is_empty()


func _phys(dt: float) -> void:
	_support(dt)
	if crush != null:
		if body() == null:
			crush = null
			return
		crush.step(body(), dt)
		if crush.done:
			crush = null


## Punkte, an denen die Karosserie aufsetzt. Der Kollisionsquader beginnt gut 10 cm höher als Schürzen und Schweller,
## damit der Wagen nicht an jedem Bordstein hängen bleibt. Fehlt ein Rad, taucht die Ecke sonst um diesen Betrag ein.
func _find_feet() -> void:
	_feet.clear()
	var lo := field.lo + DamageField.PAD
	var hi := field.lo + field.size - DamageField.PAD
	if not _meta.is_empty():
		lo = Vector3(_meta["lo"][0], _meta["lo"][1], _meta["lo"][2])
		hi = Vector3(_meta["hi"][0], _meta["hi"][1], _meta["hi"][2])
	var w := minf(hi.x, -lo.x)
	for e in [[7, lo.z + 0.20, 22], [8, hi.z - 0.20, 23]]:
		var y := lo.y
		var id: int = e[0]
		if parts.has(id):
			# ohne Stoßfänger setzt der Träger dahinter auf
			var gone: bool = parts[id]["gone"]
			y = parts[e[2]]["lo"].y if gone and parts.has(e[2]) else parts[id]["lo"].y
		for sx in [-0.74, 0.74]:
			_feet.append(Vector3(w * sx, y, e[1]))
	for sx in [-0.86, 0.86]:
		_feet.append(Vector3(w * sx, lo.y + 0.015, 0.0))
	for i in _feet.size():
		_feet[i] += field.at(_feet[i])
	for k in wheel_lost:
		if bool(wheel_lost[k]) and wheel_pos.has(k):
			_feet.append((wheel_pos[k] as Vector3) - Vector3(0, HUB_R, 0))


## Der Wagen liegt auf Dach oder Seite: Spiegel unter ihm brechen ab, beim Rutschen zerkratzt die Straße, was auf ihr liegt
func tumble() -> void:
	var rb := body()
	if rb == null or not car.is_inside_tree():
		return
	_ensure()
	var v := rb.linear_velocity
	v.y = 0.0
	_mirror(3.0, [rb.get_rid()])
	var inv := model.global_transform.basis.inverse()
	var side := _side_of(inv * Vector3.UP)
	if v.length() > 1.5 and field.hull.has(side):
		_scrape(side, model.global_transform.affine_inverse() * rb.global_position, inv * Vector3.UP, inv * v, v.length())


## Aufsetzen der Karosserie: steife Stützen mit Reibung an den Punkten aus _find_feet()
func _support(dt: float) -> void:
	var rb := body()
	if rb == null or rb.sleeping or field.size.z > 7.0:
		return
	var up := rb.global_transform.basis.y
	if up.y < 0.4:
		tumble()
		return                                           # auf Dach oder Seite trägt der Kollisionskörper
	_feet_t -= dt
	if _feet_t <= 0.0:
		_feet_t = 0.25
		_find_feet()
	var space := rb.get_world_3d().direct_space_state
	var xf := model.global_transform
	var com := rb.global_transform * rb.center_of_mass
	var k := rb.mass * 9.81 / 0.02
	var damp := 1.2 * sqrt(k * rb.mass * 0.25)
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = 1
	q.exclude = [rb.get_rid()]
	for f in _feet:
		var p := xf * f
		q.from = p + up * 0.5
		q.to = p
		var hit := space.intersect_ray(q)
		if hit.is_empty() or (hit["normal"] as Vector3).y < 0.7:
			continue
		var pen := ((hit["position"] as Vector3) - p).dot(up)
		if pen > 0.16:
			continue                                     # Mauer oder Poller im eingedrückten Bug, kein Untergrund
		var v := rb.linear_velocity + rb.angular_velocity.cross(p - com)
		var fz := clampf(k * pen - damp * v.dot(up), 0.0, rb.mass * 25.0)
		var slide := v - up * v.dot(up)
		var fr := minf(0.42 * fz, slide.length() * rb.mass * 0.1 / dt)
		rb.apply_force(up * fz - slide.normalized() * fr, p - rb.global_position)


## Vom Wagen nach dem Sammeln der Kontakte aufgerufen, außerhalb des Physik-Rückrufs
func resolve() -> void:
	if _pending.is_empty():
		return
	var t0 := Time.get_ticks_usec()
	var c: Array = _pending.pop_back()
	_pending.clear()
	var rb := body()
	if rb == null:
		return
	var inv := rb.global_transform.affine_inverse()
	var n: Vector3 = c[1]
	n.y = 0.0
	n = n.normalized()
	var dl := inv.basis * n
	var side := _side_of(dl)
	if not DamageCrush.LAW.has(side):
		return
	var cp := inv * (c[0] as Vector3)
	var r := (c[0] as Vector3) - rb.global_transform * rb.center_of_mass
	r.y = 0.0
	var vp := (c[2] as Vector3) + (c[3] as Vector3).cross(r)
	var vn := -vp.dot(n)
	if vn < MIN_SPEED:
		# Anlehnen lässt den Wagen heil, Entlangschleifen zerkratzt ihn
		var tang := vp + n * vn
		tang.y = 0.0
		if tang.length() > 1.5:
			_scrape(side, cp, dl, inv.basis * tang, tang.length())
		return
	_ensure()
	var sc := _scan(side, cp, inv, rb.get_world_3d().direct_space_state, [rb.get_rid()])
	var job: Dictionary = sc["job"]
	var gaps: PackedFloat32Array = sc["gaps"]
	var k := r.cross(n).y
	var m_eff := 1.0 / (1.0 / rb.mass + k * k / DamageCrush.yaw_inertia(rb))
	var depth := DamageCrush.predict(side, gaps, sc["du"], m_eff, vn)
	_press_in(job, depth, dl)
	job["sev"] = vn
	job["at"] = cp
	var wide := 0
	for g in gaps:
		if g < 0.5:
			wide += 1
	job["wall"] = wide > 5                             # an Wänden staubt es, an Masten nicht
	if wide <= 4:
		job["slope"] = float(job["slope"]) * 1.5       # ein Mast schneidet eine schmale Kerbe, das Blech daneben zieht nur wenig mit
	if side != "rear":
		_mirror(vp.length(), [rb.get_rid()])
	_enqueue(job)
	# Weg freimachen: der Kollisionskörper nimmt den Endzustand vorweg, die Kraft bremst den Wagen genau bis dorthin
	_reshape(side, job)
	crush = DamageCrush.new()
	crush.side = side
	crush.gaps = gaps
	crush.du = sc["du"]
	crush.depth = depth
	crush.cp = cp
	crush.n = n
	crush.speed0 = vn
	rb.linear_velocity = c[2]
	rb.angular_velocity = c[3]
	_time("resolve", t0)
	_spend(t0)


## Wartende Treffer im nächsten Bild der Reihe nach annehmen. Wer wieder keinen Platz findet, wartet erneut (höchstens HOLD Bilder)
func _catch_up() -> void:
	var l := _late
	_late = []
	if is_instance_valid(car):
		for e: Array in l:
			strike.callv(e)


## Stoß zwischen zwei Fahrzeugen. Die Bewegung hat das Fahrzeugskript schon verrechnet, hier geht es nur um das Blech:
## jeder nimmt die Hälfte der Energie auf und wird so weit eingedrückt, wie der andere ihn wirklich überdeckt.
## local_dir zeigt in den Wagen hinein, closing = Annäherung in m/s, m_red = reduzierte Masse beider Fahrzeuge
## Die Bewegung steht schon fest, deshalb darf das Blech bei einem Massenunfall ein paar Bilder später nachgeben
func strike(local_pos: Vector3, local_dir: Vector3, closing: float, m_red: float, rub := Color(0.42, 0.41, 0.39), foe := 1.0, waited := 0) -> void:
	if waited < HOLD and not (car is PlayerCar) and car.is_inside_tree() and not room():
		# Mehrere Treffer im selben Bild sammeln: Dieselbe Methode lässt sich nur einmal verbinden, der zweite ginge verloren
		_late.append([local_pos, local_dir, closing, m_red, rub, foe, waited + 1])
		var tick := car.get_tree().process_frame
		if not tick.is_connected(_catch_up):
			tick.connect(_catch_up, CONNECT_ONE_SHOT)
		return
	if not is_instance_valid(model):
		return
	var t0 := Time.get_ticks_usec()
	var d := local_dir
	d.y = 0.0
	d = d.normalized()
	var side := _side_of(d)
	if closing < MIN_SPEED or not DamageCrush.LAW.has(side) or not car.is_inside_tree():
		return
	_ensure()
	var rb := body()
	var skip: Array[RID] = []
	if car is CollisionObject3D:
		skip.append((car as CollisionObject3D).get_rid())
	if rb != null and rb != car:
		skip.append(rb.get_rid())
	var sc := _scan(side, local_pos, _world(local_pos).affine_inverse(), model.get_world_3d().direct_space_state, skip)
	# In einem Physikschritt dringen die Körper schon bis zu 20 cm ineinander: das ist noch kein eingedrücktes Blech
	var near := INF
	for g in sc["gaps"]:
		near = minf(near, g)
	if near == INF:
		_assume(sc, side, local_pos)
	else:
		# Der Kontakt ist gemeldet, der Gegner liegt also an. Mehr Luft als der Weg eines Physikschritts entsteht nur, wenn sein
		# Kollisionskörper gerade um die eigene Delle kürzer geworden ist: Der zweite im Stoß bliebe sonst heil
		var off := near if near < 0.0 else maxf(near - AIR, 0.0)
		var sg := float(DamageField.SIDES[side][1])
		for i in (sc["gaps"] as PackedFloat32Array).size():
			sc["gaps"][i] -= off
		var ob: PackedFloat32Array = sc["job"]["obst"]
		for i in ob.size():
			if absf(ob[i]) < 1e8:
				ob[i] += off * sg
		sc["job"]["obst"] = ob
	# Beide drücken mit gleicher Kraft gegeneinander: Der steifere gibt weniger nach und nimmt den kleineren Teil der Energie auf
	var depth := DamageCrush.predict(side, sc["gaps"], sc["du"], m_red * foe / (foe + hard), closing, hard)
	_press_in(sc["job"], depth, d)
	if hard > 1.5:
		sc["job"]["slope"] = 1.0                       # Beplankung auf steifen Spanten: Die Beule bleibt so breit wie der Stoßfänger des Gegners
		sc["job"]["soft"] = 0.35
	sc["job"]["sev"] = closing * 0.7
	sc["job"]["at"] = local_pos
	sc["job"]["rub"] = rub
	_enqueue(sc["job"])
	if rb != null:
		_reshape(side, sc["job"])
	if side in ["left", "right"]:
		_mirror(closing, skip)
	_time("strike", t0)
	_spend(t0)


## Kein Gegner in Reichweite der Strahlen: Bei Unfällen, die das Verkehrsskript nur stellt, und wenn der Gegner schon wieder
## weg ist. Dann drückt ein gedachter Stoßfänger von 1,6 m Breite und 0,5 m Höhe
func _assume(sc: Dictionary, side: String, at: Vector3) -> void:
	var job: Dictionary = sc["job"]
	var sd: Array = DamageField.SIDES[side]
	var a: int = sd[0]
	for i in NU:
		var u := lerpf(job["u0"], job["u1"], i / float(NU - 1))
		if absf(u - at[sd[2]]) > 0.8:
			continue
		for j in NV:
			var p := Vector3.ZERO
			p[sd[2]] = u
			p[sd[3]] = lerpf(job["v0"], job["v1"], j / float(NV - 1))
			if p[sd[3]] > 0.85:
				continue
			p[a] = DamageField.hull_at(field.hull[side], p[sd[2]], p[sd[3]])
			job["obst"][j * NU + i] = p[a] + (field.at(p)[a] if field.tex != null else 0.0)
			sc["gaps"][i] = 0.0


## Abstand jeder Stelle der heutigen Außenhaut zum Hindernis, mit Strahlen aus dem Wagen heraus gemessen
func _scan(side: String, cp: Vector3, inv: Transform3D, space: PhysicsDirectSpaceState3D, skip: Array[RID]) -> Dictionary:
	var sd: Array = DamageField.SIDES[side]
	var a: int = sd[0]
	var sg: float = sd[1]
	var job := _grid(side, field.hull[side])
	var fwd := inv.affine_inverse()
	if field.size.z > 7.0:
		# Busse und Bahnen nur rund um die Einschlagstelle abtasten, über die ganze Länge fiele ein Pkw durch das Raster
		if sd[2] == 2:
			job["u0"] = maxf(job["u0"], cp.z - 2.2)
			job["u1"] = minf(job["u1"], cp.z + 2.2)
		job["v1"] = minf(job["v1"], 2.0)
	# Raster so verschieben, dass eine Spalte genau auf dem Berührpunkt liegt: ein Mast ist schmaler als der Spaltenabstand
	# der Wagenseite und fiele sonst zwischen zwei Strahlen hindurch
	var du := (float(job["u1"]) - float(job["u0"])) / (NU - 1)
	var off := (cp[sd[2]] - float(job["u0"])) / du
	off = clampf(off - roundf(off), -0.5, 0.5) * du
	job["u0"] = float(job["u0"]) + off
	job["u1"] = float(job["u1"]) + off
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = 1 | 2 | 4
	q.exclude = skip
	q.hit_from_inside = false
	var obst := PackedFloat32Array()
	obst.resize(NU * NV)
	obst.fill(INF)
	var gaps := PackedFloat32Array()
	gaps.resize(NU)
	gaps.fill(INF)
	# Zuerst jede zweite Spalte, die am Berührpunkt ist immer dabei. Dazwischen wird nur nachgemessen, wo sich die Nachbarn
	# unterscheiden: an einer Wand halbiert das die Strahlen, an Mast und Wandkante bleibt die volle Auflösung.
	var mid := clampi(roundi((cp[sd[2]] - float(job["u0"])) / du), 0, NU - 1)
	var bent := field.tex != null
	var cols := range(mid % 2, NU, 2)
	for pass_no in 2:
		for i: int in cols:
			for j in NV:
				var p := Vector3.ZERO
				p[sd[2]] = lerpf(job["u0"], job["u1"], i / float(NU - 1))
				p[sd[3]] = maxf(lerpf(job["v0"], job["v1"], j / float(NV - 1)), 0.30)
				p[a] = DamageField.hull_at(field.hull[side], p[sd[2]], p[sd[3]])
				var sf := p[a] + (field.at(p)[a] if bent else 0.0)
				p[a] = sf + sg * 0.9
				q.from = fwd * p
				p[a] = sf - sg * 1.3
				q.to = fwd * p
				var hit := space.intersect_ray(q)
				if hit.is_empty() or absf((hit["normal"] as Vector3).y) > 0.7:
					continue
				var o := (inv * (hit["position"] as Vector3))[a]
				obst[j * NU + i] = o
				gaps[i] = minf(gaps[i], (sf - o) * sg)
		if pass_no == 1:
			break
		cols = []
		for i in range(1 - mid % 2, NU, 2):
			if not _between(obst, gaps, i):
				cols.append(i)
	job["obst"] = obst
	return {"job": job, "gaps": gaps, "du": du}


## Spalte i aus ihren Nachbarn ergänzen, wenn beide in jeder Höhe dasselbe sehen. false: dort muss gemessen werden
static func _between(obst: PackedFloat32Array, gaps: PackedFloat32Array, i: int) -> bool:
	if i < 1 or i > NU - 2:
		return false
	for j in NV:
		var l := obst[j * NU + i - 1]
		var r := obst[j * NU + i + 1]
		if (l > 1e8) != (r > 1e8) or (l < 1e8 and absf(l - r) > 0.04):
			return false
	for j in NV:
		if obst[j * NU + i - 1] < 1e8:
			obst[j * NU + i] = 0.5 * (obst[j * NU + i - 1] + obst[j * NU + i + 1])
	if gaps[i - 1] < 1e8:
		gaps[i] = 0.5 * (gaps[i - 1] + gaps[i + 1])
	return true


## Hindernis um den Endweg in den Wagen schieben
func _press_in(job: Dictionary, depth: float, dl: Vector3) -> void:
	var sd: Array = DamageField.SIDES[job["side"]]
	var obst: PackedFloat32Array = job["obst"]
	var push := float(sd[1]) * depth * absf(dl[int(sd[0])])
	for i in obst.size():
		if obst[i] < 1e8:
			obst[i] += push
	job["obst"] = obst
	job["dir"] = dl
	job["depth"] = depth


func _reshape(side: String, job: Dictionary) -> void:
	var obst: PackedFloat32Array = job["obst"]
	var u0: float = job["u0"]
	var du := (float(job["u1"]) - u0) / (NU - 1)
	var sg: float = DamageField.SIDES[side][1]
	shell.split(_meta.get("axle_f", -1.4) + 0.45, _meta.get("axle_r", 1.4) + 0.05)
	var face := func(u: float) -> float:
		var i0 := int(roundf(clampf((u - u0) / du, 0.0, NU - 1.0)))
		var best := INF
		for j in NV:
			var o := obst[j * NU + i0]
			if o < 1e8:
				best = o if best > 1e8 else (maxf(best, o) if sg > 0.0 else minf(best, o))
		return best
	shell.crush(side, face)


## Längste Dauer je Teilschritt auf dem Hauptthread (ms), liest der Prüfstand aus
func _time(name: String, t0: int) -> void:
	cost[name] = maxf(float(cost.get(name, 0.0)), (Time.get_ticks_usec() - t0) / 1000.0)


## Kratzbahn beim Entlangschleifen. Berührt wird, was am weitesten vorsteht: aus der Hülle folgt, welche Stellen das bei der
## jetzigen Schräglage sind. Steht der Wagen schräg, ist es nur die Ecke, liegt er an, sind es die Türbäuche in ganzer Länge.
## nl zeigt vom Hindernis zum Wagen, dir ist die Schleifrichtung, beides in Fahrzeugkoordinaten
func _scrape(side: String, cp: Vector3, nl: Vector3, dir: Vector3, speed: float) -> void:
	_ensure()
	var now := Time.get_ticks_msec()
	var gap := now - _scr_t
	if gap > 300 or side != _scr_side:
		_scr_run = 0.0
		_scr_d = 1.0
	else:
		_scr_d += speed * gap * 0.001
		_scr_run += speed * gap * 0.001
	_scr_t = now
	_scr_side = side
	if _scr_d < 0.16:
		return
	_scr_d = 0.0
	var sd: Array = DamageField.SIDES[side]
	var h: Dictionary = field.hull[side]
	var nu: int = h["nu"]
	var nv: int = h["nv"]
	var du := (float(h["u1"]) - float(h["u0"])) / nu
	var dv := (float(h["v1"]) - float(h["v0"])) / nv
	var d: Variant = h["d"]                          # aus JSON ein Array, bei Bus und Bahn ein gepacktes
	var out := PackedFloat32Array()
	out.resize(nu * nv)
	var best := -INF
	for j in nv:
		for i in nu:
			var p := Vector3.ZERO
			p[sd[0]] = d[j * nu + i]
			p[sd[2]] = float(h["u0"]) + (i + 0.5) * du
			p[sd[3]] = float(h["v0"]) + (j + 0.5) * dv
			out[j * nu + i] = -p.dot(nl)
			best = maxf(best, out[j * nu + i])
	if field.tex != null:
		# schon eingedrücktes Blech steht nicht mehr vor
		var top := -INF
		for j in nv:
			for i in nu:
				if out[j * nu + i] > best - 0.10:
					out[j * nu + i] -= field.at(Vector3(d[j * nu + i], float(h["v0"]) + (j + 0.5) * dv, float(h["u0"]) + (i + 0.5) * du) if int(sd[0]) == 0 else Vector3(float(h["u0"]) + (i + 0.5) * du, float(h["v0"]) + (j + 0.5) * dv, d[j * nu + i])).dot(nl)
					top = maxf(top, out[j * nu + i])
		best = top
	var k := clampf(speed / 12.0, 0.25, 1.0)
	var tol := best - 0.014 - 0.020 * k
	var deep := clampf(0.30 + _scr_run * 0.11, 0.30, 0.92) * (0.45 + 0.55 * k)
	var space := model.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = 1 | 2 | 4
	if body() != null:
		q.exclude = [body().get_rid()]
	var xf := model.global_transform
	var hot := cp
	for j in nv:
		var i := 0
		while i < nu:
			if out[j * nu + i] < tol:
				i += 1
				continue
			var a := i
			while i < nu and out[j * nu + i] >= tol:
				i += 1
			var pa := Vector3.ZERO
			pa[sd[2]] = float(h["u0"]) + a * du
			pa[sd[3]] = float(h["v0"]) + (j + _rng.randf_range(0.15, 0.85)) * dv
			pa[sd[0]] = d[j * nu + a]
			var pe := pa
			pe[sd[2]] = float(h["u0"]) + i * du
			pe[sd[3]] += _rng.randf_range(-0.02, 0.02)
			# reicht das Hindernis überhaupt bis in diese Höhe?
			var mid := (pa + pe) * 0.5
			q.from = xf * (mid + nl * 0.5)
			q.to = xf * (mid - nl * 0.3)
			if space.intersect_ray(q).is_empty():
				continue
			hot = mid
			_scr_ops.append([pa, pe, _rng.randf_range(0.018, 0.045), Color(deep * _rng.randf_range(0.7, 1.0), 0.55 * k, 0.0, 0.05 * k), true])
			if _rng.randf() < 0.35:
				# einzelne tiefe Riefe
				_scr_ops.append([pa, pe, 0.013, Color(0.98 * k, 0.0, 0.0, 0.25 * k), true])
	if speed > 3.0:
		_mirror(speed, q.exclude)
	if car.is_inside_tree() and speed > 4.0 and now - _scr_fx > 60:
		_scr_fx = now
		DamageFx.of(car).sparks(xf * hot, -(xf.basis * dir), clampf(speed / 45.0, 0.08, 0.5), xf.basis * dir)


## Außenspiegel stehen am weitesten vor: ragt einer ins Hindernis, bricht er ab
func _mirror(speed: float, skip: Array) -> void:
	for i in [13, 14]:
		if not parts.has(i) or bool(parts[i]["gone"]) or not hinges.state.has(i):
			continue
		var a: Vector3 = parts[i]["lo"]
		var b: Vector3 = parts[i]["hi"]
		var tip := (a + b) * 0.5
		tip.x = a.x if i == 13 else b.x
		var q := PhysicsRayQueryParameters3D.create(model.global_transform * Vector3(0, tip.y - 0.04, tip.z), model.global_transform * (tip - Vector3(0, 0.04, 0)), 1 | 2 | 4)
		q.exclude = skip
		if model.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			continue
		parts[i]["hp"] = 0.0
		_flag[i].y = 0.7
		hinges.drop(i, minf(speed * 0.4, 5.0))


func _enqueue(job: Dictionary) -> void:
	var t0 := Time.get_ticks_usec()
	job["ops"] = _marks(job)
	_jobs.append(job)
	if _hit_from < 0:
		_hit_from = Time.get_ticks_msec()
	if not _ids and _model_key != "":
		var was := _fine.pending()
		_fine.hit(_model_key, job, field.hull[job["side"]])
		if not was:
			_fine_from = Time.get_ticks_msec()
	_start()
	_time("einreihen", t0)


## Spuren für die Maske: kurze Schrammen und Abplatzer über die getroffene Fläche verteilt
func _marks(job: Dictionary) -> Array:
	var sd: Array = DamageField.SIDES[job["side"]]
	var h: Dictionary = field.hull[job["side"]]
	var out: Array = []
	var at: Vector3 = job["at"]
	var sev: float = job["sev"]
	var wide := job.has("obst")
	# Bus, Lkw und Bahn geben kaum nach, die Spuren im Lack hängen aber nicht davon ab: Der Stoßfänger des Pkw drückt sich dort ab, wo
	# er wirklich anlag, mit Fremdlack und Schrammen schon bei kleinem Tempo
	var heavy := wide and hard > 1.5 and job.has("rub")
	var k := clampf(sev / 14.0, 0.15, 1.0)
	if heavy:
		k = clampf(0.50 + sev / 22.0, 0.50, 1.0)
	# nur dort, wo der Gegner das Blech berührt hat. Bei einem Mast sind das wenige Rasterpunkte: Zufällig über die Wagenseite gewürfelt
	# traf ihn kaum eine Spur, die Tür blieb trotz tiefer Beule fast ohne Kratzer
	var met := PackedInt32Array()
	if wide:
		var obst: PackedFloat32Array = job["obst"]
		for g in NU * NV:
			if obst[g] > 1e8 or obst[g] < -1e8:
				continue
			var o := Vector3.ZERO
			o[sd[2]] = lerpf(job["u0"], job["u1"], (g % NU) / float(NU - 1))
			o[sd[3]] = lerpf(job["v0"], job["v1"], int(g / float(NU)) / float(NV - 1))
			if o[sd[3]] < 1.15 and (obst[g] - DamageField.hull_at(h, o[sd[2]], o[sd[3]])) * float(sd[1]) > -0.01:
				met.append(g)
		if met.is_empty():
			wide = false
	for i in clampi(int(4 + sev * 1.4), 4, 26) + (14 if heavy else 0):
		var u := 0.0
		var v := 0.0
		if wide:
			var g := met[_rng.randi_range(0, met.size() - 1)]
			u = lerpf(job["u0"], job["u1"], (g % NU + _rng.randf_range(-0.5, 0.5)) / float(NU - 1))
			v = lerpf(job["v0"], job["v1"], (int(g / float(NU)) + _rng.randf_range(-0.5, 0.5)) / float(NV - 1))
		else:
			u = at[sd[2]] + _rng.randfn(0.0, 0.16)
			v = at[sd[3]] + _rng.randfn(0.0, 0.10)
		var p := Vector3.ZERO
		p[sd[2]] = u
		p[sd[3]] = v
		p[sd[0]] = DamageField.hull_at(h, u, v)
		var q := p
		q[sd[2]] += _rng.randf_range(-0.22, 0.22)
		q[sd[3]] += _rng.randf_range(-0.05, 0.05)
		out.append([p, q, _rng.randf_range(0.03, 0.05 + 0.07 * k), Color(_rng.randf_range(0.25, 0.80) * k, _rng.randf_range(0.0, 0.7) * k, 0.0, _rng.randf_range(0.0, 0.34) * k)])
	return out


func _start() -> void:
	if _task >= 0 or not _todo.is_empty() or _vorlauf == 1:
		return
	if _jobs.is_empty():
		if _scr_ops.is_empty():
			return
		_jobs.append({"side": _scr_side, "ops": _scr_ops, "marks": true, "rub": Color(0.42, 0.41, 0.39)})
		_scr_ops = []
	_cur = _jobs.pop_front()
	var d := field.data.duplicate()
	var view: int = DamageMask.VIEW[_cur["side"]]
	var layer := mask.layers[view].duplicate()
	_out = {}
	# beim ersten Treffer gibt es noch keine Maskentextur: auch die Bilder der übrigen Seiten entstehen im Arbeitsthread
	var rest: Array = mask.layers.duplicate() if mask.tex == null else []
	_vorlauf = maxi(_vorlauf, 1)
	_task = WorkerThreadPool.add_task(_work.bind(_cur, d, layer, view, rest), true, "Fahrzeugschaden")


func _work(job: Dictionary, d: PackedFloat32Array, layer: PackedByteArray, view: int, rest: Array) -> void:
	var t0 := Time.get_ticks_usec()
	var r := {} if job.has("marks") else DamageField.press(d, field.lo, field.size, field.res, field.hull, job)
	r["mask"] = DamageMask.paint(layer, mask.w, mask.h, mask.lo, mask.size, view, job["ops"])
	if not rest.is_empty():
		var fresh: Array = []
		for i in rest.size():
			fresh.append(r["mask"]["image"] if i == view else DamageMask.to_image(rest[i], mask.w, mask.h))
		r["fresh"] = fresh
	r["ms"] = (Time.get_ticks_usec() - t0) / 1000.0
	_out = r
	_vorlauf = 2


## Steht für diesen Wagen ein größerer Schritt an?
func _work_waits() -> bool:
	return not (_coat.is_empty() and _todo.is_empty() and _shed.is_empty() and _jobs.is_empty()) or (_task >= 0 and WorkerThreadPool.is_task_completed(_task))


func _tick(delta: float) -> void:
	var t1 := Time.get_ticks_usec()
	# Je Bild nur eine größere Aufgabe: übernehmen, einen Folgeschritt, einen neuen Auftrag oder ein Trümmerteil
	var busy_now := true
	if _held < HOLD and not (car is PlayerCar) and not room() and _work_waits():
		_held += 1
	elif not _coat.is_empty():
		_held = 0
		_dress()
	elif _fine.ready():
		# vor der Übernahme: Kommt erst die Beule und dann das Netz, springt die Wand sichtbar um
		var t0 := Time.get_ticks_usec()
		look.refine(_fine.take())
		_time("netz", t0)
		cost["netz_da"] = maxf(float(cost.get("netz_da", 0.0)), float(Time.get_ticks_msec() - _fine_from))
	elif _task >= 0 and WorkerThreadPool.is_task_completed(_task) and not (_fine.pending() and Time.get_ticks_msec() - _fine_from < FINE_WAIT):
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		var t0 := Time.get_ticks_usec()
		_adopt(_out, _cur)
		_time("uebernehmen", t0)
	elif not _todo.is_empty():
		var t0 := Time.get_ticks_usec()
		var c: Callable = _todo.pop_front()
		c.call()
		_time(String(c.get_method()), t0)
	elif not _shed.is_empty():
		_shed_wheel(_shed.pop_front())
	else:
		busy_now = false
		_start()
	_flicker()
	if hinges.step(delta, not busy_now):
		look.put("dmg_part", _part)
		look.loose(hinges.loose_bits())
	if not (car is PlayerCar):
		var rb := body()
		mech.step(delta, 0.3, rb.linear_velocity.length() if rb != null else 0.0)      # der Spielerwagen ruft selbst mit Drehzahl und Gas
	_time("scharniere", t1)
	var t2 := Time.get_ticks_usec()
	_noise(delta)
	_time("klang", t2)
	if _mix < 1.0:
		var goal := 1.0
		if crush != null and crush.depth > 0.0:
			goal = clampf(crush.x / crush.depth, 0.0, 1.0)
		_mix = goal if crush != null and goal > _mix else minf(_mix + delta / 0.05, 1.0)
		if not _judged:
			_mix = minf(_mix, 0.9)                       # bei langen Bildern wäre die Einblendung sonst fertig, bevor Haube und Knicke feststehen
		look.put("dmg_mix", _mix)
		look.put("dmg_hood", _hood.lerp(_hood_new, _mix))
		look.put("dmg_lid", _lid.lerp(_lid_new, _mix))
		_put_kinks()
		if _mix >= 1.0:
			_hood = _hood_new
			_lid = _lid_new
			_calm = _calm_new
			for k in _kinks:
				k["was"] = k["amp"]
				k["new"] = false
			if _hit_from >= 0:
				cost["sichtbar"] = maxf(float(cost.get("sichtbar", 0.0)), float(Time.get_ticks_msec() - _hit_from))
				_hit_from = -1
	_time("bild", t1)


func _adopt(r: Dictionary, job: Dictionary) -> void:
	# Übernahme auf mehrere Bilder verteilt, je Bild ein Schritt: der Hauptthread soll beim Aufprall nicht stocken
	if job.has("marks"):
		_todo = [_show_marks.bind(r, job)]
		return
	_todo = [_judge_zones.bind(r, job), _burst.bind(r, job), _judge_parts.bind(r, job), _loosen.bind(job), _show_marks.bind(r, job)]
	last_ms = r["ms"]
	last_depth = r["depth"]
	field.adopt(r)
	if field.tex != null:
		look.put("dmg_field", field.tex)
		look.put("dmg_prev", field.prev)
		_put_hot()
		_mix = 0.0
		_judged = false
		look.put("dmg_mix", 0.0)


## Bauteile lösen und den neuen Zustand anzeigen
func _loosen(job: Dictionary) -> void:
	hinges.judge(job["sev"])
	mech.judge(job["sev"])
	for i in hinges.state:
		if hinges.state[i]["s"] == DamageParts.LOOSE:
			set_part_xf(i, hinges.pose(i, hinges.state[i]["ang"]))
	look.loose(hinges.loose_bits())
	for i in [13, 14]:
		# abgeknickt, mit der Tür aufgeschwungen oder vom Blech verschoben: das Glas stünde sonst frei in der Luft
		if parts.has(i) and (bool(parts[i]["gone"]) or hinges.loose(i) or hinges.loose(i - 10) or field.at(parts[i]["c"]).length() > 0.02):
			_view_glass(i, true)
	_push()
	if on_change.is_valid():
		on_change.call()


func _show_marks(r: Dictionary, job: Dictionary) -> void:
	mask.adopt([r["mask"]], r.get("fresh", []))
	look.put("dmg_mask", mask.tex)
	look.put("dmg_rub", job["rub"])


## Folgen der Verformung für Zonen, Haube, Scheiben, Leuchten und Räder
func _judge_zones(r: Dictionary, job: Dictionary) -> void:
	var depth: float = r["depth"]
	var cols: PackedFloat32Array = r["cols"]
	var mean := 0.0
	for c in cols:
		mean += c
	mean /= maxf(cols.size(), 1.0)
	var sev: float = job["sev"]
	var side: String = job["side"]
	var add := 0.55 * mean + 0.45 * depth
	match side:
		"front": front = clampf(front + add * 1.35, 0.0, 1.0)
		"rear": rear = clampf(rear + add * 1.35, 0.0, 1.0)
		"left": left = clampf(left + add * 2.4, 0.0, 1.0)
		"right": right = clampf(right + add * 2.4, 0.0, 1.0)
	total = clampf(1.0 - (1.0 - 0.65 * front) * (1.0 - 0.45 * rear) * (1.0 - 0.45 * left) * (1.0 - 0.45 * right), 0.0, 1.0)
	_panels()
	_crease(side, job)
	_judged = true
	if _windows.is_empty():
		_glass(sev, side, job["at"])
	else:
		_glass_bus(sev, side, job["at"])
	for k in wheel_dmg:
		var wl: Vector3 = wheel_pos.get(k, Vector3.ZERO)
		if wl == Vector3.ZERO:
			continue
		var d := field.at(wl)
		wheel_off[k] = d * 0.8
		wheel_dmg[k] = clampf(maxf(wheel_dmg[k], d.length() * 2.6), 0.0, 1.0)
		if d.length() > 0.46 and not wheel_lost[k]:
			wheel_lost[k] = true
			_shed.append(k)


## Zustand jedes Bauteils aus der Verformung an seinen Ecken
func _judge_parts(r: Dictionary, job: Dictionary) -> void:
	var depth: float = r["depth"]
	var sev: float = job["sev"]
	for i in parts:
		var p: Dictionary = parts[i]
		var worst := 0.0
		var lo := Vector3.ONE * INF
		var hi := -lo
		for c in 9:
			var q: Vector3 = p["c"]
			if c < 8:
				q = Vector3(p["hi"].x if c & 1 else p["lo"].x, p["hi"].y if c & 2 else p["lo"].y, p["hi"].z if c & 4 else p["lo"].z)
			var d := field.at(q)
			worst = maxf(worst, d.length())
			lo = lo.min(d)
			hi = hi.max(d)
		# Teile brechen, wenn sie sich verziehen, weniger, wenn sie nur im Ganzen mitwandern
		var strain := (hi - lo).length()
		p["hp"] = clampf(1.0 - strain * 1.6 - worst * (1.5 if i == 7 or i == 8 else 0.35), 0.0, 1.0)
		var fl := _flag[i]
		if i in PLASTIC:
			fl.y = clampf((strain * 1.6 + worst * 0.5 - 0.16) * 1.5, 0.0, 1.0)
		_flag[i] = fl
	if not _ids and _windows.is_empty() and depth > 0.05 and sev > 4.0:
		_glass_tram(sev, job["side"], job["at"])
	if parts.has(28):
		# der Motorblock wandert im Ganzen nach hinten, er wird nicht gestaucht
		_flag[28].z = 1.0
		_set_xf(28, Transform3D(Basis(), field.at(parts[28]["c"]) * 0.9))


## Haube und Heckdeckel knicken auf, wenn ihre Enden zusammenrücken
func _panels() -> void:
	if not _ids:
		return
	var zf: float = _meta["hood_front"]
	var zr: float = _meta["hood_rear"]
	var s := field.at(Vector3(0, _meta["hood_y0"], zf)).z - field.at(Vector3(0, _meta["hood_y1"], zr)).z
	s = maxf(s, 0.5 * (field.at(Vector3(0.55, _meta["hood_y0"], zf + 0.1)).z + field.at(Vector3(-0.55, _meta["hood_y0"], zf + 0.1)).z) - field.at(Vector3(0, _meta["hood_y1"], zr)).z)
	_hood_new = _buckle(_hood, absf(zr - zf), s, 0.46)
	if parts.has(2):
		var p: Dictionary = parts[2]
		var l: float = p["hi"].z - p["lo"].z
		var e := field.at(Vector3(0, p["hi"].y, p["lo"].z)).z - field.at(Vector3(0, p["hi"].y, p["hi"].z)).z
		_lid_new = _buckle(_lid, l, e, 0.24)


## Schwere Treffer brechen das Blech in wenige klare Knicke: Linien vom Aufprallpunkt aus, abwechselnd Grat und Kehle, bis kurz
## vor den Rand des Bauteils. Leichte und mittlere Treffer behalten ihre weichen Beulen. Ein Mast knickt früher als eine Wand.
func _crease(side: String, job: Dictionary) -> void:
	if not _ids:
		if hard > 1.5 and side != "top":
			_ridge(side, job)
		return
	var wall: bool = job.get("wall", false)
	if wall and side == "front":
		_cross(smoothstep(11.0, 16.0, float(job["sev"])))
	var k := smoothstep(18.0, 23.0, float(job["sev"])) if wall else smoothstep(12.0, 19.0, float(job["sev"]))
	if side in ["left", "right"]:
		k = smoothstep(7.0, 13.0, float(job["sev"]))      # die Tür hat kein Vorderhaus, das nachgibt: Sie knickt schon beim halben Tempo
	if k < 0.05:
		return
	_calm_new = maxf(_calm_new, k)
	var at: Vector3 = job["at"]
	match side:
		"front":
			if not wall:
				_fan(1, at, wall, k)
			for i in [9, 10]:
				_wing(i, at, wall, k, float(_meta.get("axle_f", -1.4)), 1.0)
		"rear":
			_fan(2, at, wall, k)
			for i in [11, 12]:
				_wing(i, at, wall, k, float(_meta.get("axle_r", 1.4)), -1.0)
		_:
			for i in ([3, 5, 9, 11] if side == "left" else [4, 6, 10, 12]):
				if parts.has(i) and at.z > parts[i]["lo"].z + 0.05 and at.z < parts[i]["hi"].z - 0.05:
					_star(i, at, k)
					break


## Bus, Bahn und Lkw: Die Beplankung knickt in Höhe des Stoßfängers waagerecht ein, darüber laufen zwei Grate schräg nach oben aus
func _ridge(side: String, job: Dictionary) -> void:
	var k := smoothstep(5.0, 10.5, float(job["sev"]))
	if k < 0.05:
		return
	_calm_new = maxf(_calm_new, 0.6 * k)
	var sd: Array = DamageField.SIDES[side]
	var along := Vector3.ZERO
	along[sd[2]] = 1.0
	var o: Vector3 = job["at"]
	o.y = clampf(o.y, 0.50, 0.80)
	o[sd[0]] = DamageField.hull_at(field.hull[side], o[sd[2]], o[sd[3]])      # ohne Bauteilnummern hält der Shader die Knicke daran auf dieser Wagenseite
	for j in 4:
		var s := 1.0 if j % 2 == 0 else -1.0
		var g := deg_to_rad(_rng.randf_range(-5.0, 5.0) if j < 2 else _rng.randf_range(48.0, 64.0))
		var t := along * s * cos(g) + Vector3.UP * sin(g)
		var a := o + (Vector3.ZERO if j < 2 else along * s * _rng.randf_range(0.20, 0.35) + Vector3.UP * 0.05)
		_kink(0, a, t, Vector3.UP * cos(g) - along * s * sin(g), _rng.randf_range(0.85, 1.05) if j < 2 else _rng.randf_range(0.50, 0.65), (-1.0 if j < 2 else 0.8) * lerpf(0.010, 0.026, k))


## Breite Front: Die Haube stellt sich zum Dach auf. Ihr First ist ein Knick quer über das ganze Blech, davor liegt eine kürzere Kehle.
## An der Vorderkante reißt sie ein. Ohne diese Linien wölbte sie sich glatt und rund wie ein Kissen
func _cross(k: float) -> void:
	if k < 0.05 or not parts.has(1) or bool(parts[1]["gone"]) or _hood_new.x < 0.03:
		return
	_calm_new = maxf(_calm_new, 0.75 * k)
	var have := false
	for old in _kinks:
		if int(old["part"]) == 1:                          # Falten eines früheren Treffers bleiben, wo sie sind, und werden tiefer
			have = true
			old["amp"] = signf(old["amp"]) * maxf(absf(old["amp"]), lerpf(0.008, 0.024, k))
	if have:
		return
	var a: Vector3 = parts[1]["lo"]
	var b: Vector3 = parts[1]["hi"]
	var hw := b.x * 0.98
	var zf: float = _meta["hood_front"]
	var l: float = float(_meta["hood_rear"]) - zf
	var dir := 1.0 if _rng.randf() < 0.5 else -1.0
	# First: genau auf der Knickkante aus _buckle(). Die Linie läuft über den Rand hinaus, damit er dort nicht abflacht
	var t := Vector3(1.0, 0.0, l * _hood_new.z / 0.8).normalized() * dir
	_kink(1, Vector3(0.0, b.y, zf + l * _hood_new.y) - t * hw, t, Vector3(-t.z, 0.0, t.x), 2.9 * hw, lerpf(0.012, 0.030, k), true)
	# Kehle davor, von der anderen Seite her, sie verliert sich hinter der Mitte
	var g := deg_to_rad(_rng.randf_range(5.0, 11.0))
	t = Vector3(-dir * cos(g), 0.0, sin(g))
	_kink(1, Vector3(dir * hw, b.y, zf + l * _hood_new.y * _rng.randf_range(0.40, 0.52)), t, Vector3(-t.z, 0.0, t.x), 1.9 * hw, -lerpf(0.010, 0.024, k), true)
	# Einriss, von seinem Ende läuft ein kurzer Knick weiter
	var x := -dir * hw * _rng.randf_range(0.22, 0.40)
	var deep := lerpf(0.06, 0.15, k)
	_rip = PackedVector4Array([Vector4(x, a.z, deep, lerpf(0.004, 0.013, k)), Vector4(x + dir * hw * _rng.randf_range(0.62, 0.85), a.z, deep * 0.45, 0.005)])
	t = Vector3(0.18 * dir, 0.0, 1.0).normalized()
	_kink(1, Vector3(x, b.y, a.z + deep), t, Vector3(t.z, 0.0, -t.x), 0.55 * l, lerpf(0.008, 0.017, k))


## Fächer über Haube oder Heckdeckel. Eine hohe Heckklappe knickt in ihrer Fläche nach oben, ein Deckel nach vorn
func _fan(i: int, at: Vector3, wall: bool, k: float) -> void:
	if not parts.has(i) or bool(parts[i]["gone"]):
		return
	var a: Vector3 = parts[i]["lo"]
	var b: Vector3 = parts[i]["hi"]
	var up := i == 2 and b.y - a.y > 1.15 * (b.z - a.z)
	var ax := Vector3.UP if up else (Vector3.BACK if i == 1 else Vector3.FORWARD)
	var o := Vector3(0.0, (b.y if i == 1 else lerpf(a.y, b.y, 0.35)), a.z + 0.03 if i == 1 else b.z - 0.03)
	var deep := (b.y - o.y if up else b.z - a.z) * 0.93
	var hw := b.x * 0.95
	var n := 2 + int(roundf(k * 2.0))
	for j in n:
		var g := deg_to_rad(lerpf(-54.0, 54.0, j / float(n - 1)) + _rng.randf_range(-8.0, 8.0))
		var x := clampf(at.x, -0.7 * hw, 0.7 * hw)
		if wall:
			# breite Front: die Knicke beginnen verteilt an der Vorderkante und laufen zur Mitte
			x = hw * (lerpf(-0.62, 0.62, j / float(n - 1)) + _rng.randf_range(-0.08, 0.08))
			g *= -0.65
		var l := minf(deep / cos(g), (hw - x * signf(g)) / maxf(absf(sin(g)), 0.01))
		_kink(i, Vector3(x, o.y, o.z), ax * cos(g) + Vector3.RIGHT * sin(g), Vector3.RIGHT * cos(g) - ax * sin(g), l, (1.0 if j % 2 == 0 else -0.8) * lerpf(0.013, 0.027, k))


## Kotflügel und Seitenwand: ein Grat von der Leuchte schräg nach oben, eine Kehle von der Oberkante zum Radlauf
func _wing(i: int, at: Vector3, wall: bool, k: float, axle: float, dir: float) -> void:
	if not parts.has(i) or bool(parts[i]["gone"]):
		return
	var a: Vector3 = parts[i]["lo"]
	var b: Vector3 = parts[i]["hi"]
	var mine := signf(at.x) == (-1.0 if i % 2 == 1 else 1.0)
	var w := k * (1.0 if wall else (0.55 if absf(at.x) < 0.3 else (1.0 if mine else 0.25)))
	var top := minf(b.y, float(_meta.get("hood_y1", 1.05)))
	var z := (a.z if dir > 0.0 else b.z) + dir * 0.14
	var t := Vector3(0, _rng.randf_range(0.30, 0.42), dir).normalized()
	_kink(i, Vector3(0, lerpf(a.y, top, 0.62), z), t, Vector3(0, -t.z, t.y), minf(0.70, (top - lerpf(a.y, top, 0.62)) / t.y * 1.1), lerpf(0.008, 0.021, w))
	t = Vector3(0, -1.0, -dir * _rng.randf_range(0.25, 0.45)).normalized()
	_kink(i, Vector3(0, top - 0.02, axle - dir * 0.14), t, Vector3(0, -t.z, t.y), 0.38, -lerpf(0.007, 0.017, w))


## Seitentreffer: Stern um den Einschlag, unterhalb der Fensterlinie
func _star(i: int, at: Vector3, k: float) -> void:
	if bool(parts[i]["gone"]):
		return
	var a: Vector3 = parts[i]["lo"]
	var b: Vector3 = parts[i]["hi"]
	var top := minf(b.y, float(_meta.get("hood_y1", 1.05)) - 0.05)
	var o := Vector3(0, clampf(at.y, a.y + 0.2, top - 0.2), clampf(at.z, a.z + 0.15, b.z - 0.15))
	for j in 4:
		var g := deg_to_rad(38.0 + 90.0 * j + _rng.randf_range(-14.0, 14.0))
		var t := Vector3(0, sin(g), cos(g))
		var l := minf(((top if t.y > 0.0 else a.y) - o.y) / t.y, ((b.z if t.z > 0.0 else a.z) - o.z) / t.z) * 0.95
		_kink(i, o, t, Vector3(0, -t.z, t.y), l, (1.0 if j % 2 == 0 else -0.8) * lerpf(0.010, 0.032, k))


## Eine Knicklinie: a Anfang, t Richtung, m quer dazu (beide in der Fläche), l Länge, amp Höhe (negativ = Kehle). Ein weiterer
## Treffer vertieft die vorhandenen Knicke des Bauteils, neue Linien kämen einem durchgehenden Muster gleich
func _kink(part: int, a: Vector3, t: Vector3, m: Vector3, l: float, amp: float, straight := false) -> void:
	var have := false
	for k in _kinks:
		if int(k["part"]) == part and not bool(k["new"]) and (_ids or (k["a"] as Vector3).distance_to(a) < 1.2):      # ein Bus ist lang, dort hat jede Stelle ihre Knicke
			have = true
			k["amp"] = signf(k["amp"]) * maxf(absf(k["amp"]), absf(amp))
	if not have and _kinks.size() < KINKS and l > 0.15:
		_kinks.append({"part": part, "a": a, "t": t, "m": m, "l": l, "amp": amp, "was": 0.0, "new": true, "straight": straight})


## Bereich, in dem der Shader Ecken verschiebt. Knicke laufen über das verschobene Blech hinaus aus und zählen mit
func _put_hot() -> void:
	var box := field.hot
	for k: Dictionary in _kinks:
		box = box.merge(AABB(k["a"], Vector3.ZERO).expand((k["a"] as Vector3) + (k["t"] as Vector3) * float(k["l"])).grow(0.25))
	look.put("dmg_hot_lo", box.position)
	look.put("dmg_hot_hi", box.end)


func _put_kinks() -> void:
	if _kinks.is_empty():
		return
	var v := PackedVector4Array()
	v.resize(KINKS * 3)
	for i in _kinks.size():
		var k: Dictionary = _kinks[i]
		var a: Vector3 = k["a"]
		var t: Vector3 = k["t"]
		var m: Vector3 = k["m"]
		v[i * 3] = Vector4(a.x, a.y, a.z, float(k["part"]) + (0.25 if k["straight"] else 0.0))      # Nachkommateil: kaum gebogen
		v[i * 3 + 1] = Vector4(t.x, t.y, t.z, k["l"])
		v[i * 3 + 2] = Vector4(m.x, m.y, m.z, lerpf(k["was"], k["amp"], _mix))
	_put_hot()
	look.put("dmg_kink", v)
	look.put("dmg_kinks", _kinks.size())
	look.put("dmg_rip", _rip)
	look.put("dmg_calm", lerpf(_calm, _calm_new, _mix))


func _buckle(old: Vector4, l: float, short: float, top: float) -> Vector4:
	if short < 0.02:
		return old
	short = minf(short, l * 0.7)
	var hgt := minf(0.5 * sqrt(maxf(l * l - (l - short) * (l - short), 0.0)) * 0.72, top)
	if hgt <= old.x:
		return old
	var o := old
	if old.x < 0.001:
		o = Vector4(0, _rng.randf_range(0.42, 0.56), _rng.randf_range(-0.05, 0.05), _rng.randf_range(-0.35, 0.35))
	return Vector4(hgt, o.y, o.z, o.w)


## Busse: Verbundglas vorn reißt und bleibt stehen, die übrigen Scheiben zerfallen, wenn sich ihr Rahmen verzieht oder der
## Stoß direkt unter ihnen sitzt. Leuchten erlöschen, sobald das Blech an ihrer Stelle nachgibt.
func _glass_bus(sev: float, side: String, at: Vector3) -> void:
	var used := 0
	for p in _windows:
		used = maxi(used, p["slot"])
	for p in _windows:
		var c: Vector3 = p["c"]
		var s: Vector3 = p["s"]
		if p["kind"] == "front":
			if side == "front" and sev > 3.0:
				var w := clampf((sev - 2.0) / 14.0, 0.08, 0.9)
				if w > _pane[0].w:
					var x := _pane[0].x if _pane[0].w > 0.01 else clampf(at.x, -s.x * 0.85, s.x * 0.85)
					_pane[0] = Vector4(x, clampf(at.y + 0.75, c.y - s.y * 0.7, c.y), c.z, w)
			continue
		if int(p["slot"]) > 0 or used >= 7:
			continue
		var lo := Vector3.ONE * INF
		var hi := -lo
		for k in 4:
			var d := field.at(c + Vector3(s.x if k & 1 else -s.x, s.y if k & 2 else -s.y, s.z if k & 1 else -s.z))
			lo = lo.min(d)
			hi = hi.max(d)
		var gap := absf(at.z - c.z) - s.z if p["kind"] == "side" else absf(at.x - c.x) - s.x
		var facing: bool = (side == "left" and c.x < 0.0) or (side == "right" and c.x > 0.0) if p["kind"] == "side" else side == "rear"
		if (hi - lo).length() < 0.05 and not (facing and gap < 0.15 and sev > 6.0):
			continue
		used += 1
		p["slot"] = used
		_pane[used] = Vector4(c.x, c.y, c.z, 1.0)
		_was[used] = 1.0
		_box[used] = Vector4(maxf(s.x, 1.0) if s.x < 0.1 else s.x, s.y, maxf(s.z, 1.0) if s.z < 0.1 else s.z, 0.0)
		_crumbs.append([c, 4.0 * s.y * maxf(s.x, s.z)])
	if not _crumbs.is_empty():
		look.put("dmg_box", _box)
	glass_level = 2 if used > 0 else (1 if _pane[0].w > 0.01 else 0)
	for i in 4:
		var q := Vector3(0.95 if i % 2 == 1 else -0.95, 0.75, field.lo.z + DamageField.PAD.z + 0.12 if i < 2 else field.lo.z + field.size.z - DamageField.PAD.z - 0.12)
		lamp[8 + i] = maxf(float(lamp[8 + i]), clampf(field.at(q).length() * 10.0 - 0.10, 0.0, 1.0))      # aus ab 7 cm
	head_dmg = 0.5 * (smoothstep(0.5, 0.6, lamp[8]) + smoothstep(0.5, 0.6, lamp[9]))


## Bahn: Verbundglas ringsum. Es reißt die Scheibe über der Einschlagstelle, und nur sie: In die Nachbarscheibe laufen keine Risse.
## Bis zu vier Scheiben je Abschnitt, halbe Maße in dmg_box 0 bis 3, Mitte in 4 bis 7
func _glass_tram(sev: float, side: String, at: Vector3) -> void:
	if side == "top":
		return
	var sd: Array = DamageField.SIDES[side]
	var best := []
	var near := 0.6
	for p: Array in DamageLook.tram_panes(_model_key):
		var c: Vector3 = p[0]
		var s: Vector3 = p[1]
		var flat := s.x < s.z if side in ["left", "right"] else s.x > s.z
		if not flat or c[sd[0]] * float(sd[1]) > 0.0 or c.y - s.y < 1.0:
			continue                                       # andere Wagenseite, oder das untere Feld einer Tür
		var d := absf(at[sd[2]] - c[sd[2]]) - s[sd[2]]
		if d < near:
			near = d
			best = p
	if best.is_empty():
		return
	var mid: Vector3 = best[0]
	var half: Vector3 = best[1]
	if _box.is_empty():
		_box.resize(8)
		_box.fill(Vector4.ZERO)
	var w := clampf(sev / 22.0, 0.1, 0.8)
	for i in 4:
		if _pane[i].w < 0.01:
			var q := mid
			q[sd[2]] = clampf(at[sd[2]], mid[sd[2]] - 0.8 * half[sd[2]], mid[sd[2]] + 0.8 * half[sd[2]])
			q.y = clampf(at.y + 0.75, mid.y - 0.75 * half.y, mid.y)
			_pane[i] = Vector4(q.x, q.y, q.z, w)
			_box[i] = Vector4(half.x, half.y, half.z, 0.0)
			_box[4 + i] = Vector4(mid.x, mid.y, mid.z, 0.0)
			look.put("dmg_box", _box)
			return
		if Vector3(_box[4 + i].x, _box[4 + i].y, _box[4 + i].z).distance_to(mid) < 0.01:
			_pane[i].w = maxf(_pane[i].w, w)               # schon gerissen: Der Sprung wächst von seinem Ursprung aus weiter
			return


func _glass(sev: float, side: String, at: Vector3) -> void:
	var broken := 0
	var cracked := 0
	for i in DamageLook.NPANES:
		var pd: Dictionary = _meta.get("panes", {}).get(str(i), {})
		if pd.is_empty():
			continue
		var c := Vector3(pd["c"][0], pd["c"][1], pd["c"][2])
		var s := Vector3(pd["s"][0], pd["s"][1], pd["s"][2]) * 0.5
		var lo := Vector3.ONE * INF
		var hi := -lo
		for k in 5:
			var q := c
			if k < 4:
				q += Vector3(s.x if k & 1 else -s.x, s.y if k & 2 else -s.y, (s.z if k & 1 else -s.z) if s.z > s.x else (s.z if k & 2 else -s.z))
			var d := field.at(q)
			lo = lo.min(d)
			hi = hi.max(d)
		var strain := (hi - lo).length()
		var p := _pane[i]
		var w := p.w
		if i == 0:
			var hit := clampf(strain * 5.0, 0.0, 0.9) if strain > 0.012 else 0.0
			if side == "front" and sev > 9.0:
				hit = maxf(hit, clampf((sev - 9.0) / 22.0, 0.08, 0.6))
			if hit > w:
				if w < 0.01:
					p = Vector4(clampf(at.x * 0.6 + _rng.randf_range(-0.25, 0.25), -s.x * 0.8, s.x * 0.8), c.y - s.y * _rng.randf_range(0.2, 0.75), c.z - s.z * 0.5, 0.0)
				w = hit
		elif i >= 8:
			var d := field.at(c).length()
			w = maxf(w, clampf(d * 5.5 + strain * 2.5 - 0.10, 0.0, 1.0))
			if lamp.has(i):
				lamp[i] = w
		elif strain > 0.055 or (strain > 0.02 and sev > 6.0 and side in ["left", "right", "top"]):
			w = 1.0
		p.w = w
		_pane[i] = p
		if i < 8:
			if w >= 1.0:
				broken += 1
			elif w > 0.01:
				cracked += 1
	glass_level = 2 if broken > 0 else (1 if cracked > 0 else 0)
	glass_dmg = broken * 20.0 + cracked * 8.0
	head_dmg = 0.5 * (smoothstep(0.5, 0.6, lamp[8]) + smoothstep(0.5, 0.6, lamp[9]))
