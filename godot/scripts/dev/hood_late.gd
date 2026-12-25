extends SceneTree
## Steht der Haubenknick auch dann im Bild, wenn die Bilder sehr lang sind (Entwickler, ohne Bild)? Drei Wracks werden im selben
## Moment schwer am Bug getroffen, jedes Bild dauert 0,2 s. Die Einblendung der Verformung (50 ms) ist dadurch nach einem Bild
## fertig, die Folgen des Treffers rechnet CarDamage aber erst in den Bildern danach.
##   godot --headless --fixed-fps 5 --path . -s res://scripts/dev/hood_late.gd [-- --alt=1]
## Verglichen wird, was CarDamage für Haube und Knicke ausgerechnet hat, mit dem, was im Material angekommen ist. --alt=1 nimmt
## die Sperre heraus, die auf die Folgen wartet: So verhielt sich der Stand davor.

const FILES := ["taxi_limousine.glb", "kombi_nord.glb", "suv_kompakt.glb"]
const GUARD := "_mix = minf(_mix, 0.9)"

var holder: Node3D
var rows: Array = []
var n := 0


class Stage extends Node3D:
	var env_mgr: EnvManager


func _initialize() -> void:
	if "--alt=1" in OS.get_cmdline_user_args():
		var s: GDScript = load("res://scripts/car_damage.gd")
		if not s.source_code.contains(GUARD):
			print("HAUBE Sperre im Quelltext nicht gefunden, --alt=1 wirkungslos")
		s.source_code = s.source_code.replace(GUARD, "pass")
		s.reload()
	process_frame.connect(_frame)


func _frame() -> void:
	n += 1
	if n == 2:
		_setup()
	elif n == 6:
		for w: DamageWreck in rows:
			w.damage.strike(Vector3(0.1, 0.6, -2.2), Vector3(0, 0, 1), 22.0, 725.0)
	elif n == 40:
		_report()


func _setup() -> void:
	EnvManager.register_globals()
	holder = Stage.new()
	root.add_child(holder)
	var g := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(60, 1, 60)
	cs.shape = bs
	cs.position.y = -0.5
	g.add_child(cs)
	holder.add_child(g)
	for i in FILES.size():
		var w := DamageWreck.new()
		holder.add_child(w)
		w.global_position = Vector3(6.0 * i, 0.05, 0)
		var m: Node3D = CarModel.make_ai(FILES[i], Color(0.5, 0.52, 0.55), 0.5)["root"]
		w.add_child(m)
		w.setup(m, Vector3(1.88, 1.12, 4.7), 0.0, 1450.0, FILES[i])
		w.damage = CarDamage.new()
		w.damage.setup(w, m, {})
		w.damage.file = FILES[i]
		rows.append(w)


func _report() -> void:
	var bad := 0
	for w: DamageWreck in rows:
		var d := w.damage
		var hood := 0.0
		var kink := 0.0
		for m in d.look.mats:
			var h: Variant = m.get_shader_parameter("dmg_hood")
			var k: Variant = m.get_shader_parameter("dmg_kink")
			hood = maxf(hood, (h as Vector4).x if h is Vector4 else 0.0)
			if k is PackedVector4Array:
				kink = maxf(kink, absf((k as PackedVector4Array)[2].w))
		var want: float = absf(d._kinks[0]["amp"]) if not d._kinks.is_empty() else 0.0
		var ok := d.last_depth > 0.2 and d._hood_new.x > 0.05 and absf(hood - d._hood_new.x) < 0.001 and want > 0.005 and absf(kink - want) < 0.0005
		bad += 0 if ok else 1
		print("HAUBE %s: Tiefe %.2f m, Knick gerechnet %.3f m, im Material %.3f m, Linien %d, erste gerechnet %.4f m, im Material %.4f m, %s" % [
			w.damage.file, d.last_depth, d._hood_new.x, hood, d._kinks.size(), want, kink, "gut" if ok else "FEHLT"])
	print("URTEIL Haube: %d von %d Wagen ohne Knick im Material" % [bad, rows.size()])
	quit(1 if bad > 0 else 0)
