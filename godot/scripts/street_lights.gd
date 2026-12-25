class_name StreetLights
extends Node3D
## Laternenlicht der Umgebung: die nächsten Laternen (über Kachelgrenzen hinweg) bekommen echte Lichtquellen aus einem
## festen Vorrat, je Leuchtentyp mit eigener Farbe und Abstrahlung. Lichter blenden weich ein und aus, damit beim Fahren
## nichts aufspringt. Weiter weg übernimmt der Lichtfleck am Boden (shaders/light_pool.gdshader).

const COUNT := [10, 24, 44, 72]          # echte Laternenlichter je Grafikstufe
const SHADOWS := [0, 0, 3, 6]            # davon mit Schattenwurf (nur die nächsten Mastleuchten)
const REACH := 130.0                     # weiter entfernte Laternen bekommen kein echtes Licht
## Leuchtentypen wie Dressing.LAMP_MODELS: [Farbe, Energie, Reichweite, nach unten gerichtet]
## 0 LED-Mast (4000 K), 1 Kandelaber (2700 K), 2 Gaslaterne, 3 Natriumdampf-Peitschenmast, 4 LED-Leiste im Dach einer Wartehalle
## Kandelaber stehen in Reihen dicht vor den Fassaden: Mit Energie 4 brannte die angestrahlte Semperoper weiß aus.
const KIND := [[Color(1.0, 0.91, 0.79), 32.0, 26.0, true], [Color(1.0, 0.82, 0.60), 2.0, 24.0, false],
	[Color(1.0, 0.84, 0.61), 1.7, 21.0, false], [Color(1.0, 0.62, 0.27), 36.0, 28.0, true],
	[Color(1.0, 0.94, 0.85), 3.5, 6.5, true]]
const SHELTER := 4

var energy := 1.0
var _quality := -1
var _free := {true: [], false: []}       # gerichtet? -> freie Lichter
var _on := {}                            # Laternenkennung -> [Licht, Zielwert, Istwert, Art]
var _timer := 0.0


func set_quality(q: int) -> void:
	_quality = clampi(q, 0, COUNT.size() - 1)
	_timer = 0.0


func update(tiles: Dictionary, focus: Vector3, night: float, delta: float) -> void:
	_timer -= delta
	if _timer <= 0.0:
		_timer = 0.3
		_select(tiles, focus, night)
	var gone: Array = []
	for id in _on:
		var e: Array = _on[id]
		e[2] = move_toward(float(e[2]), float(e[1]), delta * 1.6)
		var l: Light3D = e[0]
		l.light_energy = float(KIND[e[3]][1]) * float(e[2]) * night * energy
		if float(e[1]) <= 0.0 and float(e[2]) <= 0.0:
			gone.append(id)
	for id in gone:
		var l: Light3D = _on[id][0]
		l.visible = false
		(_free[l is SpotLight3D] as Array).append(l)
		_on.erase(id)


func _select(tiles: Dictionary, focus: Vector3, night: float) -> void:
	var want := {}
	if night > 0.02:
		var cands: Array = []
		var at := Vector2i(floori(focus.x / REACH), floori(focus.z / REACH))
		for k in tiles:
			var d: Dressing = (tiles[k] as Tile).dressing
			if d == null:
				continue
			var cells: Dictionary = _index(d)[0]
			for cx in range(at.x - 1, at.x + 2):
				for cz in range(at.y - 1, at.y + 2):
					for i: int in cells.get(Vector2i(cx, cz), []):
						var h: Vector3 = d.lamp_heads[i]
						if absf(h.x - focus.x) <= REACH and absf(h.z - focus.z) <= REACH:
							cands.append([h.distance_squared_to(focus), h, int(d.lamp_kinds[i])])
		cands.sort_custom(func(a, b): return a[0] < b[0])
		var shadows: int = SHADOWS[_quality]
		for i in mini(cands.size(), COUNT[_quality]):
			var c: Array = cands[i]
			# Kennung aus der Lage: Laternen haben keinen Schlüssel, stehen aber fest
			var id := Vector3i((c[1] as Vector3) * 10.0)
			var kd: Array = KIND[c[2]]
			var sh: bool = shadows > 0 and bool(kd[3]) and int(c[2]) != SHELTER
			if sh:
				shadows -= 1
			want[id] = true
			if not _on.has(id):
				_on[id] = [_take(bool(kd[3]), kd, c[1]), 1.0, 0.0, c[2]]
			_on[id][1] = 1.0
			(_on[id][0] as Light3D).shadow_enabled = sh
	for id in _on:
		if not want.has(id):
			_on[id][1] = 0.0


## [Laternen je Feld von REACH, Anzahl], einmal je Kachel: Der Durchlauf über alle Laternen aller Kacheln
## alle 0,3 s kostete nachts rund 0,9 ms (13.500 Laternen), so sind es 0,02 ms.
func _index(d: Dressing) -> Array:
	# Brücken hängen ihre Laternen erst nach dem Aufbau der Kachel an: bei neuer Anzahl neu einsortieren
	if d.has_meta("lamp_index") and int(d.get_meta("lamp_index")[1]) == d.lamp_heads.size():
		return d.get_meta("lamp_index")
	var cells := {}
	for i in d.lamp_heads.size():
		var h: Vector3 = d.lamp_heads[i]
		var c := Vector2i(floori(h.x / REACH), floori(h.z / REACH))
		if not cells.has(c):
			cells[c] = []
		cells[c].append(i)
	var ix := [cells, d.lamp_heads.size()]
	d.set_meta("lamp_index", ix)
	return ix


func _take(down: bool, kd: Array, at: Vector3) -> Light3D:
	var pool: Array = _free[down]
	var l: Light3D
	if pool.is_empty():
		if down:
			var s := SpotLight3D.new()
			s.spot_angle = 87.0            # 83° ließ zwischen zwei Laternen dunkle Bögen an der Fassade
			s.spot_angle_attenuation = 0.42
			s.spot_attenuation = 1.15
			s.rotation_degrees = Vector3(-90, 0, 0)
			l = s
		else:
			var o := OmniLight3D.new()
			# flacher als quadratisch: Kandelaber stehen oft keine 2 m vor der Fassade, die sonst weiß überstrahlt
			o.omni_attenuation = 0.8
			l = o
		l.light_size = 0.12
		l.light_volumetric_fog_energy = 0.6        # Lichthof in feuchter Luft
		l.shadow_bias = 0.06
		l.shadow_blur = 1.4
		l.distance_fade_enabled = true
		l.distance_fade_begin = REACH - 35.0
		l.distance_fade_length = 35.0
		l.distance_fade_shadow = 45.0
		add_child(l)
	else:
		l = pool.pop_back()
	l.light_color = kd[0]
	if l is SpotLight3D:
		(l as SpotLight3D).spot_range = kd[2]
	else:
		(l as OmniLight3D).omni_range = kd[2]
	l.light_energy = 0.0
	l.global_position = at
	l.visible = true
	l.reset_physics_interpolation()
	return l
