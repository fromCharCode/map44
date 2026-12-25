class_name CarSky
extends Node
## Versorgt shaders/car_sky.gdshaderinc: Himmel ohne Wolken als kleine Tafel (gleiche Formeln wie shaders/sky.gdshader), je
## Himmelsrichtung die Höhe, ab der er über den Häusern frei ist, und das Licht auf den Hauswänden darunter. Die Höhen tastet ein
## Knoten mit wenigen Strahlen je Bild um die Kamera ab; unter Brücken und in Tunneln gilt der ganze Himmel als verdeckt. Ohne SDFGI spiegelt Godot den Himmel selbst scharf,
## dann bleibt alles verdeckt und die Shader rechnen wie bisher.

const AZ := 16                    # Himmelsrichtungen, auch im Shader
const EL := 5                     # Höhenstufen der Tafel: Sinus der Höhe (j / 4)²
const REACH := 160.0              # so weit weg verdeckt ein Haus den Himmel (m)
const BLOCKED := 2.0              # Sinus über 1: nirgends frei
const BETA_R := Vector3(5.802e-3, 13.558e-3, 33.1e-3)
const BETA_M := 3.996e-3
const BETA_O := Vector3(0.650e-3, 1.881e-3, 0.085e-3)

static var _node: CarSky
static var _mats: Array[WeakRef] = []        # warten noch auf die Wolkenkarte

var _goal := PackedFloat32Array()
var _now := PackedFloat32Array()
var _shown := PackedFloat32Array()
var _lid := false                 # etwas über der Kamera: überall verdeckt
var _off := true                  # ohne SDFGI oder abgeschaltet: überall verdeckt
var _k := 0                       # Richtung, die gerade abgetastet wird, dazu Suchbereich und Zahl der Versuche
var _lo := 0.0
var _hi := 1.45
var _try := 0
var _n := 0
var _frame := -1
var _q := PhysicsRayQueryParameters3D.new()
var _key := ""
var _air := Vector3.ZERO          # mittlere Leuchtdichte des klaren Himmels
var _wall: Array = []             # Licht auf den Hauswänden, siehe _light()
var _wall_key := ""
var _facade_key := ""
var _mgr: WeakRef
var _seek := 0


## Lack- oder Glasmaterial mit den Texturen versorgen
static func attach(m: ShaderMaterial) -> ShaderMaterial:
	var c := CarStages.cache                    # dort liegt alles Gemeinsame der Autos, main.gd leert es am Ende
	if not c.has("sky_view"):
		var a := Image.create(AZ, 3, false, Image.FORMAT_RGBAH)
		a.fill(Color(BLOCKED, BLOCKED, 0))
		c["sky_view"] = ImageTexture.create_from_image(a)
		c["sky_dome"] = ImageTexture.create_from_image(Image.create(AZ, EL, false, Image.FORMAT_RGBAH))
	m.set_shader_parameter("sky_view", c["sky_view"])
	m.set_shader_parameter("sky_dome", c["sky_dome"])
	if c.has("sky_clouds"):
		m.set_shader_parameter("cloud_map", c["sky_clouds"])
	else:
		_mats.append(weakref(m))
	return m


## Knoten einmal anlegen; er gehört keiner Kachel, sonst ginge er mit ihr
static func ensure(tree: SceneTree) -> void:
	if _node == null or not is_instance_valid(_node):
		_node = CarSky.new()
		_node.name = "CarSky"
		tree.root.add_child.call_deferred(_node)


func _init() -> void:
	_goal = _blocked()
	_now = _blocked()
	_shown = _blocked()
	_q.collision_mask = 1


static func _blocked() -> PackedFloat32Array:
	var a := PackedFloat32Array()
	a.resize(AZ)
	a.fill(BLOCKED)
	return a


func _env() -> Environment:
	var w := get_viewport().find_world_3d()
	return w.environment if w != null else null


func _physics_process(_dt: float) -> void:
	## Höchstens zwei Strahlen je Bild: Vier Versuche kreisen die Höhe ein, ab der eine Richtung frei ist, nach gut einer halben
	## Sekunde ist der Umkreis einmal herum. Dazwischen immer wieder ein Strahl nach oben (Brücke, Tunnel).
	var f := Engine.get_process_frames()
	if f == _frame:
		return
	_frame = f
	var cam := get_viewport().get_camera_3d()
	var e := _env()
	_off = cam == null or e == null or not e.sdfgi_enabled
	if _off:
		return
	var space := get_viewport().find_world_3d().direct_space_state
	var at := cam.global_position
	_n += 1
	if _n % 9 == 0:
		_lid = _hit(space, at, Vector3(0.05, 1.0, 0.05).normalized() * 60.0)
		return
	var az := TAU * _k / AZ
	for i in 2:
		var mid := (_lo + _hi) * 0.5
		if _hit(space, at, Vector3(sin(az) * cos(mid), sin(mid), cos(az) * cos(mid)) * REACH):
			_lo = mid
		else:
			_hi = mid
	_try += 1
	if _try == 2:
		_goal[_k] = sin((_lo + _hi) * 0.5) if _lo > 0.0 else 0.0
		_k = (_k + 1) % AZ
		_try = 0
		_lo = 0.0
		_hi = 1.45


func _hit(space: PhysicsDirectSpaceState3D, at: Vector3, ray: Vector3) -> bool:
	_q.from = at
	_q.to = at + ray
	return not space.intersect_ray(_q).is_empty()


func _process(dt: float) -> void:
	if not CarStages.cache.has("sky_view"):
		return
	var moved := 0.0
	for k in AZ:
		# über eine halbe Sekunde nachgeführt, damit am Tunnelmund nichts springt
		_now[k] = lerpf(_now[k], BLOCKED if _lid or _off else _goal[k], minf(dt * 4.6, 1.0))
		moved = maxf(moved, absf(_now[k] - _shown[k]))
	_sky()
	var light := _wall
	if light.is_empty() or Engine.get_process_frames() % 12 == 0:
		light = _light()
		_wall = light
		_facades(light)
		CarContact.set_light(light[0], light[1], light[2])
	if moved > 0.003 or light[3] != _wall_key:
		_shown = _now.duplicate()
		_wall_key = light[3]
		(CarStages.cache["sky_view"] as ImageTexture).update(_view(light[0], light[1], light[2]))


## Fenster spiegeln gegenüber dieselbe beschattete Wand wie die Autos: facade.gdshader liest den Wert aus street_shade
## (w = 1: gesetzt). Das Material entsteht erst mit der ersten Kachel, deshalb gehört es mit zur Kennung.
func _facades(light: Array) -> void:
	var fm := TexLib.get_shared("bld_facade") as ShaderMaterial
	if fm == null or light[3] == "":
		return
	var key := "%d|%s" % [fm.get_instance_id(), light[3]]
	if key != _facade_key:
		_facade_key = key
		var c: Vector3 = light[2]
		fm.set_shader_parameter("street_shade", Vector4(c.x, c.y, c.z, 1.0))


## [Richtung zur Sonne, Sonnenlicht, Licht im Schatten, Kennung] für die Hauswände, in den Einheiten der Szene
func _light() -> Array:
	var mgr := _mgr.get_ref() as EnvManager if _mgr != null else null
	if mgr == null:
		_seek -= 1
		if _seek < 0:
			_seek = 60
			for a in get_tree().root.get_children():
				for b in [a] + a.get_children():
					if b is EnvManager:
						_mgr = weakref(b)
		return [Vector3.UP, Vector3.ZERO, Vector3.ZERO, ""]
	var to_sun := mgr.sun.global_basis.z
	var c := mgr.sun.light_color.srgb_to_linear() * mgr.sun.light_energy if mgr.sun.visible else Color.BLACK
	var sun := Vector3(c.r, c.g, c.b)
	# Eine Wand in der Häuserschlucht sieht etwa ein Viertel des Himmels und darunter Straße, die nur wenig Licht zurückwirft.
	# Unter Regenwolken ist der Himmel dunkler als die klare Tafel. Nachts bleibt der Schein der Laternen.
	var air := _air * mgr.env.ambient_light_energy * lerpf(1.0, 0.45, float(mgr._wx[2]))
	var shade := air * 0.25 + sun * maxf(to_sun.y, 0.0) * 0.02 + Vector3(0.026, 0.019, 0.012) * mgr.night_value
	return [to_sun, sun, shade, "%s|%s|%s" % [to_sun.snapped(Vector3.ONE * 0.01), sun.snapped(Vector3.ONE * 0.02), shade.snapped(Vector3.ONE * 0.002)]]


func _view(to_sun: Vector3, sun: Vector3, shade: Vector3) -> Image:
	var out := Image.create(AZ, 3, false, Image.FORMAT_RGBAH)
	# Fahrbahn neben dem Wagen: Himmelslicht, dazu die Sonne, wenn sie über die Häuser kommt
	var grey := Vector3(0.2126, 0.7152, 0.0722)
	var flat_sun := Vector2(to_sun.x, to_sun.z)
	var roof := _now[posmod(roundi(atan2(to_sun.x, to_sun.z) / TAU * AZ), AZ)]
	var high := sun.dot(grey) * maxf(to_sun.y, 0.0) * smoothstep(roof - 0.05, roof + 0.05, to_sun.y)
	for k in AZ:
		var az := TAU * k / AZ
		var facing := -(sin(az) * to_sun.x + cos(az) * to_sun.z)        # Wand zeigt zur Kamera
		var line := BLOCKED
		if facing > 0.02 and to_sun.y > 0.0:
			# Schatten der Häuser im Rücken: Bei gleichem Abstand beider Zeilen endet er um zweimal die Sonnenhöhe unter deren Dach
			var back := minf(_now[(k + AZ / 2) % AZ], 0.98)
			var t := back / sqrt(1.0 - back * back) - 2.0 * to_sun.y / facing
			line = t / sqrt(1.0 + t * t)
		var lit := shade + sun * maxf(facing, 0.0)
		# auf der Seite gegenüber der Sonne liegt der Schatten des Wagens
		var clear := smoothstep(-0.3, 0.3, -facing / maxf(flat_sun.length(), 0.05))
		out.set_pixel(k, 0, Color(_now[k], line, shade.dot(grey) * 2.0 + high * lerpf(0.2, 1.0, clear)))
		out.set_pixel(k, 1, Color(lit.x, lit.y, lit.z))
		out.set_pixel(k, 2, Color(shade.x, shade.y, shade.z))
	return out


func _sky() -> void:
	## Tafel neu rechnen, wenn sich Sonne oder Dunst merklich geändert haben (rund 1 ms)
	var e := _env()
	var m := e.sky.sky_material as ShaderMaterial if e != null and e.sky != null else null
	if m == null:
		return
	if not CarStages.cache.has("sky_clouds"):
		var clouds: Variant = m.get_shader_parameter("cloud_map")
		if clouds != null:
			CarStages.cache["sky_clouds"] = clouds
			for w in _mats:
				if w.get_ref() != null:
					(w.get_ref() as ShaderMaterial).set_shader_parameter("cloud_map", clouds)
			_mats.clear()
	var sun: Vector3 = m.get_shader_parameter("sun_dir")
	var turbidity := float(m.get_shader_parameter("turbidity"))
	var key := "%s|%.1f" % [sun.snapped(Vector3.ONE * 0.01), turbidity]
	if key != _key:
		_key = key
		var dome := _bake(sun, turbidity, float(m.get_shader_parameter("sun_e0")))
		(CarStages.cache["sky_dome"] as ImageTexture).update(dome)
		_air = Vector3.ZERO
		for j in EL:
			for k in AZ:
				var c := dome.get_pixel(k, j)
				_air += Vector3(c.r, c.g, c.b) * [0.03125, 0.125, 0.25, 0.375, 0.21875][j] / AZ      # Raumwinkel der Höhenstufe


static func _bake(sun: Vector3, turbidity: float, e0: float) -> Image:
	## Der klare Himmel ist zur Sonnenrichtung spiegelgleich: neun Winkel bis 180° genügen für den ganzen Umkreis
	var half: Array[Color] = []
	var az0 := atan2(sun.x, sun.z)
	var day := smoothstep(-0.14, 0.08, sun.y)
	for j in EL:
		var y := maxf(pow(j / float(EL - 1), 2.0), 0.0015)
		for i in 9:
			var a := az0 + PI * i / 8.0
			var c := sqrt(maxf(1.0 - y * y, 0.0))
			var col := _atmosphere(Vector3(sin(a) * c, y, cos(a) * c), sun, e0, turbidity)
			col += (1.0 - day) * (Vector3(0.0030, 0.0033, 0.0046) * (0.6 + 0.4 * y) + Vector3(0.0180, 0.0125, 0.0082) * exp(-y * 4.0))
			half.append(Color(col.x, col.y, col.z))
	var out := Image.create(AZ, EL, false, Image.FORMAT_RGBAH)
	for j in EL:
		for k in AZ:
			var t := absf(angle_difference(az0, TAU * k / AZ)) / PI * 8.0
			var i := mini(int(t), 7)
			out.set_pixel(k, j, half[j * 9 + i].lerp(half[j * 9 + i + 1], t - i))
	return out


static func _ext(h: float, turbidity: float) -> Vector3:
	return BETA_R * exp(-h / 8.0) + Vector3.ONE * (BETA_M * 1.11 * turbidity * exp(-h / 1.2)) + BETA_O * maxf(0.0, 1.0 - absf(h - 25.0) / 15.0)


static func _exp3(v: Vector3) -> Vector3:
	return Vector3(exp(-v.x), exp(-v.y), exp(-v.z))


static func _exit(r: float, mu: float) -> float:
	return -r * mu + sqrt(maxf(r * r * (mu * mu - 1.0) + 6451.0 * 6451.0, 0.0))


static func _transmit(h: float, mu: float, turbidity: float) -> Vector3:
	var r := 6371.0 + h
	var mh := -sqrt(maxf(1.0 - (6371.0 * 6371.0) / (r * r), 0.0))
	var shadow := smoothstep(mh - 0.02, mh + 0.012, mu)
	if shadow <= 0.0:
		return Vector3.ZERO
	mu = maxf(mu, mh)
	var l := _exit(r, mu)
	var od := Vector3.ZERO
	var t0 := 0.0
	for i in 6:
		var t1 := l * pow((i + 1) / 6.0, 2.2)
		var tm := 0.5 * (t0 + t1)
		od += _ext(maxf(sqrt(r * r + tm * tm + 2.0 * r * tm * mu) - 6371.0, 0.0), turbidity) * (t1 - t0)
		t0 = t1
	return _exp3(od) * shadow


static func _hg(c: float, g: float) -> float:
	return (1.0 - g * g) / (12.5664 * pow(1.0 + g * g - 2.0 * g * c, 1.5))


static func _atmosphere(dir: Vector3, ldir: Vector3, e0: float, turbidity: float) -> Vector3:
	## atmosphere() aus shaders/sky.gdshader mit zehn Schritten
	var r := 6371.12
	var mu := maxf(dir.y, 0.0015)
	var l := _exit(r, mu)
	var c := dir.dot(ldir)
	var pr := 0.0596831 * (1.0 + c * c)
	var pm := lerpf(_hg(c, 0.76), _hg(c, 0.35), 0.25)
	var od := Vector3.ZERO
	var sum := Vector3.ZERO
	var t0 := 0.0
	for i in 10:
		var t1 := l * pow((i + 1) / 10.0, 2.6)
		var dt := t1 - t0
		var tm := 0.5 * (t0 + t1)
		var rr := sqrt(r * r + tm * tm + 2.0 * r * tm * mu)
		var h := maxf(rr - 6371.0, 0.0)
		var mus := (r * ldir.y + tm * c) / rr
		var ext := _ext(h, turbidity)
		var tv := _exp3(od + ext * dt * 0.5)
		od += ext * dt
		var ts := _transmit(h, mus, turbidity)
		var sr := BETA_R * exp(-h / 8.0)
		var sm := Vector3.ONE * (BETA_M * turbidity * exp(-h / 1.2))
		var ms := (sr + sm) * 0.0796 * (0.34 * ts + Vector3(0.016, 0.022, 0.034) * smoothstep(-0.24, 0.10, mus))
		sum += tv * (ts * (sr * pr + sm * pm) + ms) * dt
		t0 = t1
	return sum * e0
