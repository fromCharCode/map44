class_name DamageParts
extends RefCounted
## Bewegliche Bauteile am beschädigten Wagen. Jedes hängt an einem Scharnier und schwingt als einfaches Pendel: Schwerkraft,
## Fahrtwind und die Beschleunigung des Wagens treiben es an. Der Shader bekommt je Teil nur eine Matrix, abgefallene
## Teile werden zu Physikkörpern (DamageDebris).

enum { FIX, LOOSE, GONE }

## Masse (kg), Halt: unter welchem Zustand (hp) es sich löst bzw. abfällt
const SPEC := {
	1: [16.0, 0.70, 0.12], 2: [18.0, 0.70, 0.10], 3: [28.0, 0.62, 0.12], 4: [28.0, 0.62, 0.12], 5: [25.0, 0.62, 0.12], 6: [25.0, 0.62, 0.12],
	7: [9.0, 0.60, 0.30], 8: [9.0, 0.60, 0.30], 13: [1.4, 0.80, 0.62], 14: [1.4, 0.80, 0.62], 15: [0.3, 0.72, 0.45], 16: [0.3, 0.72, 0.45],
	17: [2.0, 0.40, 0.38], 26: [1.5, 0.80, 0.60],
}

var _owner: WeakRef
var dmg: CarDamage:                # schwach gehalten: CarDamage besitzt dieses Objekt, sonst gäbe keiner den anderen frei
	get:
		return _owner.get_ref() if _owner != null else null
	set(v):
		_owner = weakref(v)
var state := {}                    # Nummer -> {"s", "ang", "vel", "pivot", "axis", "lo", "hi", "rest", "arm", "bump"}
var falling: Array = []            # Teile, die noch als Körper erzeugt werden müssen: eines je Bild, sonst ruckelt es
var bangs: Array = []              # [Weltpunkt, Stärke, Teil] für Klang und Funken, holt sich DamageFx
var _v := Vector3.ZERO
var _acc := Vector3.ZERO


func setup(d: CarDamage) -> void:
	dmg = d
	state.clear()
	falling.clear()
	for i in SPEC:
		if not d.parts.has(i):
			continue
		state[i] = _hinge(i, d.parts[i])
	_v = _velocity()


## Scharnier in Wagenkoordinaten. Drehung um axis mit positivem Winkel = öffnen bzw. herabhängen
func _hinge(i: int, p: Dictionary) -> Dictionary:
	var a: Vector3 = p["lo"]
	var b: Vector3 = p["hi"]
	var c: Vector3 = p["c"]
	var h := {"s": FIX, "ang": 0.0, "vel": 0.0, "pivot": c, "axis": Vector3.RIGHT, "lo": 0.0, "hi": 1.0, "rest": 0.0, "arm": 0.5, "t": 0.0}
	match i:
		1:
			h.merge({"pivot": Vector3(0, b.y - 0.02, b.z), "axis": Vector3.RIGHT, "hi": 1.12, "arm": 0.65}, true)
		2:
			var top := Vector3(0, b.y - 0.01, a.z)
			h.merge({"pivot": top, "axis": Vector3.LEFT, "hi": 1.25, "arm": 0.45}, true)
		3, 5:
			h.merge({"pivot": Vector3(a.x + 0.05, c.y, a.z + 0.01), "axis": Vector3.DOWN, "hi": 1.15, "arm": 0.55}, true)
		4, 6:
			h.merge({"pivot": Vector3(b.x - 0.05, c.y, a.z + 0.01), "axis": Vector3.UP, "hi": 1.15, "arm": 0.55}, true)
		7, 8:
			# hängt an einem Ende, das andere sackt auf die Straße
			var sx := 1.0 if dmg._rng.randf() < 0.5 else -1.0
			# so weit, bis das freie Ende auf der Straße aufliegt, nicht hinein
			h.merge({"pivot": Vector3(sx * b.x * 0.92, c.y + 0.12, a.z + 0.25 if i == 8 else b.z - 0.12), "axis": Vector3(0, 0, sx), "hi": clampf(a.y / (b.x * 1.92), 0.05, 0.13), "arm": 0.8}, true)
		13:
			h.merge({"pivot": Vector3(b.x, c.y, c.z), "axis": Vector3(0, 0, 1), "hi": 1.35, "arm": 0.13}, true)
		14:
			h.merge({"pivot": Vector3(a.x, c.y, c.z), "axis": Vector3(0, 0, -1), "hi": 1.35, "arm": 0.13}, true)
		15, 16:
			var sx := 1.0 if dmg._rng.randf() < 0.5 else -1.0
			h.merge({"pivot": Vector3(sx * b.x * 0.85, b.y - 0.02, c.z), "axis": Vector3(0, 0, sx), "hi": 1.4, "arm": 0.24}, true)
	return h


func _velocity() -> Vector3:
	var b := dmg.body()
	return b.linear_velocity if b != null else Vector3.ZERO


## Nach einem ausgewerteten Treffer: lösen oder abreißen
func judge(sev: float) -> void:
	for i in state:
		var h: Dictionary = state[i]
		if h["s"] == GONE:
			continue
		var hp: float = dmg.parts[i]["hp"]
		var sp: Array = SPEC[i]
		if i >= 3 and i <= 6:
			# eine eingedrückte Tür verkeilt sich im Rahmen, nur die übrigen können aus dem Schloss springen
			if absf(dmg.field.at(dmg.parts[i]["c"]).x) > 0.07:
				if h["s"] == FIX and not h.has("jam"):
					# dabei verzieht sie sich: Die Hinterkante steht einige Zentimeter vor, der Spalt läuft schräg
					h["jam"] = dmg._rng.randf_range(0.022, 0.045)
					var p: Vector3 = (h["pivot"] as Vector3) + dmg.field.at(h["pivot"])
					var tilt := Transform3D(Basis(), p) * Transform3D(Basis(Vector3.RIGHT, dmg._rng.randf_range(-0.014, 0.014)), Vector3.ZERO) * Transform3D(Basis(), -p)
					dmg.set_part_xf(i, pose(i, h["jam"]) * tilt)
				continue
			if hp < float(sp[1]) and h["s"] == FIX:
				if not h.has("lock"):
					h["lock"] = dmg._rng.randf() < 0.6
				if h["lock"] and hp > 0.25:
					continue
		var off := hp < float(sp[2])
		if off and i == 1:
			# die Haube faltet sich um den Mast und bleibt meist an den Scharnieren hängen, erst der Fahrtwind reißt sie ab
			if not h.has("tough"):
				h["tough"] = dmg._rng.randf() < 0.75
			if h["tough"]:
				off = false
				dmg.parts[i]["hp"] = float(sp[2]) + 0.10
		if off:
			drop(i, sev)
		elif hp < float(sp[1]) and h["s"] == FIX:
			h["s"] = LOOSE
			h["vel"] = dmg._rng.randf_range(0.5, 2.0) + minf(sev * 0.12, 2.0)
			# verzogenes Blech rastet nicht mehr ein und steht etwas offen
			h["rest"] = clampf((float(sp[1]) - hp) * 0.45, 0.02, 0.30) if i in [1, 2, 3, 4, 5, 6] else 0.0
			if i == 2:
				h["rest"] = 0.55 + 0.4 * dmg._rng.randf()       # Gasfedern drücken den Deckel auf


## Hängt ein Stoßfänger so weit, dass er auf der Straße schleift?
func dragging() -> bool:
	for i in [7, 8]:
		if loose(i) and float(state[i]["ang"]) > float(state[i]["hi"]) * 0.75:
			return true
	return false


func loose(i: int) -> bool:
	return state.has(i) and state[i]["s"] == LOOSE


## Ein Bit je Teil, das weit genug absteht, um einen eigenen Schatten zu brauchen
func loose_bits() -> int:
	var out := 0
	for i in state:
		if state[i]["s"] == LOOSE and float(state[i]["ang"]) > 0.04:
			out |= 1 << int(i)
	return out


## Ein Bild weiter. Rückgabe: true, wenn sich eine Matrix geändert hat. may_drop: in diesem Bild ist Zeit für ein Trümmerteil
func step(delta: float, may_drop := true) -> bool:
	if delta <= 0.0:
		return false
	if may_drop and not falling.is_empty():
		var f: Array = falling.pop_front()
		dmg.hide_part(f[0])
		dmg.make_debris(f[0], (f[1] as Transform3D).translated((f[3] as Vector3) * delta), f[2], f[3], f[4])
	var v := _velocity()
	var inv := dmg.model.global_transform.basis.inverse()
	_acc = _acc.lerp((inv * ((v - _v) / delta)).limit_length(60.0), clampf(delta * 18.0, 0.0, 1.0))
	_v = v
	var wind := inv * v                          # Geschwindigkeit im Wagen, vorwärts = −z
	var g := inv * Vector3(0, -9.81, 0)
	var moved := false
	for i in state:
		var h: Dictionary = state[i]
		if h["s"] != LOOSE:
			continue
		var ax: Vector3 = h["axis"]
		var ang: float = h["ang"]
		var c: Vector3 = (dmg.parts[i]["c"] as Vector3) - (h["pivot"] as Vector3)
		var r := Basis(ax, ang) * c
		var arm := maxf(r.length(), 0.05)
		# Trägheit und Schwerkraft greifen im Schwerpunkt an, der Wind quer zur Fläche
		var f := g - _acc
		var tq := r.cross(f).dot(ax) / (arm * arm)
		var sp := -wind.z
		match i:
			1:
				tq += signf(sp) * sp * sp * (0.018 + 0.10 * sin(ang)) / arm
			2:
				tq += (float(h["rest"]) - ang) * 26.0 - signf(sp) * sp * sp * 0.02 * sin(ang)
			3, 4, 5, 6:
				tq -= signf(sp) * sp * sp * 0.030 * sin(ang) / arm
				tq += (float(h["rest"]) - ang) * 1.2
			7, 8, 15, 16:
				tq += sin(Time.get_ticks_msec() * 0.021 + i) * minf(absf(sp), 20.0) * 0.9
		var vel: float = h["vel"]
		vel += tq * delta
		vel *= exp(-delta * (3.2 if i in [3, 4, 5, 6] else 1.7))
		ang += vel * delta
		var low: float = h["rest"] if i == 1 else 0.0
		if ang < low:
			if vel < -1.2:
				bangs.append([dmg.model.global_transform * ((h["pivot"] as Vector3) + c), -vel, i])
			ang = low
			vel = -vel * 0.28 if absf(vel) > 0.5 else 0.0
		elif ang > float(h["hi"]):
			if vel > 1.2:
				bangs.append([dmg.model.global_transform * ((h["pivot"] as Vector3) + r), vel, i])
				if i == 1 and vel > 3.0:
					dmg.crack(0, Vector3(0, 0, 0), 0.35)          # Haube schlägt gegen die Frontscheibe
				if i <= 6 and vel > 7.5:
					dmg.parts[i]["hp"] = float(dmg.parts[i]["hp"]) - 0.18
			ang = h["hi"]
			vel = -vel * 0.25 if vel > 0.6 else 0.0
		if absf(ang - float(h["ang"])) > 1e-4:
			moved = true
			dmg.set_part_xf(i, pose(i, ang))
		h["ang"] = ang
		h["vel"] = vel
		h["t"] = float(h["t"]) + delta
		# schleifende Stoßfänger und halb abgerissene Teile halten nicht ewig, schnelle Fahrt zehrt an ihnen
		if i in [7, 8, 15, 16, 13, 14, 1] and absf(sp) > 6.0:
			var wear := 0.012 if i != 1 else (0.05 if ang > 0.9 else 0.0)
			dmg.parts[i]["hp"] = float(dmg.parts[i]["hp"]) - wear * delta * absf(sp) / 10.0
		if float(dmg.parts[i]["hp"]) < float(SPEC[i][2]):
			drop(i, 2.0)
			moved = true
	return moved


func pose(i: int, ang: float) -> Transform3D:
	var h: Dictionary = state[i]
	var p: Vector3 = (h["pivot"] as Vector3) + dmg.field.at(h["pivot"])
	return Transform3D(Basis(), p) * Transform3D(Basis(h["axis"], ang), Vector3.ZERO) * Transform3D(Basis(), -p)


## Teil abreißen: am Wagen ausblenden und als Körper mit der gleichen Verformung weiterfliegen lassen
func drop(i: int, sev: float) -> void:
	var h: Dictionary = state[i]
	if h["s"] == GONE:
		return
	var xf := dmg.model.global_transform * pose(i, h["ang"])
	h["s"] = GONE
	dmg.parts[i]["gone"] = true
	var p: Dictionary = dmg.parts[i]
	var out: Vector3 = ((p["c"] as Vector3) * Vector3(1, 0.3, 1)).normalized()
	var rng := dmg._rng
	var vel := _v * 0.85 + dmg.model.global_transform.basis * (out * (0.8 + sev * 0.10) + Vector3(rng.randf_range(-0.5, 0.5), 1.0 + sev * 0.08, rng.randf_range(-0.5, 0.5)))
	var spin := Vector3(rng.randf_range(-3, 3), rng.randf_range(-3, 3), rng.randf_range(-3, 3))
	falling.append([i, xf, float(SPEC[i][0]), vel, spin])
	# was am Teil hängt, geht mit: Kennzeichen am Stoßfänger, Spiegel an der Tür
	for k in {7: [15, 17], 8: [], 2: [16], 3: [13], 4: [14]}.get(i, []):
		if state.has(k) and state[k]["s"] != GONE:
			drop(k, sev)
