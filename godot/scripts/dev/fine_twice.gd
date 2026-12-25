extends SceneTree
## Was geschieht, wenn ein Bus getroffen wird, während das feinere Netz noch gerechnet wird (Entwickler, ohne Bild)?
##   godot --headless --path . -s res://scripts/dev/fine_twice.gd
## Vier Busse: ein Treffer; zwei Treffer kurz nacheinander; der Bus verschwindet im Bild nach dem Treffer; er wird mitten in der Rechnung
## repariert und danach neu getroffen. Geprüft wird: Der Schaden erscheint erst mit dem feineren Netz und binnen CarDamage.FINE_WAIT,
## das Netz enthält alle Trefferstellen, nach der Reparatur steht das Original wieder da, und niemand meldet einen Fehler.

const NAMES := ["einmal", "zweimal", "verschwindet", "repariert"]
const SPOT := Vector3(1.26, 0.8, -1.0)
const NEXT := 3.0                 # so weit daneben sitzt der zweite Treffer (m)


class Ground extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


class Ear extends Logger:
	var n := 0

	func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING:
			n += 1


var ear := Ear.new()
var rows: Array = []
var heil: Array = []              # Netze des heilen Busses je Fahrzeug: [[MeshInstance3D, Netz], ...]
var n := 0
var early := 0
var t0 := 0


func _initialize() -> void:
	OS.add_logger(ear)
	process_frame.connect(_frame)


func _frame() -> void:
	n += 1
	if n == 2:
		_setup()
	if n < 10:
		return
	if n == 10:
		t0 = Time.get_ticks_msec()
		for i in 4:
			_hit(i, 0.0)
	if n == 11:
		rows[2].free()
	if n == 12:
		_hit(1, NEXT)
		rows[3].damage.repair()
		for e: Array in heil[3]:
			if (e[0] as MeshInstance3D).mesh != e[1]:
				early += 100
	if n == 16:
		_hit(3, NEXT)
	for i in [0, 1, 3]:
		var d: CarDamage = rows[i].damage
		early += int(d != null and d._mix < 1.0 and d.field.tex != null and d.look.refined == 0)
	if Time.get_ticks_msec() - t0 > 2500:
		_report()


func _setup() -> void:
	var ground := Ground.new()
	root.add_child(ground)
	var traffic := Traffic.new()
	traffic.enabled = false
	root.add_child(traffic)
	traffic.terrain = ground
	traffic.player = ground
	traffic.ignore_player = true
	for i in 4:
		var x := 60.0 * i
		traffic.add_graph({"nodes": [{"id": 0, "pos": [x, 0.0, 0.0]}, {"id": 1, "pos": [x, 0.0, -3000.0]}],
			"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 3000.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
			"pts": [[x, 0.0, 0.0], [x, -1500.0, 0.0], [x, -3000.0, 0.0]]}]})
		var bus := BusCar.new()
		traffic.add_child(bus)
		bus.is_bus = true
		bus.setup(traffic, "bus_solo.glb", Color(0.79, 0.575, 0.07), i, 1, 40.0)
		bus.set_physics_process(false)
		rows.append(bus)
		var l: Array = []
		for mi: MeshInstance3D in bus.model_root.find_children("*", "MeshInstance3D", true, false):
			l.append([mi, mi.mesh])
		heil.append(l)


func _hit(i: int, dz: float) -> void:
	var bus: BusCar = rows[i]
	var x := bus.model_root.global_transform
	bus.player_impact(-x.basis.x * 1.15 * 50.0 / 3.6 * 1500.0 / (1500.0 + bus.mass_kg()), 0.0, x * (SPOT + Vector3(0, 0, dz)), x.basis.x)


func _report() -> void:
	var bad := 0
	for i in 4:
		if i == 2:
			print("DOPPELT %-13s gut: Bus im Bild nach dem Treffer entfernt, %d Aufträge offen" % [NAMES[i], DamageFine._tasks.size()])
			continue
		var d: CarDamage = rows[i].damage
		var want: int = [1, 2, 0, 1][i]
		# feine Kanten an jeder Trefferstelle: kurze Kanten der Seitenwand im Umkreis zählen
		var ok: bool = d.look.refined > 0 and d._fine.spots.size() == want and not d._fine.pending() and float(d.cost.get("sichtbar", 1e9)) < CarDamage.FINE_WAIT + 150.0
		var tight := PackedInt32Array()
		for dz: float in ([0.0] if i == 0 else ([0.0, NEXT] if i == 1 else [NEXT])):
			tight.append(_points(rows[i], SPOT + Vector3(0, 0, dz)))
			ok = ok and tight[-1] > 60
		bad += int(not ok)
		print("DOPPELT %-13s %s: Netz %d mal getauscht nach %.0f ms, Schaden ganz zu sehen nach %.0f ms, Einsetzen %.2f ms, Ecken je Stelle %s, Tiefe %.2f m" % [
			NAMES[i], "gut" if ok else "FALSCH", d.look.refined, d.cost.get("netz_da", -1.0), d.cost.get("sichtbar", -1.0), d.cost.get("netz", -1.0), tight, d.last_depth])
		d.repair()
		for e: Array in heil[i]:
			if (e[0] as MeshInstance3D).mesh != e[1]:
				bad += 1
				print("     nach der Reparatur steht an %s nicht das Original" % e[0].name)
	print("URTEIL Doppelt: %d falsch, Schaden %d Bilder vor dem Netz zu sehen, %d Fehlermeldungen" % [bad, early, ear.n])
	quit(1 if bad + early + ear.n > 0 else 0)


## Ecken der Karosserie im Umkreis von 0,4 m
func _points(bus: BusCar, at: Vector3) -> int:
	var c := 0
	var mi := bus.model_root.find_child("Body", true, false) as MeshInstance3D
	for s in mi.mesh.get_surface_count():
		for p: Vector3 in mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
			c += int(p.distance_to(at) < 0.4)
	return c
