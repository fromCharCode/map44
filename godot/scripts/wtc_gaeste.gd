class_name WtcGaeste
extends Node3D
## Gäste an den Stehtischen der Huschhalle, tagsüber. Es sind die Fußgänger aus peds.gd mit eigener Kleidung, aber ohne Wegsuche: Sie stehen
## an festen Plätzen und spielen nur ihre Ruhebewegung ab.
##
## Kosten entstehen nur in der Nähe: Die Figuren werden erst beim ersten Besuch angelegt, je Blick eine, und ab WEIT ruhen sie samt Bewegung.

const WEIT := 55.0
const TAKT := 0.5
## Plätze im Laubengang in der Lage des Hauses, jeweils am Ende eines Tisches, damit der Gang frei bleibt: [Ort, Blickpunkt, Figur, Bewegung, Kleidung]
const PLAETZE := [
	[Vector3(4.74, 0.0, 1.50), Vector3(6.38, 0.0, 1.48), "ped_mann1", "Talk", 0],
	[Vector3(6.38, 0.0, 1.48), Vector3(4.74, 0.0, 1.50), "ped_frau1", "Idle", 1],
	[Vector3(8.74, 0.0, 1.46), Vector3(7.95, 0.0, 1.55), "ped_mann1", "Phone", 2],
	[Vector3(11.48, 0.0, 1.44), Vector3(12.40, 0.0, 0.40), "ped_frau1", "Idle", 3],
]
## Oberteil, Hose, Schuhe, Haar, zweites Oberteil, Beiwerk (Farben in sRGB wie in peds.gd)
const KLEIDUNG := [
	[Color(0.14, 0.17, 0.24), Color(0.15, 0.20, 0.32), Color(0.10, 0.09, 0.09), Color(0.27, 0.18, 0.11), Color(0.66, 0.70, 0.76), Color(0.25, 0.16, 0.10)],
	[Color(0.48, 0.20, 0.21), Color(0.11, 0.12, 0.16), Color(0.26, 0.16, 0.10), Color(0.40, 0.27, 0.15), Color(0.74, 0.74, 0.72), Color(0.07, 0.07, 0.08)],
	[Color(0.27, 0.37, 0.32), Color(0.30, 0.30, 0.32), Color(0.05, 0.05, 0.05), Color(0.07, 0.06, 0.05), Color(0.55, 0.55, 0.55), Color(0.42, 0.29, 0.17)],
	[Color(0.20, 0.28, 0.40), Color(0.07, 0.07, 0.09), Color(0.10, 0.09, 0.09), Color(0.16, 0.11, 0.08), Color(0.62, 0.72, 0.84), Color(0.38, 0.14, 0.14)],
]

var _t := 0.0
var _da := false


func _ready() -> void:
	_t = randf() * TAKT


func _process(delta: float) -> void:
	_t -= delta
	if _t > 0.0:
		return
	_t = TAKT
	var cam := get_viewport().get_camera_3d()
	var szene := get_tree().current_scene
	var env: Variant = szene.get("env_mgr") if szene != null else null
	var stunde: float = float(env.hours) if env != null else 14.0
	var an := cam != null and cam.global_position.distance_to(global_transform * Vector3(7.0, 1.0, 1.5)) < WEIT and stunde >= 9.0 and stunde < 20.5
	if an and get_child_count() < PLAETZE.size():
		_gast(PLAETZE[get_child_count()])
	if an != _da:
		_da = an
		visible = an
		for g in get_children():
			g.process_mode = Node.PROCESS_MODE_INHERIT if an else Node.PROCESS_MODE_DISABLED


func _gast(p: Array) -> void:
	var g := (load(Peds.DIR + String(p[2]) + ".glb") as PackedScene).instantiate() as Node3D
	var d: Vector3 = (p[1] as Vector3) - (p[0] as Vector3)
	g.transform = Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.z)), p[0])
	CarModel.gi_receive(g)                                # wie bei den übrigen Fußgängern
	add_child(g)
	var mats := Peds.mats_of(g)
	var k: Array = KLEIDUNG[int(p[4])]
	var frau := String(p[2]).contains("frau")
	var look := {"c_skin": _lin(Peds.SKIN[int(p[4]) % Peds.SKIN.size()]), "c_hair": _lin(k[3]), "c_top": _lin(k[0]), "c_bottom": _lin(k[1]), "c_shoes": _lin(k[2]),
		"c_acc": _lin(k[5]), "c_top2": _lin(k[4]), "c_look": Vector4(1.68 if frau else 1.78, 0.17 + 0.23 * float(p[4]), 1.0, 0.0 if frau else 1.0)}
	for q: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		q.lod_bias = 2.2
		Peds.fit(q, mats)
		for n: String in look:
			q.set_instance_shader_parameter(n, look[n])
	var anim := g.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if anim != null and anim.has_animation(String(p[3])):
		anim.get_animation(String(p[3])).loop_mode = Animation.LOOP_LINEAR
		anim.play(String(p[3]))
		anim.seek(float(p[4]) * 1.3, true)


static func _lin(c: Color) -> Vector3:
	var l := c.srgb_to_linear()
	return Vector3(l.r, l.g, l.b)
