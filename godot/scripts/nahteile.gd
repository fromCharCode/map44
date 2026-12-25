class_name Nahteile
extends Node3D
## Kleinteile, die nur aus der Nähe zu sehen sind (Fassadenteile, Hecken, Beetpflanzen), liegen hier als Zahlenfelder bereit und
## werden erst zu MultiMeshes, wenn die Kamera herankommt. Grund: Jeder MultiMesh belegt unter Metal unabhängig von seiner Größe
## mindestens zwei Seiten zu 16 KB, dazu Knoten und Renderer-Eintrag. Bei rund 12 000 Kleinteilen je Kachel waren das schon bei vier
## Kacheln 150 000 Seiten, 2,3 GB. Weiter entfernt sind die Teile ohnehin ausgeblendet (visibility_range), am Bild ändert sich nichts.

const ZELLE := 125.0
const VORLAUF := 45.0                # so weit vor der Sichtweite entsteht ein Teil
const NACHLAUF := 110.0              # so weit dahinter wird es wieder frei
const SCHRITT := 6.0                 # neu geprüft wird, wenn sich die Kamera so weit bewegt hat
const RUHE_US := 900                 # Rechenzeit je Bild für alle Kacheln zusammen
const STAU_US := 3500                # nach einem Sprung der Kamera oder beim Start

static var _bild := -1
static var _us := 0


class Teil:
	var netz: Mesh
	var puffer: PackedFloat32Array
	var n := 0
	var farben := false
	var eigen := false
	var stoff: Material
	var schatten := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var schatten_bis := 0.0                # > 0: eigener Knoten, der nur Schatten wirft, bis zu dieser Entfernung
	var gi := GeometryInstance3D.GI_MODE_DISABLED
	var von := 0.0
	var bis := 0.0
	var rand := 0.0
	var deko := false                      # Sichtweite folgt der Grafikstufe (Buildings.detail)
	var mm: MultiMesh                      # solange die Teile stehen

	func verstecken(i: int) -> void:
		## Umgefahrenes Stück dauerhaft ausblenden, auch wenn die Teile später neu entstehen (breakables.gd). Es bleibt am Ort und wird
		## nur winzig: Godot misst die Sichtweite ab der Mitte der Hülle, ein versetztes Teil zöge sie mit
		if i >= n:
			return
		var j := i * (12 + (4 if farben else 0) + (4 if eigen else 0))
		for q in [0, 1, 2, 4, 5, 6, 8, 9, 10]:
			puffer[j + q] *= 0.0001
		if mm != null:
			mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(puffer[j + 3], puffer[j + 7], puffer[j + 11])))


class Feld:
	var klasse := 0
	var reich := 0.0
	var deko := false
	var teile: Array[Teil] = []
	var knoten: Array[Node] = []
	var fertig := 0                        # so viele Teile stehen schon
	var soll := false


class Zelle:
	var lo := Vector3(INF, INF, INF)
	var hi := -Vector3(INF, INF, INF)
	var reich := 0.0
	var felder: Array[Feld] = []


var zellen := {}                           # Vector2i -> Zelle
var _lo := Vector3(INF, INF, INF)
var _hi := -Vector3(INF, INF, INF)
var _reich := 0.0
var _offen: Array = []                     # [Entfernung, Feld], nächstes zuletzt
var _zuletzt := Vector3(INF, INF, INF)
var _stufe := -1.0


static func an(eltern: Node3D) -> Nahteile:
	## Sammelstelle unter eltern, wird beim ersten Mal angelegt (auch im Bau-Thread)
	var n := eltern.get_node_or_null(^"Nahteile") as Nahteile
	if n == null:
		n = Nahteile.new()
		n.name = "Nahteile"
		eltern.add_child(n)
	return n


func legen(t: Teil, xfs: Array, part_xf := Transform3D.IDENTITY, farben: Array = [], eigen: Array = []) -> void:
	if xfs.is_empty():
		return
	t.n = xfs.size()
	t.puffer = RenderUtil.puffer(xfs, part_xf, t.farben, farben, t.eigen, eigen)
	var lo := Vector3(INF, INF, INF)
	var hi := -lo
	for x: Transform3D in xfs:
		lo = lo.min(x.origin)
		hi = hi.max(x.origin)
	var m := (lo + hi) * 0.5
	var c := Vector2i(floori(m.x / ZELLE), floori(m.z / ZELLE))
	var z: Zelle = zellen.get(c)
	if z == null:
		z = Zelle.new()
		zellen[c] = z
	# visibility_range zählt ab der Mitte der Hülle, also genügt sie als Maß für die Entfernung
	z.lo = z.lo.min(m)
	z.hi = z.hi.max(m)
	_lo = _lo.min(m)
	_hi = _hi.max(m)
	var reich := maxf(t.bis, t.schatten_bis) + t.rand
	var k := ceili(reich / 40.0) * (-1 if t.deko else 1)
	var f: Feld = null
	for g in z.felder:
		if g.klasse == k:
			f = g
			break
	if f == null:
		f = Feld.new()
		f.klasse = k
		f.deko = t.deko
		z.felder.append(f)
	f.teile.append(t)
	f.reich = maxf(f.reich, reich)
	z.reich = maxf(z.reich, reich)
	_reich = maxf(_reich, reich)


static func _weit(p: Vector3, lo: Vector3, hi: Vector3) -> float:
	return p.distance_to(p.clamp(lo, hi))


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or zellen.is_empty():
		return
	var p := global_transform.affine_inverse() * cam.global_position
	if p.distance_squared_to(_zuletzt) > SCHRITT * SCHRITT or not is_equal_approx(_stufe, Buildings.detail):
		_zuletzt = p
		_stufe = Buildings.detail
		_pruefen(p)
	if not _offen.is_empty():
		_bauen()


func _pruefen(p: Vector3) -> void:
	var hoch := maxf(_stufe, 1.0)
	_offen.clear()
	if _weit(p, _lo, _hi) > _reich * hoch + VORLAUF + NACHLAUF + SCHRITT and not _steht:
		return
	_steht = false
	for c: Vector2i in zellen:
		var z: Zelle = zellen[c]
		var d := _weit(p, z.lo, z.hi)
		for f in z.felder:
			var r := f.reich * (_stufe if f.deko else 1.0) + VORLAUF
			f.soll = d < r + (NACHLAUF if f.soll else 0.0)
			if f.soll:
				_steht = true
				if f.fertig < f.teile.size():
					_offen.append([d, f])
			elif not f.knoten.is_empty():
				for n in f.knoten:
					n.queue_free()
				f.knoten.clear()
				f.fertig = 0
				for t in f.teile:
					t.mm = null
	_offen.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])


var _steht := false


func _bauen() -> void:
	var nr := Engine.get_process_frames()
	if nr != _bild:
		_bild = nr
		_us = 0
	var frei := (STAU_US if _offen.size() > 24 else RUHE_US) - _us
	if frei <= 0:
		return
	var t0 := Time.get_ticks_usec()
	while not _offen.is_empty():
		var f: Feld = _offen.back()[1]
		while f.fertig < f.teile.size():
			_knoten(f, f.teile[f.fertig])
			f.fertig += 1
			if Time.get_ticks_usec() - t0 > frei:
				_us += Time.get_ticks_usec() - t0
				return
		_offen.pop_back()
	_us += Time.get_ticks_usec() - t0


func _knoten(f: Feld, t: Teil) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = t.farben
	mm.use_custom_data = t.eigen
	mm.mesh = t.netz
	mm.instance_count = t.n
	mm.buffer = t.puffer
	t.mm = mm
	var i := _instanz(mm, t)
	i.cast_shadow = t.schatten
	i.visibility_range_begin = t.von
	i.visibility_range_end = t.bis * (Buildings.detail if t.deko else 1.0)
	if t.rand > 0.0:
		i.visibility_range_end_margin = t.rand
		i.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	if t.deko:
		i.set_meta("range", t.bis)
		i.add_to_group(Buildings.DECO_GROUP)
	add_child(i)
	f.knoten.append(i)
	if t.schatten_bis > 0.0:
		var s := _instanz(mm, t)
		s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		s.visibility_range_end = t.schatten_bis
		add_child(s)
		f.knoten.append(s)


static func _instanz(mm: MultiMesh, t: Teil) -> MultiMeshInstance3D:
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	i.material_override = t.stoff
	i.gi_mode = t.gi
	return i
