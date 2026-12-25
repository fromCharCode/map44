class_name DamageShell
extends RefCounted
## Kollisionskörper, der mit eingedrückt wird. Heil besteht der Wagen aus den Quadern, die sein Fahrzeugskript angelegt
## hat; beim ersten schweren Treffer ersetzt split() den unteren durch Spalten vorn und hinten und Abschnitte in der
## Mitte. crush() kürzt nur die getroffenen: ein Mast steckt danach wirklich im Bug, die Ecken daneben bleiben stehen.

const NC := 5
const NM := 4

var body: CollisionObject3D
var base: CollisionShape3D            # Quader des heilen Wagens
var segs: Array = []                  # je Teil {"cs", "lo": Vector3, "hi": Vector3, "kind"}


func setup(b: CollisionObject3D) -> void:
	body = b
	base = null
	var low := INF
	for c in b.get_children():
		var cs := c as CollisionShape3D
		if cs != null and cs.shape is BoxShape3D and cs.position.y - (cs.shape as BoxShape3D).size.y * 0.5 < low:
			low = cs.position.y - (cs.shape as BoxShape3D).size.y * 0.5
			base = cs


## An einen neuen Körper übernehmen, etwa wenn ein Verkehrsauto nach der Weiterfahrt erneut verunglückt
func move_to(b: CollisionObject3D) -> void:
	if b == body and base != null and is_instance_valid(base):
		return
	setup(b)
	var old := segs
	segs = []
	for d in old:
		_add(d["kind"], d["lo"], d["hi"])
	if not segs.is_empty() and base != null:
		base.disabled = true


func split(z_front: float, z_rear: float) -> void:
	if base == null or not segs.is_empty():
		return
	var s := (base.shape as BoxShape3D).size
	var a := base.position - s * 0.5
	var e := base.position + s * 0.5
	var zf := clampf(z_front, a.z + 0.3, e.z - 0.6)
	var zr := clampf(z_rear, zf + 0.3, e.z - 0.3)
	for i in NC:
		var x0 := lerpf(a.x, e.x, float(i) / NC)
		var x1 := lerpf(a.x, e.x, float(i + 1) / NC)
		_add("front", Vector3(x0, a.y, a.z), Vector3(x1, e.y, zf))
		_add("rear", Vector3(x0, a.y, zr), Vector3(x1, e.y, e.z))
	for i in NM:
		_add("mid", Vector3(a.x, a.y, lerpf(zf, zr, float(i) / NM)), Vector3(e.x, e.y, lerpf(zf, zr, float(i + 1) / NM)))
	base.disabled = true


func _add(kind: String, lo: Vector3, hi: Vector3) -> void:
	var cs := CollisionShape3D.new()
	cs.shape = BoxShape3D.new()
	body.add_child(cs)
	var d := {"cs": cs, "lo": lo, "hi": hi, "kind": kind}
	segs.append(d)
	_fit(d)


func _fit(d: Dictionary) -> void:
	var lo: Vector3 = d["lo"]
	var hi: Vector3 = d["hi"]
	((d["cs"] as CollisionShape3D).shape as BoxShape3D).size = (hi - lo).max(Vector3(0.05, 0.05, 0.05))
	(d["cs"] as CollisionShape3D).position = (lo + hi) * 0.5


## Teile bis zur Hindernisfläche zurücknehmen. face: Funktion(Querlage) -> Lage der Fläche entlang der Stoßachse, INF = frei
func crush(side: String, face: Callable) -> void:
	for d in segs:
		var lo: Vector3 = d["lo"]
		var hi: Vector3 = d["hi"]
		var kind: String = d["kind"]
		match side:
			"front":
				if kind == "front":
					var f := _worst(face, lo.x, hi.x, 1.0)
					lo.z = clampf(maxf(lo.z, f + 0.02), lo.z, hi.z - 0.05)
			"rear":
				if kind == "rear":
					var f := _worst(face, lo.x, hi.x, -1.0)
					hi.z = clampf(minf(hi.z, f - 0.02), lo.z + 0.05, hi.z)
			"left":
				var f := _worst(face, lo.z, hi.z, 1.0)
				if f > lo.x:
					lo.x = minf(f + 0.02, hi.x - 0.05)
			"right":
				var f := _worst(face, lo.z, hi.z, -1.0)
				if f < hi.x:
					hi.x = maxf(f - 0.02, lo.x + 0.05)
		d["lo"] = lo
		d["hi"] = hi
		_fit(d)


static func _worst(face: Callable, a: float, b: float, sg: float) -> float:
	var r := -INF
	for i in 4:
		var f: float = face.call(lerpf(a, b, (i + 0.5) / 4.0))
		if absf(f) < 1e8:
			r = maxf(r, f * sg)
	return r * sg


func restore() -> void:
	for d in segs:
		if is_instance_valid(d["cs"]):
			(d["cs"] as Node).queue_free()
	segs.clear()
	if base != null and is_instance_valid(base):
		base.disabled = false
