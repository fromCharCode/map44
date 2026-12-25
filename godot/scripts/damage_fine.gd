class_name DamageFine
extends RefCounted
## Feineres Netz an der Trefferstelle von Bus, Bahn und Lkw. Diese Fahrzeuge beulen über ihr Originalnetz, dessen Ecken an der
## Seitenwand über einen halben Meter auseinanderliegen: Eine Beule fiele dazwischen. Beim Treffer teilt ein Nebenfaden die Kanten rund
## um die Stelle bis auf EDGE, nach außen hin immer gröber. Das heile Fahrzeug behält sein Netz.
## Ob eine Kante geteilt wird, hängt nur von ihren beiden Endpunkten ab. Nachbarflächen, auch solche mit anderem Werkstoff, teilen sie
## deshalb gleich, und beim Verformen reißt nichts auf.
## Die Netzdaten kommen aus damage/fine/<Name>.json (tools/damage/mesh_data.py).

const EDGE := 0.09                # längste Kante in der getroffenen Zone (m)
const SOFT := 0.55                # so viel länger darf sie je Meter Abstand sein
const REACH := 0.6               # weiter weg von der Zone wird kaum noch geteilt (m), sonst liefe eine lange Kante durch das halbe Fahrzeug
const GROW := 0.1                 # um so viel wächst die Reichweite je Meter Kantenlänge. Ohne das Wachsen gälte eine lange Kante knapp jenseits
                                  # der Grenze als fern, jede Kante dicht daneben als nah, und dazwischen halbierte sich das Netz ohne Ende
const DEEPEST := 24               # Notbremse: so oft wird ein Dreieck höchstens hintereinander geteilt
const CELL := 0.5                 # Länge einer Zelle in mesh_data.py (m)
const ZONES := 3                  # so viele Stellen je Fahrzeug, danach bleibt es bei der Teilung

static var _base := {}            # Name -> Netzdaten, nur im Hauptfaden beschrieben
static var _tasks: Array = []     # [Nummer, Auftrag]: Auch ein Auftrag, dessen Fahrzeug verschwunden ist, muss abgeholt werden

var spots: Array = []             # Aufträge der Treffer: {"side", "at", "obst", "hull", ...}, siehe CarDamage._grid()
var last_ms := 0.0                # Rechenzeit im Nebenfaden
var _key := ""
var _job: Job
var _again := false


## Neue Trefferstelle. key wie in glass_bus.json, job der Auftrag für die Verformung, hull die Außenhaut dieser Seite
func hit(key: String, job: Dictionary, hull: Dictionary) -> void:
	if spots.size() >= ZONES or key == "":
		return
	for s: Dictionary in spots:
		if s["side"] == job["side"] and (s["at"] as Vector3).distance_to(job["at"]) < 0.5:
			return
	var spot := {"hull": hull}
	for k in ["side", "at", "obst", "u0", "u1", "v0", "v1", "nu", "nv"]:
		if job.has(k):
			spot[k] = job[k]
	spots.append(spot)
	_key = key.replace(".glb:", "_").trim_suffix(".glb")
	if _job != null:
		_again = true
		return
	_send()


## Liegt ein fertiges Netz bereit? Einmal je Bild fragen
func ready() -> bool:
	if _job == null:
		return false
	if _wartet:
		if _vorlauf != 1:
			_wartet = false
			_los()
		return false
	_reap()
	if not _job.done:
		return false
	if not _base.has(_key):
		_base[_key] = _job.base
	if _again:
		_again = false
		_send()                            # inzwischen kam ein weiterer Treffer dazu, er fehlt in diesem Netz noch
		return false
	return true


## Wird noch gerechnet?
func pending() -> bool:
	return _job != null


## {Knotenname: Netz}
func take() -> Dictionary:
	var out := _job.out
	last_ms = _job.ms
	_job = null
	return out


func clear() -> void:
	spots.clear()
	_job = null
	_again = false
	_wartet = false


func _send() -> void:
	_job = Job.new()
	_job.key = _key
	_job.base = _base.get(_key, {})
	_job.spots = spots.duplicate()
	if _vorlauf == 1:
		_wartet = true
	else:
		_los()


static var _vorlauf := 0         # 1 = das erste Netz überhaupt wird gerechnet, solange allein (siehe parallel.gd), 2 = vorbei
var _wartet := false


static func _rechnen(j: Job) -> void:
	j.run()
	_vorlauf = 2


func _los() -> void:
	_vorlauf = maxi(_vorlauf, 1)
	# nachrangig: Die Verformung selbst rechnet im selben Vorrat an Fäden und geht vor
	_tasks.append([WorkerThreadPool.add_task(_rechnen.bind(_job), false, "Netz an der Trefferstelle"), _job])


static func _reap() -> void:
	for i in range(_tasks.size() - 1, -1, -1):
		if WorkerThreadPool.is_task_completed(_tasks[i][0]):
			WorkerThreadPool.wait_for_task_completion(_tasks[i][0])
			(_tasks[i][1] as Job).done = true
			_tasks.remove_at(i)


## {"z0", "nodes": {Name: {"off", "surf": [[Lage, Normale, UV, Ecken, Zellen]]}}}, leer, wenn die Datei fehlt
static func read(key: String) -> Dictionary:
	var path := DamageLook.DIR + "fine/" + key + ".json"
	if not FileAccess.file_exists(path):
		return {}
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var raw := Marshalls.base64_to_raw(j["data"]).decompress(int(j["size"]), FileAccess.COMPRESSION_DEFLATE)
	var at := 0
	var nodes := {}
	for nm: String in j["nodes"]:
		var n: Dictionary = j["nodes"][nm]
		var surf: Array = []
		for s: Array in n["surf"]:
			var np := int(s[0])
			var nu := int(s[1])
			var ni := int(s[2])
			var pos := raw.slice(at, at + np * 12).to_vector3_array()
			at += np * 12
			var nor := raw.slice(at, at + np * 12).to_vector3_array()
			at += np * 12
			var uv := raw.slice(at, at + nu * 8).to_vector2_array()
			at += nu * 8
			var idx := raw.slice(at, at + ni * 4).to_int32_array()
			at += ni * 4
			var tab: Array[PackedInt32Array] = []
			for c: float in s[3]:
				tab.append(raw.slice(at, at + int(c) * 4).to_int32_array())
				at += int(c) * 4
			surf.append([pos, nor, uv, idx, tab])
		nodes[nm] = {"off": Vector3(n["off"][0], n["off"][1], n["off"][2]), "surf": surf}
	return {"z0": float(j["z0"]), "nodes": nodes}


## Ein Auftrag für den Nebenfaden. Er hält alles, was er braucht, selbst: Das Fahrzeug darf währenddessen verschwinden
class Job extends RefCounted:
	var key := ""
	var base := {}
	var spots: Array = []
	var zones: Array[AABB] = []
	var out := {}
	var ms := 0.0
	var done := false
	var _off := Vector3.ZERO
	var _p: PackedVector3Array
	var _n: PackedVector3Array
	var _u: PackedVector2Array
	var _mids := {}

	func run() -> void:
		var t0 := Time.get_ticks_usec()
		if base.is_empty():
			base = DamageFine.read(key)
		for s: Dictionary in spots:
			zones.append(_box(s))
		for nm: String in base.get("nodes", {}):
			var m := _node(base["nodes"][nm])
			if m != null:
				out[nm] = m
		ms = (Time.get_ticks_usec() - t0) / 1000.0

	## Wo der Gegner das Blech eingedrückt hat, dazu etwas Rand und die Tiefe bis zur Innenwand
	func _box(s: Dictionary) -> AABB:
		var sd: Array = DamageField.SIDES[s["side"]]
		var lo := Vector3.ONE * INF
		var hi := -lo
		var obst: PackedFloat32Array = s.get("obst", PackedFloat32Array())
		for i in obst.size():
			if absf(obst[i]) > 1e8:
				continue
			var p := Vector3.ZERO
			p[sd[2]] = lerpf(s["u0"], s["u1"], (i % int(s["nu"])) / float(int(s["nu"]) - 1))
			p[sd[3]] = lerpf(s["v0"], s["v1"], (i / int(s["nu"])) / float(int(s["nv"]) - 1))
			p[sd[0]] = DamageField.hull_at(s["hull"], p[sd[2]], p[sd[3]])
			if (obst[i] - p[sd[0]]) * float(sd[1]) > -0.02:
				lo = lo.min(p)
				hi = hi.max(p)
		if lo.x > hi.x:
			lo = s["at"] - Vector3.ONE * 0.35
			hi = s["at"] + Vector3.ONE * 0.35
		return AABB(lo, hi - lo).grow(0.18)

	func _node(b: Dictionary) -> ArrayMesh:
		_off = b["off"]
		var made: Array = []
		var changed := false
		for s: Array in b["surf"]:
			changed = _surface(s, made) or changed
		if not changed:
			return null
		var m := ArrayMesh.new()
		for arr: Array in made:
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		return m

	func _surface(s: Array, made: Array) -> bool:
		# Kopien: Packed-Felder werden als Verweis übergeben, sonst wüchse der gemeinsame Bestand mit jedem Treffer
		_p = (s[0] as PackedVector3Array).duplicate()
		_n = (s[1] as PackedVector3Array).duplicate()
		_u = (s[2] as PackedVector2Array).duplicate()
		_mids = {}
		var idx := (s[3] as PackedInt32Array).duplicate()
		var tab: Array[PackedInt32Array] = s[4]
		var add := PackedInt32Array()
		var cuts: Array = []                          # [Dreieck, Anfang, Ende] seiner Teile in add
		var seen := {}
		var wide := REACH + GROW * CELL * tab.size()      # keine Kante ist länger als das Fahrzeug
		for z in zones:
			var first := clampi(int((z.position.z - wide - base["z0"]) / CELL) - 1, 0, tab.size() - 1)
			var last := clampi(int((z.end.z + wide - base["z0"]) / CELL) + 1, 0, tab.size() - 1)
			for c in range(first, last + 1):
				for t in tab[c]:
					if seen.has(t):
						continue
					seen[t] = true
					var before := add.size()
					_split(idx[t * 3], idx[t * 3 + 1], idx[t * 3 + 2], add, 0)
					if add.size() == before + 3:
						add.resize(before)                # unverändert, das Dreieck bleibt an seinem Platz
					else:
						cuts.append([t, before, add.size()])
		if not cuts.is_empty():
			# Die Teile kommen an die Stelle ihres Dreiecks. Scheiben schreiben keine Tiefe, bei ihnen entscheidet die Reihenfolge,
			# was vorn liegt: Hinten angehängt läge die innere Glasfläche plötzlich über der äußeren
			cuts.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
			var whole := PackedInt32Array()
			var from := 0
			for c: Array in cuts:
				whole.append_array(idx.slice(from, int(c[0]) * 3))
				whole.append_array(add.slice(c[1], c[2]))
				from = int(c[0]) * 3 + 3
			whole.append_array(idx.slice(from))
			idx = whole
		var arr: Array = []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = _p
		arr[Mesh.ARRAY_NORMAL] = _n
		if not _u.is_empty():
			arr[Mesh.ARRAY_TEX_UV] = _u
		arr[Mesh.ARRAY_INDEX] = idx
		made.append(arr)
		return not cuts.is_empty()

	func _split(i: int, j: int, k: int, add: PackedInt32Array, deep: int) -> void:
		var on := deep < DEEPEST
		var ab := _mid(i, j) if on else -1
		var bc := _mid(j, k) if on else -1
		var ca := _mid(k, i) if on else -1
		match int(ab >= 0) + int(bc >= 0) * 2 + int(ca >= 0) * 4:
			0:
				add.append(i)
				add.append(j)
				add.append(k)
			1:
				_split(i, ab, k, add, deep + 1)
				_split(ab, j, k, add, deep + 1)
			2:
				_split(j, bc, i, add, deep + 1)
				_split(bc, k, i, add, deep + 1)
			4:
				_split(k, ca, j, add, deep + 1)
				_split(ca, i, j, add, deep + 1)
			3:
				_split(ab, j, bc, add, deep + 1)
				_split(i, ab, bc, add, deep + 1)
				_split(i, bc, k, add, deep + 1)
			6:
				_split(bc, k, ca, add, deep + 1)
				_split(j, bc, ca, add, deep + 1)
				_split(j, ca, i, add, deep + 1)
			5:
				_split(ca, i, ab, add, deep + 1)
				_split(k, ca, ab, add, deep + 1)
				_split(k, ab, j, add, deep + 1)
			7:
				_split(i, ab, ca, add, deep + 1)
				_split(ab, j, bc, add, deep + 1)
				_split(ca, bc, k, add, deep + 1)
				_split(ab, bc, ca, add, deep + 1)

	## Mitte der Kante oder -1, wenn sie kurz genug ist
	func _mid(i: int, j: int) -> int:
		var id := (mini(i, j) << 32) | maxi(i, j)
		var m: int = _mids.get(id, -2)
		if m > -2:
			return m
		m = -1
		# Entschieden wird auf einem Raster von 2 mm und immer von derselben Seite aus: Eine Nachbarfläche hat dieselbe Kante oft um einen
		# Rundungsfehler verschoben oder andersherum, sie muss trotzdem zum selben Schluss kommen
		var a := (_p[i] * 500.0).round() * 0.002
		var b := (_p[j] * 500.0).round() * 0.002
		var l := a.distance_to(b)
		if l > EDGE:
			if b < a:
				var c := a
				a = b
				b = c
			var top := minf((l - EDGE) / SOFT, REACH + GROW * l)     # geteilt wird, wenn die Kante der Zone irgendwo näher kommt als das
			if _near(a, b, (a + b) * 0.5, l * 0.5, top):
				m = _p.size()
				_p.append((_p[i] + _p[j]) * 0.5)
				_n.append((_n[i] + _n[j]).normalized())
				if not _u.is_empty():
					_u.append((_u[i] + _u[j]) * 0.5)
		_mids[id] = m
		return m

	## Kommt die Strecke einer Zone näher als top? Der Abstand zu einem Kasten hat entlang der Strecke genau eine Senke, sie wird durch
	## Halbieren gesucht. Stützstellen verfehlten sie, und zwei fast gleiche Kanten wurden verschieden beurteilt
	func _near(a: Vector3, b: Vector3, mid: Vector3, half: float, top: float) -> bool:
		for z in zones:
			var lo := z.position - _off
			var hi := z.end - _off
			var d := mid.distance_to(mid.clamp(lo, hi))
			if d < top:
				return true
			if d - half >= top:
				continue
			var dir := b - a
			var t0 := 0.0
			var t1 := 1.0
			for i in 14:
				var t := (t0 + t1) * 0.5
				var p := a + dir * t
				if (p - p.clamp(lo, hi)).dot(dir) > 0.0:
					t1 = t
				else:
					t0 = t
			var q := a + dir * (t0 + t1) * 0.5
			if q.distance_to(q.clamp(lo, hi)) < top:
				return true
		return false
