class_name EnvManager
extends Node3D
## Umgebung: Himmel, Sonne/Mond, Tageszeit, Nebel, Nachbearbeitung.

const BildpunktSchutz := preload("res://scripts/bildpunkt_schutz.gd")
const LATITUDE := 51.05
var day_of_year := 150.0       # Ende Mai
var hours := 15.0
var time_scale := 1.0 / 3600.0 # Spielstunden pro Sekunde: die Uhr läuft in Echtzeit (0 = Zeit steht)
var _lit_hours := -99.0        # Uhrzeit, für die Licht und Himmel zuletzt berechnet wurden
var _gi_lag := 0.0             # Stunden, die das indirekte Licht nach einem Zeitsprung oder Vorspulen hinterherhängt
var _sky_age := 0.0            # Sekunden, seit das Umgebungslicht den Himmel zuletzt abgetastet hat
var _sky_busy := 0.0           # so lange entstehen nach Wetterwechsel oder Zeitsprung noch neue Wolken
var _gi_still := 0.0           # Sekunden seit der letzten Änderung der Uhrzeit

var sun: DirectionalLight3D
var moon: DirectionalLight3D
var world_env: WorldEnvironment
var env: Environment
var sky_mat: ShaderMaterial
var cam_attr: CameraAttributesPractical
var night_value := 0.0
var _moon_e := 0.0             # Mondlicht ohne Wolken
var _moon_free := 1.0          # 0 = Mond hinter dichter Wolke, 1 = frei
# Abstimmwerte (für Versuche überschreibbar: DRESDEN_GFX="expo=0.3,contrast=1.05,ssao=1.5,fog=1.0,gi=0")
# Himmel und Sonne stehen im physikalischen Verhältnis zueinander (shaders/sky.gdshader, sun_light()): keine
# künstliche Aufhellung des Himmelslichts und keine Farb-LUT mehr – die färbte alle Schatten blaugrün.
var tune := {"iso": 260.0, "amb": 1.0, "sun": 1.0, "expo": 0.42, "contrast": 1.0, "ssao": 2.2, "fog": 1.0, "sat": 1.10, "lut": 0.0,
	"sdfgi": 1.0, "vfog": 1.0, "occ": 1.0, "ssil": 0.8, "cell": 0.25, "gi": 1.0}
# Bestrahlungsstärke der Sonne oberhalb der Atmosphäre; am Boden bleibt bei hoher Sonne light_energy ≈ 4,6
const SUN_E0 := 17.5


func _read_tune() -> void:
	for kv in OS.get_environment("DRESDEN_GFX").split(",", false):
		var a := kv.split("=")
		if a.size() == 2 and tune.has(a[0]):
			tune[a[0]] = float(a[1])
const QUALITY_NAMES := ["Niedrig", "Mittel", "Hoch", "Ultra"]
var quality := 2               # Index in QUALITY_NAMES
const SPAREN := [1.0, 0.91, 0.84, 0.77, 0.70, 0.64]      # Sparstufe -> Faktor auf die automatische 3D-Auflösung (bildrate.gd)
var sparen := 0                # 0 = volle Güte, ab 1 dazu gröberes Streulicht
var render_scale := -1.0       # 3D-Auflösung; < 1 = FSR2-Hochskalierung (ersetzt TAA); -1 = automatisch
const WEATHER_NAMES := ["Klar", "Bewölkt", "Regen", "Nach dem Regen", "Nebel"]
# je Wetter: [Nässe, Wolkendecke, Wolkendunkel, Sonne, Umgebungslicht, Dunst, Trübung der Luft]
const WEATHER := [[0.0, 0.27, 0.0, 1.0, 1.0, 1.0, 2.2], [0.0, 0.62, 0.16, 0.50, 1.0, 1.8, 3.0],
	[1.0, 0.98, 0.78, 0.03, 1.0, 2.8, 5.0], [0.75, 0.56, 0.10, 0.90, 1.0, 1.7, 2.4], [0.3, 0.92, 0.45, 0.10, 1.0, 38.0, 8.0]]
const WEATHER_BLEND := 14.0    # Sekunden für einen Wetterwechsel
var weather := 0
var _wet := 0.0                # aktuelle Nässe (blendet weich)
var _wx: Array = (WEATHER[0] as Array).duplicate()   # aktueller Wetterzustand (gleitet zum Ziel)
var _wx_from: Array = (WEATHER[0] as Array).duplicate()
var _wx_t := 1.0
var _wx_tick := 0.0
var _cloud_time := 400.0
var _sun_dir := Vector3.UP
var _moon_dir := Vector3.DOWN
var clouds := CloudMap.new()   # Wolken, über viele Bilder verteilt gerechnet
var rain: GPUParticles3D
const TROCKEN_MAX := 4              # wie in rain_drop.gdshader
# Unter Metal kommt in SDFGI kein Sonnenlicht an (Godot 4.7.1, gemessen: Untersicht 0,1 % der besonnten Wand, mit Vulkan 42 %, im Foto
# 38 %). Schattenseiten und Decken waren dadurch fast schwarz. Dort ersetzen es das Himmelslicht, ein Licht vom Boden und die Abdeckung
var boden: DirectionalLight3D  # Sonnenlicht, das der Boden zurückwirft: von unten, ohne Schatten
const BODEN_ANTEIL := 0.05     # vom Sonnenlicht auf dem Boden: Albedo 0,2, davon erreicht rund ein Viertel eine Decke
const DECKE_REST := 0.2        # so viel Himmelslicht bleibt im Tunnel
const ENGE_REST := 0.66        # so viel Himmelslicht bleibt zwischen hohen Häusern beiderseits
var _decke := 0.0              # 0 = freier Himmel über der Kamera, 1 = Tunnel
var _enge := 0.0               # Anteil des Horizonts, den Häuser bis 35 m Entfernung verdecken
var _strahl := 0
var _treffer := PackedFloat32Array()      # Strahl 0 nach oben, 1 bis 6 steil, 7 bis 12 flach
var _ambient := 1.0            # Himmelslicht nach Wetter, ohne Abdeckung
var _boden_e := 0.0
var _frage := PhysicsRayQueryParameters3D.new()


static func register_globals() -> void:
	# Stehen in project.godot (shader_globals), damit der Export die Shader vorab übersetzen kann. Hier nur noch, falls sie dort fehlen
	if ProjectSettings.has_setting("shader_globals/night"):
		return
	RenderingServer.global_shader_parameter_add("night", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.0)
	RenderingServer.global_shader_parameter_add("lit_frac", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.3)
	RenderingServer.global_shader_parameter_add("wetness", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.0)
	RenderingServer.global_shader_parameter_add("signal_clock", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.0)
	CloudMap.register_globals()


func setup(noise: ImageTexture) -> void:
	sky_mat = ShaderMaterial.new()
	sky_mat.shader = load("res://shaders/sky.gdshader")
	sky_mat.set_shader_parameter("cloud_noise", noise)
	clouds.setup(noise, TexLib.cloud_noise(64, 5.0, 11), TexLib.cloud_noise(32, 6.0, 23))
	sky_mat.set_shader_parameter("cloud_map", clouds.tex)
	sky_mat.set_shader_parameter("sun_e0", SUN_E0)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	sky.radiance_size = Sky.RADIANCE_SIZE_256
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL      # Himmelslicht über mehrere Bilder verteilt nachrechnen

	_read_tune()
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 1.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_agx_contrast = 1.5
	env.tonemap_agx_white = 12.0
	env.glow_enabled = true
	env.glow_normalized = true
	env.glow_intensity = 0.42
	env.glow_strength = 1.0
	env.glow_bloom = 0.03
	env.glow_hdr_threshold = 1.6
	env.glow_hdr_scale = 2.0
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true
	env.adjustment_contrast = float(tune["contrast"])
	env.adjustment_saturation = float(tune["sat"])
	if float(tune["lut"]) > 0.5:
		env.adjustment_color_correction = _grade_lut()
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_density = 0.0002
	env.fog_aerial_perspective = 0.85       # Dunstfarbe aus dem Himmel in Blickrichtung
	env.fog_sky_affect = 0.0                # der Himmel enthält seinen Dunst schon
	env.fog_sun_scatter = 0.12
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.0006 * float(tune["vfog"])
	env.volumetric_fog_length = 160.0
	env.volumetric_fog_gi_inject = 0.8
	env.volumetric_fog_anisotropy = 0.6
	env.volumetric_fog_sky_affect = 0.0
	env.ssao_enabled = true
	env.ssao_radius = 3.0                   # reicht unter Baumkronen, Balkone und Fahrzeuge; ohne SDFGI verdeckt dort sonst nichts
	env.ssao_intensity = float(tune["ssao"])
	env.ssao_power = 1.5
	env.ssao_detail = 0.6
	env.ssao_light_affect = 0.12            # etwas Kontaktschatten auch im direkten Licht
	env.ssil_enabled = true
	env.ssil_radius = 4.0
	env.ssil_intensity = float(tune["ssil"])
	env.ssr_enabled = true
	env.ssr_max_steps = 96
	env.ssr_fade_in = 0.15
	env.ssr_fade_out = 2.0
	env.ssr_depth_tolerance = 0.3
	# Globale Beleuchtung: Straßenschluchten bekommen echte Himmelsverdeckung und Bodenlicht. Früher abgeschaltet
	# („Schatten schwarz“) – das lag am zu dunklen Himmel und an der LUT, nicht an SDFGI.
	env.sdfgi_enabled = false
	env.sdfgi_cascades = 6
	env.sdfgi_min_cell_size = float(tune["cell"])
	env.sdfgi_y_scale = Environment.SDFGI_Y_SCALE_75_PERCENT
	env.sdfgi_use_occlusion = float(tune["occ"]) > 0.5
	env.sdfgi_bounce_feedback = 0.6
	env.sdfgi_energy = float(tune["sdfgi"])
	env.sdfgi_read_sky_light = true

	cam_attr = CameraAttributesPractical.new()
	cam_attr.auto_exposure_enabled = true
	cam_attr.auto_exposure_scale = float(tune["expo"])
	cam_attr.auto_exposure_speed = 0.8
	cam_attr.auto_exposure_min_sensitivity = 50.0
	cam_attr.auto_exposure_max_sensitivity = 2500.0

	world_env = WorldEnvironment.new()
	world_env.environment = env
	world_env.camera_attributes = cam_attr
	if not _is_metal():
		# Windows und Linux: ungültige Bildpunkte abfangen, bevor Kantenglättung und Glühen sie verteilen
		var schutz := Compositor.new()
		schutz.compositor_effects = [BildpunktSchutz.new()]
		world_env.compositor = schutz
	add_child(world_env)

	sun = DirectionalLight3D.new()
	sun.name = "Sun"
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	# Messung (perf_run): Sonnenschatten sind der größte Einzelposten (2,3–4,5 ms bei 1080p), weil jede Kaskade
	# alle Werfer erneut zeichnet. Über 450 m fallen Schatten kaum auf -> kürzere Reichweite, feinere Nahstufen.
	sun.directional_shadow_max_distance = 450.0
	sun.directional_shadow_blend_splits = false       # ein zweites Abtasten im Übergang kostete 2,5 ms, die Naht ist nicht zu sehen
	sun.shadow_bias = 0.04
	sun.shadow_normal_bias = 1.6
	sun.shadow_blur = 1.2
	# Kein Sonnendurchmesser: Der Suchradius der weichen Schatten wächst mit dem Abstand zur vorderen Schattengrenze, und die liegt für hohe
	# Bauwerke 300 m weit weg (pancake_size). Mit 0,45 Grad waren das über 2 m, Autos, Menschen und Laub warfen in der Nähe gar keinen
	# Schatten mehr. Ohne spart die Grafikkarte dazu 1 bis 3 ms
	sun.light_angular_distance = 0.0
	sun.light_specular = 1.0
	add_child(sun)

	moon = DirectionalLight3D.new()
	moon.name = "Moon"
	moon.light_color = Color(0.80, 0.87, 1.0)
	moon.light_energy = 0.0
	# Mondschatten nur bei Nacht (set_time): zwei Stufen und kurze Reichweite, weiter hinten sieht man sie nicht
	moon.shadow_enabled = false
	moon.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	moon.directional_shadow_max_distance = 140.0
	moon.directional_shadow_split_1 = 0.2
	moon.directional_shadow_fade_start = 0.7
	_treffer.resize(13)
	_frage.collision_mask = 1
	boden = DirectionalLight3D.new()
	boden.name = "Bodenlicht"
	boden.rotation_degrees = Vector3(90, 0, 0)
	boden.light_specular = 0.0
	boden.light_volumetric_fog_energy = 0.0
	boden.light_bake_mode = Light3D.BAKE_DISABLED
	boden.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	boden.visible = false
	add_child(boden)
	moon.directional_shadow_blend_splits = true
	moon.directional_shadow_pancake_size = 300.0
	moon.shadow_bias = 0.05
	moon.shadow_normal_bias = 1.8
	moon.light_angular_distance = 0.0
	add_child(moon)
	_add_post_fx()
	apply_quality(quality)
	set_time(hours)


static func _grade_lut() -> GradientTexture1D:
	## Farbkorrektur: kühlere Schatten, warme Lichter (nach Luminanz)
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.35, 0.7, 1.0])
	g.colors = PackedColorArray([Color(0.02, 0.03, 0.06), Color(0.30, 0.33, 0.37), Color(0.74, 0.72, 0.68), Color(1.0, 0.97, 0.90)])
	var t := GradientTexture1D.new()
	t.gradient = g
	t.width = 256
	return t


func _add_post_fx() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 1
	layer.name = "PostFX"
	var rect := ColorRect.new()
	rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/post_fx.gdshader")
	rect.material = m
	layer.add_child(rect)
	add_child(layer)


func apply_quality(q: int) -> void:
	q = clampi(q, 0, QUALITY_NAMES.size() - 1)
	quality = q
	env.sdfgi_enabled = _gi_an()
	_umgebung()
	env.ssao_enabled = q >= 1
	env.ssil_enabled = q >= 2
	env.ssr_enabled = q >= 1
	env.volumetric_fog_enabled = q >= 2
	_apply_viewport()
	var rs := RenderingServer
	rs.environment_set_ssao_quality(rs.ENV_SSAO_QUALITY_MEDIUM if q >= 2 else rs.ENV_SSAO_QUALITY_LOW, true, 0.5, 2, 60.0, 300.0)
	rs.environment_set_sdfgi_ray_count(rs.ENV_SDFGI_RAY_COUNT_32 if q >= 3 else rs.ENV_SDFGI_RAY_COUNT_16)
	# schnell einschwingen: beim Fahren rücken die Kaskaden ständig nach
	rs.environment_set_sdfgi_frames_to_converge(rs.ENV_SDFGI_CONVERGE_IN_15_FRAMES)
	# 4096 auch auf Ultra: Eine Karte mit 8192 passt bei keiner Grafikkarte in den Zwischenspeicher, jede Abtastung wird teurer. Zusammen
	# mit dem Zeichnen 3,8 ms auf der Käthe-Kollwitz-Straße, ohne sichtbaren Unterschied
	rs.directional_shadow_atlas_set_size([2048, 2048, 4096, 4096][q], true)
	# Die Filterstufe der Sonnenschatten steht für alle Grafikstufen in project.godot (2 = weich, niedrig). Hier nie setzen: Schon der Aufruf
	# von directional_soft_shadow_filter_set_quality wirft alle übersetzten Shaderfassungen weg, auch bei gleichem Wert. Das Bild stand
	# dadurch bei jedem Stufenwechsel (RX 6700 XT 20 s, M5 Pro 3 s). „Hoch“ kostete unter Bäumen außerdem 13 von 48 ms, im Bild war gegen
	# „niedrig“ nichts zu sehen, weil TAA und FSR2 das Muster mitteln
	var reach: float = [220.0, 330.0, 450.0, 600.0][q]
	sun.directional_shadow_max_distance = reach
	# Grenzen der Schattenstufen in Metern. Die erste reicht nur über das eigene Auto hinaus: Bei 31 m war ein Schattenpunkt
	# dort 3 bis 5 cm groß, breiter als der Halbschatten der Sonne, und auf Türen und Schattenrändern stand ein Zackenmuster
	sun.directional_shadow_split_1 = (9.0 if q >= 1 else 22.0) / reach
	sun.directional_shadow_split_2 = 36.0 / reach
	sun.directional_shadow_split_3 = 135.0 / reach
	# So weit zur Sonne hin werden Schattenwerfer berücksichtigt. Mit der Vorgabe (20 m) fehlte in der kurzen ersten Stufe der
	# Schatten hoher Häuser, abends auch in den anderen: Bei 7° Sonnenhöhe steht ein 25 m hohes Haus 200 m weit weg
	sun.directional_shadow_pancake_size = 300.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if q >= 1 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.shadow_enabled = true
	_sparen_anwenden()
	clouds.set_quality(q)


func _sparen_anwenden() -> void:
	## Was die Grafikstufe vorgibt, abzüglich dessen, was bildrate.gd auf dieser Karte zurücknimmt
	var rs := RenderingServer
	var s := sparen if render_scale <= 0.0 else 0
	# Volle Auflösung der Spiegelungen kostete 3,3 ms und SSIL in „hoch“ 2 ms, beides ohne sichtbaren Gewinn
	env.ssr_max_steps = [32, 48, 64, 96][quality]
	rs.environment_set_ssr_half_size(true)
	rs.environment_set_ssil_quality(rs.ENV_SSIL_QUALITY_MEDIUM if quality >= 3 and s == 0 else rs.ENV_SSIL_QUALITY_LOW, true, 0.5, 4, 60.0, 300.0)


func set_sparen(s: int) -> void:
	sparen = clampi(s, 0, SPAREN.size() - 1)
	_sparen_anwenden()
	_apply_viewport()


func _gi_an() -> bool:
	## SDFGI nur auf Wunsch (gi=2, ab „Hoch“), sonst beleuchtet der Himmel die Schattenseiten direkt. Das gilt auch für Vulkan
	## (Linux, Windows): Dort kommt zwar Sonnenlicht an, enge Höfe und Schatten zwischen hohen Häusern blieben aber schwarz
	return quality >= 2 and float(tune["gi"]) > 1.5


func _umgebung() -> void:
	## Himmels- und Bodenlicht setzen. Mit SDFGI verdeckt schon das Sondengitter, dann gilt keine Abdeckung
	var zu := 0.0 if env.sdfgi_enabled else _decke
	var enge := 0.0 if env.sdfgi_enabled else _enge
	env.ambient_light_energy = _ambient * minf(lerpf(1.0, DECKE_REST, zu), lerpf(1.0, ENGE_REST, enge))
	boden.light_energy = _boden_e * (1.0 - zu)
	boden.visible = not env.sdfgi_enabled and boden.light_energy > 0.002


func _physics_process(delta: float) -> void:
	## Abdeckung über der Kamera: ein Strahl je Schritt, nach 0,15 Sekunden sind alle 13 Richtungen einmal herum. Ein Strahl kostet
	## 0,15 ms, zwei waren das zweitteuerste Skript im Physikschritt
	if env == null or env.sdfgi_enabled:
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var welt := cam.get_world_3d().direct_space_state
	_strahl = (_strahl + 1) % 13
	var hoch := deg_to_rad(90.0 if _strahl == 0 else (55.0 if _strahl < 7 else 15.0))
	var az := TAU * float((_strahl - 1) % 6) / 6.0 + 0.3
	_frage.from = cam.global_position
	_frage.to = _frage.from + Vector3(sin(az) * cos(hoch), sin(hoch), cos(az) * cos(hoch)) * (30.0 if _strahl < 7 else 35.0)
	var t := welt.intersect_ray(_frage)
	# Fahrzeuge und Personen zählen nicht, sonst läge das eigene Autodach als Decke über der Kamera
	_treffer[_strahl] = 1.0 if not t.is_empty() and t["collider"] is StaticBody3D and not t["collider"] is AnimatableBody3D else 0.0
	var oben := _treffer[0] * 2.0
	var seite := 0.0
	for k in 6:
		oben += _treffer[1 + k]
		seite += _treffer[7 + k]
	var ziel := smoothstep(0.45, 0.95, oben / 8.0) * lerpf(0.3, 1.0, seite / 6.0)
	if absf(ziel - _decke) > 0.002 or absf(seite / 6.0 - _enge) > 0.01:
		_decke = move_toward(_decke, ziel, delta * 2.5)
		_enge = lerpf(_enge, seite / 6.0, minf(delta * 1.2, 1.0))      # träge, damit Querstraßen beim Fahren nicht flackern
		_umgebung()


static func _is_metal() -> bool:
	return RenderingServer.get_current_rendering_driver_name() == "metal"


static func upscaler_name() -> String:
	## Auf dem Mac skaliert MetalFX (zeitlich) hoch, sonst FSR2
	return "MetalFX" if _is_metal() else "FSR2"


func set_render_scale(sc: float) -> void:
	render_scale = -1.0 if sc <= 0.0 else clampf(sc, 0.5, 1.0)
	_sparen_anwenden()
	_apply_viewport()


## So viele Bildzeilen rechnet das Spiel bei „Auto“ je Grafikstufe selbst, den Rest ergänzt die zeitliche Hochskalierung. Bis 0.7.2 rechneten
## alle Stufen mit 1180, „Niedrig“ sparte deshalb nur ein Drittel gegen „Ultra“
const ZEILEN := [860.0, 1020.0, 1180.0, 1180.0]


static func auto_scale_for(out_h: float, q := 3) -> float:
	## Automatische 3D-Auflösung: intern etwa 1180 Zeilen, den Rest rechnet die zeitliche Hochskalierung dazu (4K 55 %,
	## MacBook mit 1964 Zeilen 60 %, 1440p 82 %, bis 1200 Zeilen nativ). Die früheren festen Stufen gaben 1964 Zeilen
	## 85 %: doppelt so viele Bildpunkte wie bei 1080p und damit etwa die halbe Bildrate.
	var z: float = ZEILEN[clampi(q, 0, 3)]
	if out_h <= z * 1.017:                      # bis 1200 Zeilen nativ auf „Hoch“ und „Ultra“
		return 1.0
	return clampf(z / out_h, 0.5, 1.0)


func effective_scale() -> float:
	if render_scale > 0.0:
		return render_scale
	var vp := get_viewport()
	var h := vp.get_visible_rect().size.y if vp else 1080.0
	return maxf(auto_scale_for(h, quality) * float(SPAREN[sparen]), 0.5)


var _size_hooked := false


func _apply_viewport() -> void:
	var vp := get_viewport()
	if vp == null:
		return
	if not _size_hooked:
		_size_hooked = true
		vp.size_changed.connect(func(): if render_scale <= 0.0: _apply_viewport())
	var sc := effective_scale()
	var fsr := sc < 0.99
	var up := Viewport.SCALING_3D_MODE_METALFX_TEMPORAL if _is_metal() else Viewport.SCALING_3D_MODE_FSR2
	vp.scaling_3d_mode = up if fsr else Viewport.SCALING_3D_MODE_BILINEAR
	vp.scaling_3d_scale = sc
	# FSR2 schärft nach, in der Vorgabe (0,2) so stark, dass Pflaster, Laub und Gleise beim Fahren glitzern. Gemessen in der
	# Wilsdruffer Straße: Änderung je Bild 9,0 mit Vorgabe, 7,0 ohne Nachschärfung, 6,3 mit MetalFX auf dem Mac
	# SMAA zeichnet etwas weich, die halbe Schärfung gleicht das aus
	vp.fsr_sharpness = 1.0
	# Zeitliche Glättung auf jeder Stufe: „Niedrig“ hatte bei voller Auflösung gar keine, „Mittel“ nur MSAA, das Laub, Zäune und Leitungen
	# nicht erfasst, mehr kostet und beim Umschalten alle Shader neu übersetzen ließ
	vp.msaa_3d = Viewport.MSAA_DISABLED
	vp.use_taa = not fsr
	# Dazu SMAA auf dem fertigen Bild: FSR2 und TAA ließen an Karosserie, Dachkanten und frisch aufgedeckten Stellen feine Treppen stehen.
	# Mehrkosten in der Wilsdruffer Straße unter 1 ms
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
	# GI (SDFGI/Voxel) in halber Auflösung, sobald intern mehr als ~1300 Zeilen gerechnet werden
	RenderingServer.gi_set_use_half_resolution(vp.get_visible_rect().size.y * sc > 1300.0)


func sun_vector(h: float) -> Vector3:
	## Richtung ZUR Sonne (Spielkoordinaten: +x Ost, -z Nord).
	var dec := deg_to_rad(23.44) * sin(TAU * (day_of_year - 81.0) / 365.0)
	var lat := deg_to_rad(LATITUDE)
	# Die Spieluhr zeigt Sommerzeit (MESZ): In Dresden (13,74° Ost) steht die Sonne dann um 13:05 Uhr am höchsten.
	# Vorher galt die Uhr als wahre Ortszeit – Sonnenauf- und -untergang lagen eine gute Stunde zu früh
	# (um 3 Uhr nachts dämmerte es schon rosa).
	var ha := deg_to_rad((h - 13.08) * 15.0)
	var sin_el := sin(lat) * sin(dec) + cos(lat) * cos(dec) * cos(ha)
	var el := asin(clampf(sin_el, -1.0, 1.0))
	var cos_az := (sin(dec) - sin(el) * sin(lat)) / maxf(cos(el) * cos(lat), 1e-4)
	var az := acos(clampf(cos_az, -1.0, 1.0))
	if ha > 0.0:
		az = TAU - az   # Nachmittag: westlich
	# Azimut von Nord im Uhrzeigersinn -> x = Ost, z = -Nord
	return Vector3(sin(az) * cos(el), sin(el), -cos(az) * cos(el))


func set_time(h: float) -> void:
	hours = fposmod(h, 24.0)
	if _lit_hours >= 0.0:
		_gi_lag += absf(fposmod(hours - _lit_hours + 12.0, 24.0) - 12.0)
		_gi_still = 0.0
	_lit_hours = hours
	var sv := sun_vector(hours)
	var mv := sun_vector(hours + 12.0 + 4.0)
	mv.y = -sv.y * 0.9 + 0.05
	mv = mv.normalized()
	var elev := sv.y

	sun.look_at_from_position(Vector3.ZERO, -sv, Vector3.UP if absf(sv.y) < 0.99 else Vector3.RIGHT)
	moon.look_at_from_position(Vector3.ZERO, -mv, Vector3.UP if absf(mv.y) < 0.99 else Vector3.RIGHT)
	var day := smoothstep(-0.06, 0.12, elev)
	# Sonnenlicht nach dem Weg durch die Luft (gleiche Konstanten wie im Himmel-Shader): tief stehend schwach und
	# orange, mittags fast weiß. Direktes Licht erst über dem Horizont: von unten kommendes Licht wirft keinen
	# Schatten (das Gelände ist einseitig) und ließ Gras und Büsche in der Dämmerung aufleuchten.
	var tr := sun_transmittance(elev, float(_wx[6]))
	var tmax := maxf(tr.x, maxf(tr.y, tr.z))
	sun.light_color = Color(tr.x / maxf(tmax, 1e-4), tr.y / maxf(tmax, 1e-4), tr.z / maxf(tmax, 1e-4)).linear_to_srgb()
	sun.light_energy = SUN_E0 / PI * tmax * float(tune["sun"]) * float(_wx[3]) * smoothstep(0.0, 0.05, elev)
	sun.visible = elev > 0.0 and sun.light_energy > 0.003
	# reicht, um Wiesen und Wege abseits der Laternen zu erkennen; hinter Wolken bleibt gut ein Viertel (_process)
	_moon_e = lerpf(0.065 if quality >= 2 else 0.03, 0.0, day) * (1.0 if mv.y > 0.0 else 0.0) * float(_wx[3])
	moon.light_energy = _moon_e * lerpf(0.28, 1.0, _moon_free)
	moon.visible = mv.y > 0.0 and moon.light_energy > 0.0005
	moon.shadow_enabled = quality >= 2 and not sun.visible       # rund 3,6 ms, dafür fehlen nachts die Sonnenschatten
	var night := 1.0 - smoothstep(-0.12, 0.08, elev)
	night_value = night
	RenderingServer.global_shader_parameter_set("night", night)
	# beleuchtete Fenster nach Uhrzeit: abends viele, nach Mitternacht kaum noch, morgens wieder mehr
	var lf := 0.1
	for kv in [[0.0, 0.12], [1.5, 0.05], [4.5, 0.05], [6.0, 0.22], [7.5, 0.3], [9.0, 0.1], [16.0, 0.1], [18.0, 0.3],
			[20.0, 0.45], [22.0, 0.34], [23.0, 0.22], [24.0, 0.12]]:
		if hours >= float(kv[0]):
			lf = float(kv[1])
	RenderingServer.global_shader_parameter_set("lit_frac", lf)
	# nachts die Belichtungsautomatik begrenzen: sie hellte die dunkle Stadt sonst auf Tageshelligkeit auf
	cam_attr.auto_exposure_max_sensitivity = lerpf(1600.0, float(tune["iso"]), night)
	# Untere Grenze der Belichtungsmessung: Unter Bäumen und in Gassen zog die Automatik sonst so weit auf, dass alles daneben
	# ausbrannte. Bei tiefer Sonne und Regen ist weniger Licht da, die Grenze liegt dann tiefer
	var high := smoothstep(0.05, 0.4, elev)
	var rainy := float(_wx[2])
	cam_attr.auto_exposure_min_sensitivity = lerpf(lerpf(200.0, 80.0, rainy) * lerpf(0.55, 1.0, high), 60.0, night)
	# Nacht wirkt dunkler als der Tag, sonst zieht die Automatik enge, hell beleuchtete Straßen auf Tageshelligkeit
	# Unter Regenwolken bleibt der Tag gedämpft, sonst zieht die Automatik ihn auf Sonnenhelligkeit
	cam_attr.auto_exposure_scale = float(tune["expo"]) * lerpf(lerpf(1.0, 0.55, float(_wx[2])), 1.0, night)
	env.adjustment_saturation = float(tune["sat"]) * lerpf(0.84, 1.0, smoothstep(0.05, 0.40, elev))
	_sun_dir = sv
	_moon_dir = mv
	_sky_age = 0.0
	sky_mat.set_shader_parameter("sun_dir", sv)
	sky_mat.set_shader_parameter("moon_dir", mv)
	_ambient = float(tune["amb"]) * float(_wx[4])
	boden.light_color = Color(1.0, 0.96, 0.9) * sun.light_color
	_boden_e = BODEN_ANTEIL * sun.light_energy * maxf(elev, 0.0) if sun.visible else 0.0
	_umgebung()
	# nachts trägt der Himmel über der Stadt mehr Streulicht, als die Sonden aus dem dunklen Himmelsbild holen (vor allem unter Wolken)
	# Bei Regen und tiefer Sonne kommt das meiste Licht vom Himmel, die Sonden geben davon zu wenig an Wiesen und Baumkronen weiter
	env.sdfgi_energy = float(tune["sdfgi"]) * lerpf(lerpf(lerpf(1.6, 1.0, high), 1.8, rainy), 2.4, night)
	var haze := float(_wx[5]) * float(tune["fog"])
	env.fog_light_color = Color(0.70, 0.76, 0.84).lerp(Color(0.02, 0.022, 0.03), night)
	env.fog_light_energy = lerpf(0.55, 1.0, night)
	# dichter Nebel verschluckt auch den Himmel: sonst stünden dunkle Umrisse vor hellem Grund
	var thick := smoothstep(6.0, 26.0, haze)
	env.fog_sky_affect = thick
	env.fog_aerial_perspective = lerpf(0.85, 1.0, thick)
	env.tonemap_agx_contrast = lerpf(1.5, 1.22, night)
	env.fog_density = lerpf(0.00017, 0.00022, night) * haze
	# klare Luft fast ohne Volumennebel: gegen die tiefe Sonne lagen sonst schon Häuser in 40 m Entfernung im Dunst
	env.volumetric_fog_density = float(tune["vfog"]) * (0.00018 + 0.00034 * (haze - 1.0))
	env.volumetric_fog_albedo = Color(0.92, 0.94, 1.0)
	env.volumetric_fog_emission = Color(0, 0, 0)
	# Bewölkung rechnet clouds; hier nur abgelegt, weil water.gd daran erkennt, wann es den Himmel neu abtasten muss
	sky_mat.set_shader_parameter("cloud_cover", float(_wx[1]))
	sky_mat.set_shader_parameter("cloud_dark", float(_wx[2]))
	sky_mat.set_shader_parameter("turbidity", float(_wx[6]))


static func sun_transmittance(sin_el: float, turbidity: float) -> Vector3:
	## Durchlässigkeit der Atmosphäre für das Sonnenlicht (Rayleigh, Mie, Ozon; Konstanten wie sky.gdshader)
	var r := 6371.12
	var rt := 6451.0
	var mu := maxf(sin_el, -0.02)
	var length := -r * mu + sqrt(maxf(r * r * (mu * mu - 1.0) + rt * rt, 0.0))
	var od := Vector3.ZERO
	var t0 := 0.0
	const N := 24
	for i in N:
		var t1 := length * pow(float(i + 1) / N, 2.2)
		var tm := 0.5 * (t0 + t1)
		var h := maxf(sqrt(r * r + tm * tm + 2.0 * r * tm * mu) - 6371.0, 0.0)
		od += Vector3(exp(-h / 8.0), exp(-h / 1.2), maxf(0.0, 1.0 - absf(h - 25.0) / 15.0)) * (t1 - t0)
		t0 = t1
	var mie := 3.996e-3 * 1.11 * turbidity * od.y
	return Vector3(exp(-(5.802e-3 * od.x + mie + 0.650e-3 * od.z)), exp(-(13.558e-3 * od.x + mie + 1.881e-3 * od.z)),
		exp(-(33.1e-3 * od.x + mie + 0.085e-3 * od.z)))


func set_weather(w: int) -> void:
	weather = posmod(w, WEATHER.size())
	if rain == null:
		_make_rain()
	_wx_from = _wx.duplicate()
	_wx_t = 0.0


func snap_weather() -> void:
	## Wetterzustand sofort übernehmen (Start, Entwicklerwerkzeuge) statt weich überzublenden
	_wx = (WEATHER[weather] as Array).duplicate()
	_wx_t = 1.0
	_wet = float(_wx[0])
	if rain:
		rain.emitting = weather == 2
	set_time(hours)


func _blend_weather(delta: float) -> void:
	if _wx_t >= 1.0:
		return
	_wx_t = minf(_wx_t + delta / WEATHER_BLEND, 1.0)
	var k := smoothstep(0.0, 1.0, _wx_t)
	var to: Array = WEATHER[weather]
	for i in _wx.size():
		_wx[i] = lerpf(float(_wx_from[i]), float(to[i]), k)
	# Regen setzt erst ein, wenn die Wolken da sind, und hört auf, bevor sie aufreißen
	if rain:
		rain.emitting = (weather == 2 and _wx_t > 0.55) or (weather != 2 and float(_wx_from[0]) > 0.95 and _wx_t < 0.25)
	_wx_tick -= delta
	if _wx_tick <= 0.0 or _wx_t >= 1.0:
		_wx_tick = 0.12
		set_time(hours)


func _make_rain() -> void:
	rain = GPUParticles3D.new()
	rain.name = "Rain"
	rain.amount = 14000
	rain.lifetime = 1.75
	rain.preprocess = 1.0
	rain.local_coords = false
	rain.emitting = false
	rain.visibility_aabb = AABB(Vector3(-40, -40, -40), Vector3(80, 80, 80))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(20, 2, 20)
	pm.direction = Vector3(0.08, -1, 0.04)
	pm.spread = 3.0
	pm.initial_velocity_min = 8.5        # Fallgeschwindigkeit großer Tropfen
	pm.initial_velocity_max = 10.5
	pm.gravity = Vector3.ZERO
	rain.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(0.01, 0.5)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/rain_drop.gdshader")
	q.material = m
	rain.draw_pass_1 = q
	rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(rain)


## Überdachte Bereiche: Jeder Node3D der Gruppe „trocken“ steht für einen Kasten von 1 m Kantenlänge um seinen Ursprung, seine Skalierung gibt
## die Größe vor (vom Boden bis unter das Dach). Darin fällt kein Regen. Die vier nächsten Kästen gehen an rain_drop.gdshader.
func _trocken(ort: Vector3) -> void:
	var nah: Array = []
	for n in get_tree().get_nodes_in_group("trocken"):
		var k := n as Node3D
		if k == null or not k.is_visible_in_tree():
			continue
		var lage := k.global_transform
		var weit := lage.origin.distance_to(ort) - lage.basis.get_scale().length() * 0.5
		if weit < 30.0:                                  # Tropfen sind bis 20 m zu sehen
			nah.append([weit, lage.affine_inverse()])
	nah.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
	var m := (rain.draw_pass_1 as QuadMesh).material as ShaderMaterial
	var zahl := mini(nah.size(), TROCKEN_MAX)
	m.set_shader_parameter("zonen", zahl)
	if zahl == 0:
		return
	var zeilen: Array[PackedVector4Array] = [PackedVector4Array(), PackedVector4Array(), PackedVector4Array()]
	for z in 3:
		zeilen[z].resize(TROCKEN_MAX)
		for i in zahl:
			var um: Transform3D = nah[i][1]
			zeilen[z][i] = Vector4(um.basis.x[z], um.basis.y[z], um.basis.z[z], um.origin[z])
	m.set_shader_parameter("zone_x", zeilen[0])
	m.set_shader_parameter("zone_y", zeilen[1])
	m.set_shader_parameter("zone_z", zeilen[2])


## Das indirekte Licht (SDFGI) baut altes Licht nur langsam ab. Nach einem Zeitsprung vom Tag in die Nacht blieb die Stadt sonst
## sekundenlang taghell unter schwarzem Himmel. Steht die Uhr wieder, wird der Speicher einmal geleert.
func _refresh_gi(delta: float) -> void:
	_gi_still += delta
	_gi_lag = maxf(0.0, _gi_lag - delta * 0.1)      # der normale Tageslauf holt sich selbst ein
	if _gi_lag > 0.5 and _gi_still > 0.1:
		_gi_lag = 0.0
		_sky_busy = 12.0
		if env.sdfgi_enabled:
			env.sdfgi_enabled = false
			await get_tree().process_frame
			env.sdfgi_enabled = _gi_an()


func _process(delta: float) -> void:
	_refresh_gi(delta)
	_cloud_time = fmod(_cloud_time + delta * 2.5, 86400.0)
	_blend_weather(delta)
	# Nässe weich nachführen (Straßen trocknen langsam ab), Regen folgt der Kamera
	# Erst fällt Regen, dann wird der Boden nass (etwa 15 s bis zu vollen Pfützen)
	var target_wet := float(_wx[0])
	if weather == 2 and _wx_t < 0.55:
		target_wet = minf(_wet, target_wet)
	_wet = move_toward(_wet, target_wet, delta * (0.065 if target_wet > _wet else 0.04))
	RenderingServer.global_shader_parameter_set("wetness", _wet)
	if rain != null and rain.emitting:
		var cam := get_viewport().get_camera_3d()
		if cam:
			rain.global_position = cam.global_position + Vector3(0, 12, 0) - cam.global_transform.basis.z * 10.0
			_trocken(cam.global_position)
	if time_scale != 0.0:
		# Die Uhr läuft stetig (Fahrplan, Anzeigen); Sonne und Himmel werden nur alle 20 Spielsekunden nachgeführt –
		# jede Änderung lässt den Himmel neu berechnen, bei Echtzeit sieht man den Unterschied nicht
		hours = fposmod(hours + delta * time_scale, 24.0)
		if absf(hours - _lit_hours) > 20.0 / 3600.0:
			set_time(hours)
	# Glitzern auf dem Wasser nur, wenn der Mond nicht hinter einer Wolke steht
	if moon.visible:
		clouds.probe(_moon_dir, _cloud_time)
		_moon_free = move_toward(_moon_free, clouds.clear_at, delta * 0.25)
		moon.light_energy = _moon_e * lerpf(0.28, 1.0, _moon_free)
		moon.light_specular = 0.03 * _moon_free
	# Wolkenkarte ein Stück weiterrechnen; entsteht sie nach einem Zeitsprung ganz neu, auch das Himmelslicht erneuern
	if clouds.update(_cloud_time, _sun_dir, SUN_E0, _moon_dir, float(_wx[6]), float(_wx[1]), float(_wx[2])):
		_sky_busy = 12.0
		_sky_age = INF
	# Die Karte braucht nach einem Wechsel zwei Durchgänge (4 bis 8 s), bis alle Wolken stehen. Wer den Himmel nur beim Wechsel
	# abtastet, behält das Licht eines Himmels ohne diese Wolken: Schattenseiten und Gassen blieben dunkel und bläulich
	if _wx_t < 1.0:
		_sky_busy = 12.0
	_sky_busy = maxf(0.0, _sky_busy - delta)
	_sky_age += delta
	if _sky_age > (2.0 if _sky_busy > 0.0 else 20.0):
		_sky_age = 0.0
		sky_mat.set_shader_parameter("sun_dir", _sun_dir)
