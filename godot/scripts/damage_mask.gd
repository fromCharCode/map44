class_name DamageMask
extends RefCounted
## Oberflächenschäden als Maske in fünf Ansichten (vorn, hinten, links, rechts, oben). Die Maske sagt nur, wo und wie
## stark: R Kratzer, G Fremdlack, B Ruß, A Abplatzer. Die Feinstruktur kommt im Shader aus einer kachelbaren Textur,
## deshalb genügen gut 1 cm je Bildpunkt.

const VIEW := {"front": 0, "rear": 1, "left": 2, "right": 3, "top": 4}

var w := 512
var h := 256
var lo := Vector3.ZERO
var size := Vector3.ONE
var layers: Array[PackedByteArray] = []
var tex: Texture2DArray

static var _none: Texture2DArray


## Leere Maske, bis die erste gerechnet ist. Ohne gesetzte Textur liest der Shader hier Weiß, „hint_default_black“ gilt für
## Texturfelder nicht: Der ganze Wagen stand nach dem ersten Treffer einige Bilder lang bis aufs Blech verkratzt da
static func none() -> Texture2DArray:
	if _none == null:
		var im := Image.create_empty(4, 4, false, Image.FORMAT_RGBA8)
		_none = Texture2DArray.new()
		_none.create_from_images([im, im, im, im, im])
	return _none


static func release() -> void:
	_none = null


func setup(p_lo: Vector3, p_size: Vector3, half: bool) -> void:
	lo = p_lo
	size = p_size
	w = 256 if half else 512
	h = 128 if half else 256
	if size.z > 8.0:
		# Bus und Bahn: gut 1 cm je Bildpunkt auch über zwölf Meter Länge. Mit 256 Punkten waren es 5 cm, die Schrammen sind 3 bis 10 cm
		# breit und fielen dazwischen
		w = 1024
		h = 128
	clear()


func clear() -> void:
	layers.clear()
	for i in 5:
		var b := PackedByteArray()
		b.resize(w * h * 4)
		layers.append(b)
	tex = null


## Ort im Wagen -> Lage in der Ansicht (0..1)
static func to_uv(view: int, p: Vector3, p_lo: Vector3, p_size: Vector3) -> Vector2:
	var c := (p - p_lo) / p_size
	if view < 2:
		return Vector2(c.x, 1.0 - c.y)
	if view < 4:
		return Vector2(c.z, 1.0 - c.y)
	return Vector2(c.z, c.x)


## Spuren in eine Ansicht zeichnen (Arbeitsthread). op = [von, bis, Halbmesser m, Color(R, G, B, A), true = nicht aufsummieren]
static func paint(b: PackedByteArray, pw: int, ph: int, p_lo: Vector3, p_size: Vector3, view: int, ops: Array) -> Dictionary:
	var ext := Vector2(p_size.x, p_size.y) if view < 2 else (Vector2(p_size.z, p_size.y) if view < 4 else Vector2(p_size.z, p_size.x))
	var px := ext / Vector2(pw, ph)
	for op in ops:
		var a := to_uv(view, op[0], p_lo, p_size) * ext
		var e := to_uv(view, op[1], p_lo, p_size) * ext
		var r: float = op[2]
		var sum := 0.0 if (op as Array).size() > 4 else 0.35
		var c: Color = op[3]
		var val := [c.r * 255.0, c.g * 255.0, c.b * 255.0, c.a * 255.0]
		var ab := e - a
		var l2 := maxf(ab.length_squared(), 1e-6)
		var x0 := clampi(int((minf(a.x, e.x) - r) / px.x), 0, pw - 1)
		var x1 := clampi(int((maxf(a.x, e.x) + r) / px.x) + 1, 0, pw - 1)
		var y0 := clampi(int((minf(a.y, e.y) - r) / px.y), 0, ph - 1)
		var y1 := clampi(int((maxf(a.y, e.y) + r) / px.y) + 1, 0, ph - 1)
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				var p := Vector2((x + 0.5) * px.x, (y + 0.5) * px.y)
				var t := clampf((p - a).dot(ab) / l2, 0.0, 1.0)
				var d := p.distance_to(a + ab * t) / r
				if d >= 1.0:
					continue
				var k := 1.0 - d * d * (3.0 - 2.0 * d)
				var o := (y * pw + x) * 4
				for i in 4:
					var v: float = val[i]
					if v > 0.0:
						# mehrere Treffer verstärken sich, ohne überzulaufen
						var old := float(b[o + i])
						b[o + i] = int(minf(maxf(old, v * k) + sum * minf(old, v * k), 255.0))
	return {"view": view, "bytes": b, "image": to_image(b, pw, ph)}


static func to_image(b: PackedByteArray, pw: int, ph: int) -> Image:
	var im := Image.create_from_data(pw, ph, false, Image.FORMAT_RGBA8, b)
	im.generate_mipmaps()
	return im


## fresh: Bilder aller fünf Seiten, wenn der Arbeitsthread sie schon vorbereitet hat
func adopt(list: Array, fresh: Array = []) -> void:
	if tex == null:
		var im: Array[Image] = []
		for i in 5:
			im.append(fresh[i] if fresh.size() == 5 else to_image(layers[i], w, h))
		for r in list:
			layers[r["view"]] = r["bytes"]
			im[r["view"]] = r["image"]
		tex = Texture2DArray.new()
		tex.create_from_images(im)
		return
	for r in list:
		layers[r["view"]] = r["bytes"]
		tex.update_layer(r["image"], r["view"])
