extends RefCounted
## Sammelnetz für einen Abschnitt eines Straßentunnels (scripts/tunnels.gd). Belegung der Kanäle siehe shaders/tunnel.gdshader.

## Felder in assets/textures/tunnel/zeichen.png (tools/tunnel_zeichen.py), 4 × 4
enum { Z327, PFEIL, KREUZ, NOTRUF, FLUCHT_R, FLUCHT_L, SCHLAUCH, TUER, HALTVERBOT, GRUEN, GELB, ROT, KABINE, LUEFTER, LEUCHTE, SCHRANK }

var v := PackedVector3Array()
var n := PackedVector3Array()
var uv := PackedVector2Array()
var uv2 := PackedVector2Array()
var c := PackedColorArray()
var eigen := PackedByteArray()              # CUSTOM0, nur bei Einbauten
var ix := PackedInt32Array()


func leer() -> bool:
	return ix.is_empty()


func punkt(p: Vector3, nr: Vector3, u: Vector2, u2: Vector2, col: Color) -> int:
	v.append(p)
	n.append(nr)
	uv.append(u)
	uv2.append(u2)
	c.append(col)
	return v.size() - 1


## Viereck aus vier vorhandenen Punkten, Vorderseite zur Normalen des ersten Punkts (Godot: im Uhrzeigersinn)
func flaeche(a: int, b: int, d: int, e: int) -> void:
	dreieck(a, b, d)
	dreieck(a, d, e)


func dreieck(a: int, b: int, d: int) -> void:
	if (v[b] - v[a]).cross(v[d] - v[a]).dot(n[a]) > 0.0:
		ix.append_array(PackedInt32Array([a, d, b]))
	else:
		ix.append_array(PackedInt32Array([a, b, d]))


## Viereck in der Welt: Ecken a b c d, Normale nr. u = Lage je Ecke, u2 und col gemeinsam
func viereck(p: Array, nr: Vector3, u: Array, u2: Vector2, col: Color) -> void:
	var i0 := v.size()
	for k in 4:
		punkt(p[k], nr, u[k], u2, col)
	flaeche(i0, i0 + 1, i0 + 2, i0 + 3)


## Zeichen aus dem Sammelblatt: Mitte m, Blickrichtung nr, rechts (vom Betrachter) re, Breite, Höhe, Eigenlicht 0 bis 8
func zeichen(m: Vector3, nr: Vector3, re: Vector3, b: float, h: float, feld: int, licht: float, ton := Color.WHITE, streifen := false) -> void:
	var o := Vector2(feld % 4, feld / 4) * 0.25
	var e := 0.002
	var v0 := 0.0625 if streifen else 0.0           # Fluchtwegzeichen sind doppelt so breit wie hoch
	var v1 := 0.1875 if streifen else 0.25
	var x := re * b * 0.5
	var y := Vector3.UP * h * 0.5
	if absf(nr.y) > 0.9:
		y = re.cross(nr) * h * 0.5
	viereck([m - x - y, m + x - y, m + x + y, m - x + y], nr,
		[o + Vector2(e, v1 - e), o + Vector2(0.25 - e, v1 - e), o + Vector2(0.25 - e, v0 + e), o + Vector2(e, v0 + e)],
		Vector2.ZERO, Color(ton.r, ton.g, ton.b, clampf(licht / 8.0, 0.0, 1.0)))


## Quader mit Achsen bx (Breite), by (Höhe), bz (Tiefe). lage = [Strecke, quer, hoch, Tiefe ab Portal, Vektor quer].
## hoch ab 9 heißt: steht im Freien, die Leuchten der Röhre erreichen es nicht
func quader(m: Vector3, bx: Vector3, by: Vector3, bz: Vector3, gr: Vector3, farbe: Color, lage: Array, ohne_rueck := false) -> void:
	var quer: Vector3 = lage[4]
	for f in 6:
		if ohne_rueck and f == 5:
			continue
		var ax := [bx, bx, by, by, bz, bz][f] as Vector3
		var g := [gr.x, gr.x, gr.y, gr.y, gr.z, gr.z][f] as float
		var u := [by, by, bz, bz, bx, bx][f] as Vector3
		var gu := [gr.y, gr.y, gr.z, gr.z, gr.x, gr.x][f] as float
		var w := [bz, bz, bx, bx, by, by][f] as Vector3
		var gw := [gr.z, gr.z, gr.x, gr.x, gr.y, gr.y][f] as float
		var nr := ax if f % 2 == 0 else -ax
		var q := m + nr * g * 0.5
		var col := Color(nr.dot(quer) * 0.5 + 0.5, nr.y * 0.5 + 0.5, 1.0 if float(lage[2]) >= 9.0 else 0.0, clampf(float(lage[3]) / 64.0, 0.0, 1.0))
		viereck([q - u * gu * 0.5 - w * gw * 0.5, q + u * gu * 0.5 - w * gw * 0.5, q + u * gu * 0.5 + w * gw * 0.5, q - u * gu * 0.5 + w * gw * 0.5], nr,
			[Vector2(lage[0], 0), Vector2(lage[0], gu), Vector2(lage[0] + gw, gu), Vector2(lage[0] + gw, 0)], Vector2(lage[1], lage[2]), col)
		faerbe(farbe, 4)


func faerbe(farbe: Color, zahl: int) -> void:
	for k in zahl:
		eigen.append_array(PackedByteArray([int(clampf(farbe.r, 0, 1) * 255), int(clampf(farbe.g, 0, 1) * 255), int(clampf(farbe.b, 0, 1) * 255), int(clampf(farbe.a, 0, 1) * 255)]))


func in_netz(mesh: ArrayMesh, mat: Material) -> void:
	if ix.is_empty():
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = n
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_TEX_UV2] = uv2
	a[Mesh.ARRAY_COLOR] = c
	a[Mesh.ARRAY_INDEX] = ix
	var fl := 0
	if eigen.size() == v.size() * 4:
		a[Mesh.ARRAY_CUSTOM0] = eigen
		fl = Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fl)
	Ladetakt.netz(a)
	mesh.surface_set_material(mesh.get_surface_count() - 1, mat)
