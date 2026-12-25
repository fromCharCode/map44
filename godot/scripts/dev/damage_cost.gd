extends SceneTree
## Kosten der Schäden je Bild ohne Stadt (Entwickler): vier Taxis, abwechselnd heil und beschädigt, dazu ein, zwei und vier Brände.
##   godot --path . --resolution 1920x1080 -s res://scripts/dev/damage_cost.gd -- --out=<Ordner> [--alt=<Ordner mit älteren damage_*.gdshaderinc>] [--brand=1] [--sicht=fern]
## Mit --alt kommt eine dritte Gruppe mit der älteren Fassung der Schadensshader dazu. Mit --brand=1 werden ein, zwei und vier Brände
## gegen die beschädigten Wagen ohne Feuer verglichen. --dauer= Sekunden je Messung

const Pairs := preload("res://scripts/dev/crash_pairs.gd")
const NEW := ["damage_core", "damage_paint", "damage_detail"]


## Steht hier für main.gd: CrashScene braucht nur Kamera und Bodenhöhe
class Stand extends Node3D:
	var fly_cam: Camera3D
	var world: Object


class Flat extends RefCounted:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


var opt := {}
var main: Stand


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var p := a.trim_prefix("--").split("=")
		opt[p[0]] = p[1] if p.size() > 1 else "1"
	_run.call_deferred()


## Liegt das Fenster ganz hinter anderen, zeichnet macOS es nicht mehr, und Aufnahmen warteten endlos
func _process(_d: float) -> bool:
	if not DisplayServer.window_can_draw():
		RenderingServer.force_draw(false)
	return false


func _run() -> void:
	EnvManager.register_globals()
	Engine.max_fps = 30
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var env := EnvManager.new()
	root.add_child(env)
	var nz := FastNoiseLite.new()
	nz.frequency = 0.01
	env.setup(ImageTexture.create_from_image(nz.get_seamless_image(512, 512)))
	env.time_scale = 0.0
	env.set_time(13.5)
	env.set_weather(0)
	env.snap_weather()
	main = Stand.new()
	main.world = Flat.new()
	root.add_child(main)
	main.fly_cam = Camera3D.new()
	main.add_child(main.fly_cam)
	main.fly_cam.make_current()
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = WorldBoundaryShape3D.new()
	body.add_child(cs)
	body.position = Vector3(CrashScene.FROM.x, 0, CrashScene.FROM.y)        # die Ebene reicht in Jolt nur 1.000 m weit um ihren Ursprung
	main.add_child(body)
	var ground := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(400, 400)
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.22, 0.22, 0.22)
	gm.roughness = 0.9
	pl.material = gm
	ground.mesh = pl
	ground.position = Vector3(CrashScene.FROM.x, 0, CrashScene.FROM.y)
	main.add_child(ground)
	var test := Pairs.new(main)
	test.out = opt.get("out", "")
	test.latest = 100000                         # das Studio bricht nach 120 s ab
	if opt.has("stadt"):                         # derselbe Ablauf wie im Labor, zum Prüfen ohne Stadt
		await test.city(float(opt.get("dauer", "20")))
		quit()
		return
	var sight: String = opt.get("sicht", "alle")
	if opt.has("alt"):
		_shaders(true)
		await test.group("alt")
		_shaders(false)
	await test.group("neu")
	await test.group("heil")
	test.heal()
	CrashScene._cars = test.cars["neu"]
	for w: DamageWreck in test.cars["neu"]:
		if absf(w.global_position.y) > 0.5:
			print("ABBRUCH: Ein Wagen steht %.1f m neben der Straße" % w.global_position.y)
			quit(1)
			return
	var states := ["heil", "neu"]
	if opt.has("alt"):
		states.append("alt")
	if opt.has("brand"):
		for w: DamageWreck in test.cars["neu"]:
			w.visible = true
		print(await CrashScene.fire(main, 4))
		states = Pairs.FIRES
	print(await CrashScene.view(main, sight))
	test.show("neu")
	print(await CrashScene._load_up(main, sight))
	await test.pairs(states, float(opt.get("dauer", "60")), sight)
	quit()


## Ältere Fassung der Schadensanhänge einsetzen (oder die jetzige wieder): Quelltext mit eingesetzten Dateien statt der Verweise
func _shaders(old: bool) -> void:
	DamageLook._variant.clear()
	if not old:
		return
	for nm: String in DamageLook.ADD:
		var path := "res://shaders/%s.gdshader" % nm
		var code := DamageLook.extend_code(nm, FileAccess.get_file_as_string(path))
		for inc: String in NEW:
			code = code.replace("#include \"res://shaders/%s.gdshaderinc\"" % inc, FileAccess.get_file_as_string("%s/%s.gdshaderinc" % [opt["alt"], inc]))
		var sh := Shader.new()
		sh.code = code.replace("MODEL_MATRIX, IN_SHADOW_PASS, ", "MODEL_MATRIX, ")
		DamageLook._variant[path] = sh
