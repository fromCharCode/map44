class_name DamageField
extends RefCounted
## Verformungsgitter eines beschädigten Wagens: grobes 3D-Raster aus Verschiebungen (m) und Faltung (0..1), das der
## Vertexshader kubisch geglättet abtastet (damage_core.gdshaderinc). Ein Treffer ändert so nur rund 60 KB Textur statt
## hunderttausend Eckpunkte, und Lack, Glas, Innenraum, Fernmodell und Schatten verformen sich von selbst gleich.
##
## press() ist reine Rechnung ohne Szenenzugriff und läuft auf einem Arbeitsthread. Das Blech wird entlang der Stoßachse
## gestaucht: vorne bis zum Hindernis, nach hinten auslaufend. Schwere und wiederholte Treffer würden das Raster trotzdem
## stellenweise umklappen, deshalb hält _untangle() danach zwischen Nachbarknoten einen Mindestabstand ein.

const STEP := 0.13
const PAD := Vector3(0.20, 0.16, 0.22)
## Ansichten: Achse der Stauchung, Vorzeichen, Querachse, Hochachse (bei „top“ zweite Querachse)
const SIDES := {"front": [2, 1.0, 0, 1], "rear": [2, -1.0, 0, 1], "left": [0, 1.0, 2, 1], "right": [0, -1.0, 2, 1], "top": [1, -1.0, 2, 0]}

var lo := Vector3.ZERO
var size := Vector3.ONE
var res := Vector3i.ONE
var data := PackedFloat32Array()         # je Knoten x, y, z, Faltung
var hull := {}
var hot := AABB()                        # Quader um alle verschobenen Knoten samt Reichweite der Glättung, siehe dmg_hot_lo im Shader
var tex: ImageTexture3D                  # geltender Stand
var prev: ImageTexture3D                 # Stand vor dem laufenden Treffer, bis er eingeblendet ist
static var _none: ImageTexture3D

var _given := {}                         # Texturen, die abgefallene Teile weiter benutzen und die niemand mehr ändern darf


## Keine Verschiebung, solange noch keine gerechnet ist
static func none() -> ImageTexture3D:
	if _none == null:
		var im := Image.create_empty(2, 2, false, Image.FORMAT_RGBAH)
		_none = ImageTexture3D.new()
		_none.create(Image.FORMAT_RGBAH, 2, 2, 2, false, [im, im])
	return _none


static func release() -> void:
	_none = null


func setup(p_lo: Vector3, p_hi: Vector3, p_hull: Dictionary) -> void:
	lo = p_lo - PAD
	size = p_hi - p_lo + PAD * 2.0
	# Busse und Bahnen: gröber, sonst hätte das Gitter die fünffache Größe
	var st := STEP if size.z < 7.0 else 0.24
	res = Vector3i(ceili(size.x / st) + 1, ceili(size.y / st) + 1, ceili(size.z / st) + 1)
	hull = p_hull
	clear()


func clear() -> void:
	data = PackedFloat32Array()
	data.resize(res.x * res.y * res.z * 4)
	tex = null
	prev = null
	hot = AABB()
	_given.clear()


## Verschiebung an einem Punkt des heilen Wagens (für Räder, Scharniere, Rauch), linear gelesen
func at(p: Vector3) -> Vector3:
	return sample(data, lo, size, res, p)


static func sample(d: PackedFloat32Array, p_lo: Vector3, p_size: Vector3, r: Vector3i, p: Vector3) -> Vector3:
	var c := ((p - p_lo) / p_size).clamp(Vector3.ZERO, Vector3.ONE) * Vector3(r - Vector3i.ONE)
	var i := Vector3i(mini(int(c.x), r.x - 2), mini(int(c.y), r.y - 2), mini(int(c.z), r.z - 2))
	var f := c - Vector3(i)
	var out := Vector3.ZERO
	for k in 8:
		var ox := k & 1
		var oy := (k >> 1) & 1
		var oz := k >> 2
		var w := (f.x if ox else 1.0 - f.x) * (f.y if oy else 1.0 - f.y) * (f.z if oz else 1.0 - f.z)
		var n := ((i.z + oz) * r.y * r.x + (i.y + oy) * r.x + i.x + ox) * 4
		out += Vector3(d[n], d[n + 1], d[n + 2]) * w
	return out


static func hull_at(h: Dictionary, u: float, v: float) -> float:
	var nu: int = h["nu"]
	var nv: int = h["nv"]
	var g: PackedFloat32Array = h["d"]
	var a := clampf((u - float(h["u0"])) / (float(h["u1"]) - float(h["u0"])) * nu - 0.5, 0.0, nu - 1.001)
	var b := clampf((v - float(h["v0"])) / (float(h["v1"]) - float(h["v0"])) * nv - 0.5, 0.0, nv - 1.001)
	var i := int(a)
	var j := int(b)
	var fa := a - i
	var fb := b - j
	return lerpf(lerpf(g[j * nu + i], g[j * nu + i + 1], fa), lerpf(g[(j + 1) * nu + i], g[(j + 1) * nu + i + 1], fa), fb)


## Ein Treffer. job:
##   side   Ansicht (SIDES), dir Stoßrichtung im Wagen (zeigt nach innen)
##   u0, u1, nu, v0, v1, nv   Raster quer zur Stoßachse
##   obst   Lage der Hindernisfläche je Rasterpunkt entlang der Achse (INF = nichts), oder
##   dent   Eindringtiefe je Rasterpunkt gegenüber der jetzigen Oberfläche
##   slope  wie steil das Blech neben dem Hindernis zurückkommt (m je m), soft Auslauflänge (m)
##   fold   Faltenbildung 0..1, seed Zufall
## Rückgabe: {"data", "images", "depth": größte Eindringtiefe, "cols": Eindringtiefe je Spalte}
static func press(d: PackedFloat32Array, p_lo: Vector3, p_size: Vector3, r: Vector3i, hulls: Dictionary, job: Dictionary) -> Dictionary:
	var sd: Array = SIDES[job["side"]]
	var a: int = sd[0]
	var sg: float = sd[1]
	var ua: int = sd[2]
	var va: int = sd[3]
	var h: Dictionary = hulls[job["side"]]
	var nu: int = job["nu"]
	var nv: int = job["nv"]
	var u0: float = job["u0"]
	var v0: float = job["v0"]
	var du := (float(job["u1"]) - u0) / (nu - 1)
	var dv := (float(job["v1"]) - v0) / (nv - 1)
	var obst: PackedFloat32Array = job.get("obst", PackedFloat32Array())
	var dent: PackedFloat32Array = job.get("dent", PackedFloat32Array())
	var surf := PackedFloat32Array()             # heutige Oberfläche je Rasterpunkt
	var c := PackedFloat32Array()
	surf.resize(nu * nv)
	c.resize(nu * nv)
	for j in nv:
		for i in nu:
			var u := u0 + du * i
			var v := v0 + dv * j
			var p := Vector3.ZERO
			p[ua] = u
			p[va] = v
			p[a] = hull_at(h, u, v)
			var s := p[a] + sample(d, p_lo, p_size, r, p)[a]
			surf[j * nu + i] = s
			if not obst.is_empty():
				var o := obst[j * nu + i]
				c[j * nu + i] = maxf((o - s) * sg, 0.0) if o < 1e9 and o > -1e9 else 0.0
			else:
				c[j * nu + i] = dent[j * nu + i]
	# Blech spannt sich neben dem Hindernis: die Tiefe fällt höchstens mit der angegebenen Steigung ab
	var sl: float = job.get("slope", 1.1)
	for rep in 2:
		for j in nv:
			for i in range(1, nu):
				c[j * nu + i] = maxf(c[j * nu + i], c[j * nu + i - 1] - sl * du)
			for i in range(nu - 2, -1, -1):
				c[j * nu + i] = maxf(c[j * nu + i], c[j * nu + i + 1] - sl * du)
		for i in nu:
			for j in range(1, nv):
				c[j * nu + i] = maxf(c[j * nu + i], c[(j - 1) * nu + i] - sl * 1.2 * dv)
			for j in range(nv - 2, -1, -1):
				c[j * nu + i] = maxf(c[j * nu + i], c[(j + 1) * nu + i] - sl * 1.2 * dv)
	var b := c.duplicate()
	for j in nv:
		for i in nu:
			b[j * nu + i] = 0.5 * c[j * nu + i] + 0.125 * (c[j * nu + maxi(i - 1, 0)] + c[j * nu + mini(i + 1, nu - 1)] + c[maxi(j - 1, 0) * nu + i] + c[mini(j + 1, nv - 1) * nu + i])
	c = b
	var cmax := 0.0
	var cols := PackedFloat32Array()
	cols.resize(nu)
	for j in nv:
		for i in nu:
			cmax = maxf(cmax, c[j * nu + i])
			cols[i] = maxf(cols[i], c[j * nu + i])
	if cmax < 0.002:
		return {"data": d, "images": [] as Array[Image], "depth": 0.0, "cols": cols}
	var dir: Vector3 = (job["dir"] as Vector3)
	var da := maxf(absf(dir[a]), 0.35)
	var su := clampf(dir[ua] / da, -0.6, 0.6)
	var sv := clampf(dir[va] / da, -0.35, 0.35)
	var soft: float = job.get("soft", 0.5)
	var fold: float = job.get("fold", 1.0)
	var sd0 := float(job.get("seed", 0.0)) * 91.7
	var st := p_size / Vector3(r - Vector3i.ONE)
	var n := 0
	var u1: float = job["u1"]
	var v1: float = job["v1"]
	var reach := maxf(soft, 1.45 * cmax) + 0.35
	for kz in r.z:
		for ky in r.y:
			for kx in r.x:
				var q := Vector3(p_lo.x + st.x * kx + d[n], p_lo.y + st.y * ky + d[n + 1], p_lo.z + st.z * kz + d[n + 2])
				n += 4
				var fu := (clampf(q[ua], u0, u1) - u0) / du
				var fv := (clampf(q[va], v0, v1) - v0) / dv
				var i := mini(int(fu), nu - 2)
				var j := mini(int(fv), nv - 2)
				fu -= i
				fv -= j
				var o := j * nu + i
				var s := lerpf(lerpf(surf[o], surf[o + 1], fu), lerpf(surf[o + nu], surf[o + nu + 1], fu), fv)
				var t := (q[a] - s) * sg
				if t > reach:
					continue
				var c0 := lerpf(c[o], c[o + nu], fv)
				var c1 := lerpf(c[o + 1], c[o + nu + 1], fv)
				var cc := lerpf(c0, c1, fu)
				if cc < 0.001:
					continue
				# leichte Unregelmäßigkeit, damit keine Kante wie gestanzt aussieht
				var w := sin(q[ua] * 5.3 + sd0) * sin(q[va] * 7.1 + sd0 * 1.7)
				cc *= 1.0 + 0.09 * w * fold
				var ln := maxf(soft, 1.45 * cc)
				var x := clampf(t / ln, 0.0, 1.0)
				if x >= 1.0:
					continue
				var g := pow(1.0 - x, 1.35)
				var mv := cc * g
				var hump := 4.0 * x * (1.0 - x)
				var mu := mv * su + clampf((c1 - c0) / du * 0.30, -0.42, 0.42) * mv * 0.8
				var mw := mv * sv
				# gestauchtes Material weicht zur Seite und nach oben aus: Kotflügel beulen, die Haube steigt
				if a == 2:
					# dazu legt sich der Kotflügel in Wellen wie eine Ziehharmonika, je Seite anders versetzt
					var ph := t * 2.3 + sd0 * (1.0 if q.x > 0.0 else 1.6) + q.y * 0.35
					var tri := 1.0 - 4.0 * absf(ph - floorf(ph) - 0.5)
					mu += signf(q.x) * smoothstep(0.35, 0.80, absf(q.x)) * cc * (0.13 * hump + 0.17 * tri * minf(hump * 1.6, 1.0) * fold)
					mw += (q.y - 0.45) * 0.12 * cc * hump
				var m := n - 4
				var add := Vector3.ZERO
				add[a] = mv * sg
				add[ua] += mu
				add[va] += mw
				d[m] = clampf(d[m] + add.x, -1.1, 1.1)
				d[m + 1] = clampf(d[m + 1] + add.y, -0.6, 0.6)
				d[m + 2] = clampf(d[m + 2] + add.z, -1.2, 1.2)
				d[m + 3] = clampf(d[m + 3] + cc / ln * 1.45 * fold * minf((1.0 - x) * 1.5, 1.0), 0.0, 1.0)
	_untangle(d, r, st)
	return {"data": d, "images": to_images(d, r), "depth": cmax, "cols": cols, "hot": hot_box(d, p_lo, p_size, r)}


const GAP_MIN := 0.24             # Anteil des Knotenabstands, der auch im dicksten Knäuel bleibt
const GAP_MAX := 1.9              # so weit darf sich Blech höchstens dehnen


## Von der steifen Wagenmitte nach außen jede Rasterlinie abgehen: kein Knoten überholt seinen inneren Nachbarn
static func _untangle(d: PackedFloat32Array, r: Vector3i, st: Vector3) -> void:
	var stride := [4, r.x * 4, r.x * r.y * 4]
	for a in [2, 0, 1]:
		var na: int = r[a]
		var b: int = (a + 1) % 3
		var c: int = (a + 2) % 3
		var sa: int = stride[a]
		var h: float = st[a]
		var lo_g := h * (GAP_MIN if a == 2 else 0.40) - h
		var hi_g := h * GAP_MAX - h
		var mid := na / 2 if a != 1 else na / 3
		for j in r[c]:
			for i in r[b]:
				var o: int = i * int(stride[b]) + j * int(stride[c]) + a
				# Abstand der Nachbarn = h + (Verschiebung außen − innen); geprüft wird nur der veränderliche Teil
				for k in range(mid + 1, na):
					var n := o + k * sa
					d[n] = clampf(d[n], d[n - sa] + lo_g, d[n - sa] + hi_g)
				for k in range(mid - 1, -1, -1):
					var n := o + k * sa
					d[n] = clampf(d[n], d[n + sa] - hi_g, d[n + sa] - lo_g)


static func to_images(d: PackedFloat32Array, r: Vector3i) -> Array[Image]:
	var out: Array[Image] = []
	var n := r.x * r.y * 4
	for k in r.z:
		var im := Image.create_from_data(r.x, r.y, false, Image.FORMAT_RGBAF, d.slice(k * n, (k + 1) * n).to_byte_array())
		im.convert(Image.FORMAT_RGBAH)
		out.append(im)
	return out


## Ergebnis übernehmen (Hauptthread). Der alte Stand bleibt als prev stehen, der Shader blendet mit dmg_mix hinüber.
## Quader um alle Knoten mit Verschiebung oder Faltung. Ein Knoten wirkt über die kubische Glättung zwei Maschen weit
static func hot_box(d: PackedFloat32Array, p_lo: Vector3, p_size: Vector3, r: Vector3i) -> AABB:
	var a := Vector3i(r)
	var b := Vector3i(-1, -1, -1)
	var i := 0
	for z in r.z:
		for y in r.y:
			for x in r.x:
				if absf(d[i]) + absf(d[i + 1]) + absf(d[i + 2]) + absf(d[i + 3]) > 1e-5:
					a = a.min(Vector3i(x, y, z))
					b = b.max(Vector3i(x, y, z))
				i += 4
	if b.x < 0:
		return AABB()
	var st := p_size / Vector3(r - Vector3i.ONE)
	var from := p_lo + Vector3(a - Vector3i.ONE * 2) * st
	return AABB(from, p_lo + Vector3(b + Vector3i.ONE * 2) * st - from)


func adopt(res_d: Dictionary) -> void:
	data = res_d["data"]
	hot = res_d.get("hot", hot)
	var im: Array[Image] = res_d["images"]
	if im.is_empty():
		return
	if tex == null:
		tex = ImageTexture3D.new()
		tex.create(Image.FORMAT_RGBAH, res.x, res.y, res.z, false, to_images(_zero(), res))
	var t := prev
	prev = tex
	if t == null or _given.has(t):
		_given.erase(t)
		t = ImageTexture3D.new()
		t.create(Image.FORMAT_RGBAH, res.x, res.y, res.z, false, im)
	else:
		t.update(im)
	tex = t


## Jetzigen Stand an ein abfallendes Teil weitergeben. Alle Teile desselben Treffers teilen sich die Textur, der Wagen
## legt beim übernächsten Treffer eine neue an, statt diese zu überschreiben.
func give() -> ImageTexture3D:
	if tex != null:
		_given[tex] = true
	return tex


func _zero() -> PackedFloat32Array:
	var z := PackedFloat32Array()
	z.resize(res.x * res.y * res.z * 4)
	return z
