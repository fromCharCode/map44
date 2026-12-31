class_name Landings
extends RefCounted
## Anleger der Weißen Flotte: bündige Kaikante am Terrassenufer mit den Rampen der Landgänge, dazu Pontons, Landgänge,
## Geländer und Ausstattung. Lage aller Stege aus OpenStreetMap (assets/models/schiffe/fahrrinne.json), Bauteile aus
## anleger.glb (tools/blender/flotte/anleger.py).
## Läuft im Kachel-Thread aus Terrain.set_roads, bevor Höhenkarte und Kollision entstehen: Die Ufermauer stammt sonst aus
## walls.gd als durchgehende Brüstung und das 1-m-Gelände ragt als Schräge durch die Mauer.

const PLAN := "res://assets/models/schiffe/fahrrinne.json"
const TEILE := "res://assets/models/schiffe/anleger.glb"
const BOX := Rect2(596.0, -700.0, 1200.0, 380.0)       # Terrassenufer
const HALB := 1.55              # halbe Breite der Rampe im Kai
const STEIN := 0.09             # vordere Kante der Kantensteine, Mauerwerk wie die Wand
const KANTE := 1.15             # Tiefe der Kantensteine, dahinter Wildpflaster
const RAND := 3.2              # bis hier deckt das Pflasterband die Rasterstufe des Geländes ab
const FLUR := 2.2                # ab hier liegt die Belagsfläche unter dem Pflasterband
const HOCHWASSER := 1.15        # Fuß der Rampe über dem Wasserspiegel

static var _lock := Mutex.new()
static var _plan := {}
static var _netze := {}
static var _ringe := {}           # Festmacherringe je Kachel, daran belegen die Schiffe (boats.gd)


static func daten() -> Dictionary:
	_lock.lock()
	if _plan.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(PLAN))
		_plan = d["liegeplaetze"] if d is Dictionary else {"": {}}
		if FileAccess.file_exists(Boats.CAROLA):
			_plan.erase("7")      # läge unter dem Seitenbogen der Königin-Carola-Brücke
	var r := _plan
	_lock.unlock()
	return r


static func wasser(p: Vector2) -> float:
	return BridgeMasonry.elbe_y(p.x, p.y)


static func build_tile(t: Terrain, city: Dictionary, col: PackedFloat32Array) -> void:
	var hw := t.world_size * 0.5
	var feld := Rect2(t.center.x - hw, t.center.y - hw, hw * 2.0, hw * 2.0)
	var hier := {}
	for id: String in daten():
		var l: Dictionary = daten()[id]
		if l.has("ponton") and feld.has_point(Vector2(l["ponton"][0], l["ponton"][1])):
			hier[id] = l
	if not feld.intersects(BOX) and hier.is_empty():
		return
	var ketten: Array = _kai(city) if feld.intersects(BOX) else []
	var pens := {}
	var pflaster := {}
	for k: Dictionary in ketten:
		_rampen(k, hier)
		_profil(t, k)
		_belag(t, k)
		_gelaende(t, k, col)
		var faces := PackedVector3Array()
		_mauer(k, pens, pflaster, faces)
		_flaeche(t, k)
		_gelaender(t, k)
		_kollision(t, faces)
	_ringe_setzen(t, ketten)
	for id: String in hier:
		_anleger(t, id, hier[id], ketten, pens)
	BridgePen.flush(pens, t, BridgeMasonry.material(), 0.0)
	BridgePen.flush(pflaster, t, _pflaster(), 0.0, false)


# --- Kaimauer --------------------------------------------------------------------------------------------

static func _kai(city: Dictionary) -> Array:
	## Trennt die am Wasser stehenden Stücke aus den Stützmauern der Kachel heraus und gibt sie als Linienzüge zurück
	var out: Array = []
	var rest: Array = []
	var ufer: Array = []
	for q: Dictionary in city.get("water", []):
		for ring: Array in q["rings"]:
			for i in ring.size():
				var a := Vector2(ring[i][0], ring[i][1])
				if BOX.grow(60.0).has_point(a):
					var c: Array = ring[(i + 1) % ring.size()]
					ufer.append([a, Vector2(c[0], c[1])])
	for b: Dictionary in city.get("barriers", []):
		var pts: Array = b["pts"]
		if String(b.get("kind", "")) != "retaining_wall" or pts.size() < 2 or not BOX.has_point(Vector2(pts[0][0], pts[0][1])) or not BOX.has_point(Vector2(pts[-1][0], pts[-1][1])):
			rest.append(b)
			continue
		var lauf: Array = []
		var kai_vor := false
		for i in pts.size() - 1:
			var p := Vector2(pts[i][0], pts[i][1])
			var q := Vector2(pts[i + 1][0], pts[i + 1][1])
			var kai := false
			if p.distance_to(q) > 0.05:
				# nur Stücke, die an der Uferlinie stehen; die Wangen der Slipanlagen führen vom Wasser weg
				var m := (p + q) * 0.5
				for e: Array in ufer:
					if Geometry2D.get_closest_point_to_segment(m, e[0], e[1]).distance_to(m) < 0.9:
						kai = true
						break
			else:
				kai = kai_vor
			if lauf.is_empty() or kai != kai_vor:
				if lauf.size() > 1:
					_ablegen(b, lauf, kai_vor, out, rest)
				lauf = [pts[i]]
			lauf.append(pts[i + 1])
			kai_vor = kai
		if lauf.size() > 1:
			_ablegen(b, lauf, kai_vor, out, rest)
	if not out.is_empty():
		city["barriers"] = rest
	return out


static func _ablegen(b: Dictionary, lauf: Array, kai: bool, out: Array, rest: Array) -> void:
	if not kai:
		var c := b.duplicate()
		c["pts"] = lauf
		rest.append(c)
		return
	var p := PackedVector2Array()
	for q: Array in lauf:
		var v := Vector2(q[0], q[1])
		if p.is_empty() or p[p.size() - 1].distance_to(v) > 0.3:
			p.append(v)
	if p.size() < 2:
		return
	# Laufrichtung so, dass das Land links liegt (n = (d.y, -d.x) wie BridgePen.miter)
	var m := (p[0] + p[p.size() - 1]) * 0.5
	var d := (p[p.size() - 1] - p[0]).normalized()
	var s := BridgeMasonry.elbe_y(m.x, m.y)
	if d.x > 0.0:                                  # Altstadtseite: Land im Süden, also westwärts laufen
		p.reverse()
	var u := PackedFloat32Array([0.0])
	for i in p.size() - 1:
		u.append(u[i] + p[i].distance_to(p[i + 1]))
	out.append({"p": p, "u": u, "l": u[u.size() - 1], "w": s, "rampen": []})


static func _ort(k: Dictionary, u: float) -> Array:
	## [Punkt, Richtung] bei Bogenlänge u
	var us: PackedFloat32Array = k["u"]
	var p: PackedVector2Array = k["p"]
	var i := clampi(us.bsearch(u) - 1, 0, p.size() - 2)
	var d := (p[i + 1] - p[i]) / maxf(us[i + 1] - us[i], 0.001)
	return [p[i] + d * (u - us[i]), d]


static func _lot(k: Dictionary, q: Vector2) -> Vector2:
	## (u, d) eines Punkts: Bogenlänge und Abstand landwärts
	var us: PackedFloat32Array = k["u"]
	var p: PackedVector2Array = k["p"]
	var best := INF
	var r := Vector2(0.0, 1e6)
	for i in p.size() - 1:
		var d := p[i + 1] - p[i]
		var l := us[i + 1] - us[i]
		d /= l
		var f := clampf((q - p[i]).dot(d), 0.0, l)
		var v := q - p[i] - d * f
		var e := v.length_squared()
		if e < best:
			best = e
			r = Vector2(us[i] + f, sqrt(e) * (1.0 if v.dot(Vector2(d.y, -d.x)) >= 0.0 else -1.0))
	return r


static func _rampen(k: Dictionary, hier: Dictionary) -> void:
	## Wo kreuzt welcher Steg die Mauer, und wie tief reicht seine Rampe in den Kai?
	var p: PackedVector2Array = k["p"]
	var us: PackedFloat32Array = k["u"]
	for id: String in hier:
		var st: Array = hier[id]["steg"]
		var a := Vector2(st[0], st[1])
		var b := Vector2(st[2], st[3])
		var r := (b - a).normalized()
		for i in p.size() - 1:
			var x: Variant = Geometry2D.segment_intersects_segment(a - r * 4.0, b, p[i], p[i + 1])
			if x == null:
				continue
			var m: Vector2 = x
			var frei := m.distance_to(b)
			# Der 15-m-Landgang soll mitten auf dem Ponton enden, die Rampe zwischen 3,4 und 8,5 m lang bleiben
			var ende := clampf(0.2, 3.4 + frei - 14.75, 2.2)
			var q := (p[i + 1] - p[i]).normalized()
			(k["rampen"] as Array).append({"id": id, "m": m, "u": us[i] + m.distance_to(p[i]), "r": r, "tief": clampf(14.75 + ende - frei, 3.4, 8.5), "quer": q, "hw": HALB / maxf(absf(q.dot(r.orthogonal())), 0.6)})
			break
	(k["rampen"] as Array).sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["u"] < b["u"])


static func _profil(t: Terrain, k: Dictionary) -> void:
	## Höhe der Kaifläche an der Kante und 8 m landeinwärts, über die Rampen hinweg geglättet
	var n := int(ceil(float(k["l"]))) + 1
	var kante := PackedFloat32Array()
	var innen := PackedFloat32Array()
	var frei := PackedByteArray()
	for i in n:
		var o := _ort(k, minf(i, k["l"]))
		var q: Vector2 = o[0]
		var d: Vector2 = o[1]
		var s := Vector2(d.y, -d.x)
		kante.append(maxf(t.ground_at(q.x + s.x * 2.3, q.y + s.y * 2.3), wasser(q) + 1.6))
		innen.append(t.ground_at(q.x + s.x * 8.0, q.y + s.y * 8.0))
		var ok := 1
		for r: Dictionary in k["rampen"]:
			if absf(float(r["u"]) - i) < 7.5:
				ok = 0
		frei.append(ok)
	for a: PackedFloat32Array in [kante, innen]:
		var i := 0
		while i < n:
			if frei[i] == 1:
				i += 1
				continue
			var j := i
			while j < n and frei[j] == 0:
				j += 1
			var va := a[i - 1] if i > 0 else (a[j] if j < n else a[i])
			var vb := a[j] if j < n else va
			for x in range(i, j):
				a[x] = lerpf(va, vb, float(x - i + 1) / float(j - i + 1))
			i = j
		for _k in 6:
			var alt := a.duplicate()
			for x in n:
				a[x] = (alt[maxi(x - 2, 0)] + alt[maxi(x - 1, 0)] + alt[x] + alt[mini(x + 1, n - 1)] + alt[mini(x + 2, n - 1)]) / 5.0
	k["kante"] = kante
	k["innen"] = innen


static func _platte(k: Dictionary, u: float, d: float) -> float:
	## Höhe der Kaifläche
	var a: PackedFloat32Array = k["kante"]
	var b: PackedFloat32Array = k["innen"]
	var i := clampi(int(u), 0, a.size() - 2)
	var f := clampf(u - i, 0.0, 1.0)
	return lerpf(lerpf(a[i], a[i + 1], f), lerpf(b[i], b[i + 1], f), clampf((d - 2.3) / 5.7, 0.0, 1.0))


static func _hoehe(k: Dictionary, p: Vector2) -> float:
	var l := _lot(k, p)
	return _platte(k, l.x, l.y)


static func _belag(t: Terrain, k: Dictionary) -> void:
	## Wie weit reicht das Bruchsteinpflaster je Meter Kai landwärts? Die Bodenmaske kennt zwischen Kai und Gehweg oft
	## keinen Belag; dort liegt in Wirklichkeit Pflaster bis an den Plattenstreifen. Wiesen bleiben Wiesen.
	var n := int(ceil(float(k["l"]))) + 1
	var roh := PackedFloat32Array()
	for i in n:
		var o := _ort(k, minf(i, k["l"]))
		var q: Vector2 = o[0]
		var s := Vector2((o[1] as Vector2).y, -(o[1] as Vector2).x)
		var weit := 0.0
		for j in range(2, 64):
			var x := q + s * (j * 0.25)
			var m := t.mask_at(x.x, x.y)
			if maxf(maxf(m.r, m.g), maxf(m.b, m.a)) > 0.5:
				weit = j * 0.25
				break
			if t.cover != null:
				var f := t.cover.get_width() / t.world_size
				var c := t.cover.get_pixel(clampi(int((x.x - t.center.x + t.world_size * 0.5) * f), 0, t.cover.get_width() - 1),
					clampi(int((x.y - t.center.y + t.world_size * 0.5) * f), 0, t.cover.get_height() - 1))
				if maxf(c.r, c.g) > 0.4:
					break
		roh.append(weit if weit > RAND + 0.8 else 0.0)
	# einzelne Ausreißer der Maske überbrücken, sonst springt der Rand
	var breit := roh.duplicate()
	for i in n:
		var w: Array = []
		for j in range(maxi(i - 3, 0), mini(i + 4, n)):
			w.append(roh[j])
		w.sort()
		breit[i] = w[w.size() / 2]
		if breit[i] > 0.0:
			breit[i] += 0.9              # unter den ausgefransten Rand der Bodenmaske, sonst bleibt davor ein Streifen Erde frei
	k["breit"] = breit


static func _breite(k: Dictionary, u: float) -> float:
	var b: PackedFloat32Array = k["breit"]
	return b[clampi(int(u + 0.5), 0, b.size() - 1)]


static func _flaeche(t: Terrain, k: Dictionary) -> void:
	## Belagsfläche hinter dem Pflasterband, 3,5 cm über dem abgesenkten Gelände und 1,5 cm unter dem Band
	var b: PackedFloat32Array = k["breit"]
	var n := b.size()
	const REIHEN := 10
	var stoff := _pflaster(true)
	var rand := PackedFloat32Array()                # Abstand zum nächsten Ende der Fläche längs des Kais
	rand.resize(n)
	for i in n:
		rand[i] = 0.0 if b[i] <= 0.0 else (rand[i - 1] + 1.0 if i > 0 else 0.0)
	for i in range(n - 1, -1, -1):
		rand[i] = minf(rand[i], rand[i + 1] + 1.0 if i < n - 1 else 0.0)
	# Gerade Kartierung für die ganze Fläche: Dem Kai nachgeführt würden die Steine in jeder Biegung gestaucht oder gezerrt
	var laengs := ((_ort(k, k["l"])[0] as Vector2) - (_ort(k, 0.0)[0] as Vector2)).normalized()
	var quer := Vector2(laengs.y, -laengs.x)
	var i0 := 0
	while i0 < n - 1:
		var i1 := mini(i0 + 48, n - 1)
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var frei := PackedByteArray()
		for i in range(i0, i1 + 1):
			var u := minf(i, k["l"])
			var q: Vector2 = _ort(k, u)[0]
			var d := ((_ort(k, minf(u + 2.0, k["l"]))[0] as Vector2) - (_ort(k, maxf(u - 2.0, 0.0))[0] as Vector2)).normalized()
			var s := Vector2(d.y, -d.x)
			for j in REIHEN + 1:
				var a := lerpf(FLUR, maxf(b[i], RAND), float(j) / REIHEN)
				var x := q + s * a
				var im_steg := 0
				# am Band und um die Rampen folgt das Gelände der Kaifläche; dort nicht aus dem Raster lesen, dessen Stufe
				# zur Rampe hinab sonst Dellen ergibt
				var eben := a < RAND + 0.1
				for r: Dictionary in k["rampen"]:
					var v := x - (r["m"] as Vector2)
					var c := absf(v.dot((r["r"] as Vector2).orthogonal()))
					var e := -v.dot(r["r"]) - float(r["tief"])
					if c < HALB + FLUR and e < FLUR:
						im_steg = 1
					if c < 5.0 and e < RAND:
						eben = true
				frei.append(im_steg)
				st.set_color(Color(1.0, clampf(minf(b[i] - a, rand[i]) * 0.5, 0.0, 1.0), 0.0))
				st.set_uv(Vector2(x.dot(laengs), x.dot(quer)))
				# höchster Punkt im Umkreis, sonst stößt das Gelände zwischen zwei Eckpunkten durch den Belag
				var boden := t.ground_at(x.x, x.y)
				for v: Vector2 in [d * 0.5, d * -0.5, s * 0.5, s * -0.5]:
					boden = maxf(boden, t.ground_at(x.x + v.x, x.y + v.y))
				var platte := _platte(k, u, a) - 0.015
				st.add_vertex(Vector3(x.x, clampf(boden + 0.02, platte, platte + 0.10) if eben else boden + 0.035, x.y))
		var leer := true
		for i in range(i0, i1):
			if b[i] <= 0.0 or b[i + 1] <= 0.0:
				continue
			for j in REIHEN:
				var o := (i - i0) * (REIHEN + 1) + j
				if frei[o] + frei[o + 1] + frei[o + REIHEN + 1] + frei[o + REIHEN + 2] == 4:
					continue
				for x: int in [o, o + 1, o + REIHEN + 1, o + 1, o + REIHEN + 2, o + REIHEN + 1]:
					st.add_index(x)
				leer = false
		i0 = i1
		if leer:
			continue
		st.generate_normals()
		st.generate_tangents()
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
		mi.material_override = stoff
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 1100.0
		t.add_child(mi)


static func _gelaende(t: Terrain, k: Dictionary, col: PackedFloat32Array) -> void:
	## Rasterpunkte an der Mauer: vor ihr und in den Rampen unter Wasser, dahinter knapp unter das Pflasterband
	var ox := t.center.x - t.world_size * 0.5
	var oz := t.center.y - t.world_size * 0.5
	var p: PackedVector2Array = k["p"]
	for lage in 2:
		var w := t.grid_w + lage
		if lage == 1 and col.size() != w * w:
			continue
		var h: PackedFloat32Array = t.heights if lage == 0 else col
		var vs := 0.5 if lage == 0 else 0.0
		var fertig := {}
		for i in p.size() - 1:
			var tief := 6.5
			for r: Dictionary in k["rampen"]:
				if float(r["u"]) > float(k["u"][i]) - 9.0 and float(r["u"]) < float(k["u"][i + 1]) + 9.0:
					tief = 14.0
			for u in range(int(k["u"][i]), int(k["u"][i + 1]) + 2):
				tief = maxf(tief, _breite(k, u) + 1.0)
			var r2 := Rect2(p[i], Vector2.ZERO).expand(p[i + 1]).grow(tief)
			for z in range(maxi(int(r2.position.y - oz), 0), mini(int(r2.end.y - oz) + 1, w - 1) + 1):
				for x in range(maxi(int(r2.position.x - ox), 0), mini(int(r2.end.x - ox) + 1, w - 1) + 1):
					var ix := z * w + x
					if fertig.has(ix):
						continue
					fertig[ix] = true
					var q := Vector2(ox + x + vs, oz + z + vs)
					var l := _lot(k, q)
					var am_ende: bool = (l.x <= 0.0 or l.x >= float(k["l"])) and _ueberstand(k, q) > 0.6
					if am_ende or l.y < -6.5:
						continue
					var y := h[ix]
					var pl := _platte(k, l.x, l.y)
					if l.y < 0.95:
						h[ix] = minf(y, wasser(q) - 2.6)
						continue
					var g := 1.0 - smoothstep(RAND, 5.4, l.y)
					var fuss := false
					for r: Dictionary in k["rampen"]:
						var v := q - (r["m"] as Vector2)
						var a := -v.dot(r["r"])                                        # landwärts entlang des Stegs
						var c := absf(v.dot((r["r"] as Vector2).orthogonal()))
						if c < HALB + 0.95 and a < float(r["tief"]) + 0.95:
							fuss = true
						g = maxf(g, (1.0 - smoothstep(5.5, 7.5, c)) * (1.0 - smoothstep(float(r["tief"]) + RAND, float(r["tief"]) + 5.0, a)))
					if fuss:
						h[ix] = minf(y, wasser(q) - 0.6)
					elif g > 0.0 or l.y < _breite(k, l.x):
						# unter Pflasterband und Belagsfläche 5 cm tiefer, in der Kollision bündig
						var band := l.y < RAND or l.y < _breite(k, l.x) - 0.3
						for r: Dictionary in k["rampen"]:
							var v := q - (r["m"] as Vector2)
							if absf(v.dot((r["r"] as Vector2).orthogonal())) < HALB + RAND and -v.dot(r["r"]) < float(r["tief"]) + RAND:
								band = true
						h[ix] = lerpf(y, pl, g) - (0.05 if band and lage == 0 else 0.0)
		if lage == 0:
			t.heights = h


static func _ueberstand(k: Dictionary, q: Vector2) -> float:
	## Wie weit liegt q vor dem Anfang bzw. hinter dem Ende des Linienzugs?
	var p: PackedVector2Array = k["p"]
	var n := p.size()
	return maxf((p[0] - q).dot((p[1] - p[0]).normalized()), (q - p[n - 1]).dot((p[n - 1] - p[n - 2]).normalized()))


static func _mauer(k: Dictionary, pens: Dictionary, pflaster: Dictionary, faces: PackedVector3Array) -> void:
	## Ein Weg entlang der Kaikante, der in jede Rampe hinein und wieder heraus führt. Daran hängen Mauerfläche,
	## Kantenstein und Pflasterband. Punkte: x, z, Fußhöhe
	var w := PackedVector3Array()                   # Grundriss (y = 0)
	var fuss := PackedFloat32Array()
	var u := 0.0
	var eck: Array = []
	for r: Dictionary in k["rampen"]:
		eck.append([float(r["u"]) - float(r["hw"]), float(r["u"]) + float(r["hw"]), r])
	eck.append([float(k["l"]), INF, null])
	var us: PackedFloat32Array = k["u"]
	for e: Array in eck:
		# gerade Strecke bis zur nächsten Rampe: Knicke der Linie und höchstens 3 m lange Stücke; dicht an den Ecken
		# keine Zwischenpunkte, sonst schneiden sich die Gehrungen des Pflasterbands
		var marken: Array = [u]
		for x in us:
			if x > u + 2.7 and x < float(e[0]) - 2.7:
				marken.append(x)
		marken.append(minf(e[0], k["l"]))
		for i in marken.size() - 1:
			var n := maxi(1, int((float(marken[i + 1]) - float(marken[i])) / 3.0))
			for j in n:
				var x := lerpf(marken[i], marken[i + 1], float(j) / n)
				_punkt(w, fuss, _ort(k, x)[0], NAN)
		_punkt(w, fuss, _ort(k, marken[-1])[0], NAN)
		if e[2] == null:
			break
		var r: Dictionary = e[2]
		var a0: Vector2 = _ort(k, e[0])[0]
		var a1: Vector2 = _ort(k, e[1])[0]
		var rr: Vector2 = r["r"]
		var tief: float = r["tief"]
		var b0 := a0 - rr * tief
		var b1 := a1 - rr * tief
		var y0 := wasser(r["m"]) + HOCHWASSER
		var y1 := (_hoehe(k, b0) + _hoehe(k, b1)) * 0.5
		r["y_kopf"] = y1
		r["ecken"] = [a0, a1, b0, b1]
		_punkt(w, fuss, a0, y0)
		var zw := 2.8 / tief
		if tief > 5.2:
			_punkt(w, fuss, a0.lerp(b0, zw), lerpf(y0, y1, zw))
		_punkt(w, fuss, b0, y1)
		_punkt(w, fuss, b1, y1)
		if tief > 5.2:
			_punkt(w, fuss, a1.lerp(b1, zw), lerpf(y0, y1, zw))
		_punkt(w, fuss, a1, y0)
		# Rampe und ihr Fuß in der Mauerflucht
		var A := Vector3(a0.x, y0, a0.y)
		var B := Vector3(a1.x, y0, a1.y)
		var C := Vector3(b1.x, y1, b1.y)
		var D := Vector3(b0.x, y1, b0.y)
		var pf := BridgePen.at(pflaster, A)
		pf.set_part(0, 0.8)
		var br := a0.distance_to(a1)
		var ln := A.distance_to(D)
		var nn := (B - A).cross(D - A).normalized()
		pf.quad(A, B, C, D, nn if nn.y > 0.0 else -nn, (B - A).normalized(), Vector2(0, 0), Vector2(br, 0), Vector2(br, ln), Vector2(0, ln))
		_dreiecke(faces, A, B, C, D)
		var tiefe := Vector3(0, y0 - wasser(a0) + 1.4, 0)
		var st := BridgePen.at(pens, A)
		st.top_y = y0
		st.base_y = wasser(a0)
		st.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 1.0)
		var tq := (B - A).normalized()
		st.quad(A - tiefe, B - tiefe, B, A, Vector3(rr.x, 0, rr.y), tq, Vector2(0, -1.4), Vector2(br, -1.4), Vector2(br, y0 - st.base_y), Vector2(0, y0 - st.base_y))
		_dreiecke(faces, A - tiefe, B - tiefe, B, A)
		u = float(e[1])
	var seite := BridgePen.miter(w, 1.0)
	var s := 0.0
	var oben := PackedFloat32Array()
	var hinten := PackedFloat32Array()
	for i in w.size():
		oben.append(_hoehe(k, Vector2(w[i].x, w[i].z)))
		var q := w[i] + seite[i] * RAND
		hinten.append(_hoehe(k, Vector2(q.x, q.z)))
	# Stirnen an den Enden der Mauer
	for i: int in [0, w.size() - 1]:
		var a := w[i]
		var wa := wasser(Vector2(a.x, a.z))
		var pn := BridgePen.at(pens, a)
		pn.base_y = wa
		pn.top_y = oben[i]
		pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 1.0)
		var tg := (w[1] - w[0] if i == 0 else w[i - 1] - w[i]).normalized()
		var q := a + seite[i] * RAND
		var hu := oben[i] - wa
		pn.quad(a + Vector3(0, wa - 1.4, 0), q + Vector3(0, wa - 1.4, 0), q + Vector3(0, hinten[i], 0), a + Vector3(0, oben[i], 0), -tg, seite[i].normalized(),
			Vector2(0, -1.4), Vector2(RAND, -1.4), Vector2(RAND, hu), Vector2(0, hu))
	for i in w.size() - 1:
		var a := w[i]
		var b := w[i + 1]
		var l := a.distance_to(b)
		if l < 0.02:
			continue
		var tg := (b - a) / l
		var o := Vector3(-tg.z, 0, tg.x)                 # zum Wasser
		var wa := wasser(Vector2(a.x, a.z))
		var fa := wa - 1.4 if is_nan(fuss[i]) or is_nan(fuss[i + 1]) else fuss[i] - 0.1
		var fb := wa - 1.4 if is_nan(fuss[i]) or is_nan(fuss[i + 1]) else fuss[i + 1] - 0.1
		var pt := func(j: int, d: float, y: float) -> Vector3: return w[j] + seite[j] * d + Vector3(0, y, 0)
		var pn := BridgePen.at(pens, a)
		pn.base_y = wa
		pn.top_y = maxf(oben[i], oben[i + 1])
		if minf(oben[i] - fa, oben[i + 1] - fb) > 0.3 or maxf(oben[i] - fa, oben[i + 1] - fb) > 0.5:
			pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 1.0)
			var ya := oben[i] - 0.27
			var yb := oben[i + 1] - 0.27
			pn.quad(pt.call(i, 0.0, minf(fa, ya)), pt.call(i + 1, 0.0, minf(fb, yb)), pt.call(i + 1, 0.0, yb), pt.call(i, 0.0, ya), o, tg,
				Vector2(s, minf(fa, ya) - wa), Vector2(s + l, minf(fb, yb) - wa), Vector2(s + l, yb - wa), Vector2(s, ya - wa))
			_dreiecke(faces, pt.call(i, 0.0, fa), pt.call(i + 1, 0.0, fb), pt.call(i + 1, 0.0, oben[i + 1]), pt.call(i, 0.0, oben[i]))
		# Kantenstein: 5 cm Überstand, gebrochene Kante
		pn.set_part(BridgeMasonry.K_SLAB, 1.0)
		var prof := [[0.0, -0.27], [-0.05, -0.27], [-0.05, -0.035], [-0.015, 0.0]]
		var v := 0.0
		for j in prof.size() - 1:
			var p0: Array = prof[j]
			var p1: Array = prof[j + 1]
			var e := Vector2(float(p1[0]) - float(p0[0]), float(p1[1]) - float(p0[1]))
			var nr := (-o * -e.y + Vector3.UP * e.x).normalized() if j > 0 else Vector3.DOWN
			pn.quad(pt.call(i, p0[0], oben[i] + p0[1]), pt.call(i + 1, p0[0], oben[i + 1] + p0[1]), pt.call(i + 1, p1[0], oben[i + 1] + p1[1]), pt.call(i, p1[0], oben[i] + p1[1]), nr, tg,
				Vector2(s, v), Vector2(s + l, v), Vector2(s + l, v + e.length()), Vector2(s, v + e.length()))
			v += e.length()
		# Pflasterband bis zum Gelände
		var pf := BridgePen.at(pflaster, a)
		var fl := func(q: Vector3) -> Vector2: return Vector2(s + (q - a).dot(tg), -(q - a).dot(o))
		var tiefen: Array[float] = [-0.015, KANTE, RAND]          # die Trittfläche der Kantensteine reicht bis an die gebrochene Kante
		var C := Vector3.ZERO
		var D := Vector3.ZERO
		for j in 2:
			var f0 := maxf(tiefen[j] - STEIN, 0.0) / (RAND - STEIN)
			var f1 := (tiefen[j + 1] - STEIN) / (RAND - STEIN)
			var A: Vector3 = pt.call(i, tiefen[j], lerpf(oben[i], hinten[i] + 0.004, f0))
			var B: Vector3 = pt.call(i + 1, tiefen[j], lerpf(oben[i + 1], hinten[i + 1] + 0.004, f0))
			C = pt.call(i + 1, tiefen[j + 1], lerpf(oben[i + 1], hinten[i + 1] + 0.004, f1))
			D = pt.call(i, tiefen[j + 1], lerpf(oben[i], hinten[i] + 0.004, f1))
			pf.set_part(0, 1.0, 1.0 - j)                    # 1 = Kantenstein, 0 = Wildpflaster
			pf.quad(A, B, C, D, Vector3.UP, tg, fl.call(A), fl.call(B), fl.call(C), fl.call(D))
		_dreiecke(faces, pt.call(i, 0.0, oben[i]), pt.call(i + 1, 0.0, oben[i + 1]), C, D)
		s += l


static func _punkt(w: PackedVector3Array, f: PackedFloat32Array, p: Vector2, fuss: float) -> void:
	var q := Vector3(p.x, 0, p.y)
	if not w.is_empty() and w[w.size() - 1].distance_to(q) < 0.02:
		if not is_nan(fuss):
			f[f.size() - 1] = fuss              # Ecke zwischen Kai und Rampe
		return
	w.append(q)
	f.append(fuss)


static func _dreiecke(f: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	f.append_array([a, b, c, a, c, d])


static func _kollision(t: Terrain, faces: PackedVector3Array) -> void:
	if faces.is_empty():
		return
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	_koerper(t, sh, Transform3D.IDENTITY)


static func _koerper(eltern: Node3D, sh: Shape3D, x: Transform3D) -> void:
	var b := StaticBody3D.new()
	b.collision_layer = 1
	var c := CollisionShape3D.new()
	c.shape = sh
	c.transform = x
	b.add_child(c)
	eltern.add_child(b)


static func _pflaster(flaeche := false) -> Material:
	var name := "kai_flaeche" if flaeche else "kai_pflaster"
	var m := TexLib.get_shared(name)
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/kai_pflaster.gdshader")
	sm.set_shader_parameter("noise_tex", TexLib.noise_texture(256, 0.02, 7))
	for k: Array in [["stein_albedo", "stone_face", "albedo"], ["stein_normal", "stone_face", "normal"]]:
		sm.set_shader_parameter(k[0], TexLib.texture(k[1], k[2]))
	sm.set_shader_parameter("stein_m", TexLib.tile_size("stone_face"))
	sm.set_shader_parameter("flaeche", flaeche)
	return TexLib.shared_material(name, sm)


# --- Bauteile --------------------------------------------------------------------------------------------

static func _netz(teil: String) -> Array:
	## Stufen eines Bauteils als Netze mit fertigen Werkstoffen
	_lock.lock()
	if _netze.is_empty():
		var ps: PackedScene = load(TEILE) if ResourceLoader.exists(TEILE) else null
		_netze[""] = []
		if ps != null:
			var g := ps.instantiate()
			for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
				var n := String(mi.name)
				var k := n.substr(0, n.rfind("_L"))
				for i in mi.mesh.get_surface_count():
					var sm := mi.mesh.surface_get_material(i)
					mi.mesh.surface_set_material(i, SteamerModel._material("anleger", sm.resource_name if sm else "koerper"))
				if not _netze.has(k):
					_netze[k] = []
				(_netze[k] as Array).append(mi.mesh)
			g.free()
	var r: Array = _netze.get(teil, [])
	_lock.unlock()
	return r


static func _setzen(eltern: Node3D, teil: String, x: Transform3D, weit: float) -> void:
	## Ein Bauteil mit seinen Ausbaustufen; weit = Sichtweite in m
	var stufen := _netz(teil)
	var grenzen := [minf(weit * 0.14, 90.0), minf(weit * 0.4, 260.0), weit]
	for i in stufen.size():
		var mi := MeshInstance3D.new()
		mi.mesh = stufen[i]
		mi.transform = x
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_begin = 0.0 if i == 0 else grenzen[i - 1]
		mi.visibility_range_end = weit if i == stufen.size() - 1 else grenzen[i]
		mi.custom_aabb = SteamerModel.huelle(stufen, [Transform3D.IDENTITY])       # harter Wechsel an genau einer Stelle
		eltern.add_child(mi)


static func _basis(landwaerts: Vector2) -> Basis:
	return Basis(Vector3(landwaerts.y, 0, -landwaerts.x), Vector3.UP, Vector3(landwaerts.x, 0, landwaerts.y))


static func _anleger(t: Terrain, id: String, l: Dictionary, ketten: Array, pens: Dictionary) -> void:
	var tr := Vector2(l["ponton"][2], l["ponton"][3])
	var land := Vector2(-tr.y, tr.x) * float(l["ufer"])
	var mitte := Vector2(l["ponton"][0], l["ponton"][1])
	var wp := wasser(mitte)
	var bs := _basis(land)
	var pt := Transform3D(bs, Vector3(mitte.x, wp, mitte.y))
	var st: Array = l["steg"]
	var a := Vector2(st[0], st[1])
	var b := Vector2(st[2], st[3])
	var r := (b - a).normalized()
	if id.is_valid_int():
		_setzen(t, "ponton", pt, 1800.0)
		var gr := 0.95 if id.length() == 1 else 0.64
		for i in id.length():
			var x := 3.1 if id.length() == 1 else 2.86 + 0.48 * i
			_setzen(t, "z" + id[i], pt * Transform3D(Basis.from_scale(Vector3.ONE * gr), Vector3(x, 2.06 + (0.95 - gr) * 0.3, 2.18)), 320.0)
		_kasten(t, pt, Vector3(0, 0.2, 0), Vector3(10.4, 1.5, 5.2))
		_kasten(t, pt, Vector3(2.275, 2.3, 0.35), Vector3(2.65, 2.7, 3.6))
		_fahne(t, pt, Vector3(-4.95, 5.5, -0.6))
		for k: Dictionary in ketten:
			for q: Dictionary in k["rampen"]:
				if q["id"] == id:
					_kai_ausstatten(t, k, q, pt, id)
		return
	# Anleger außerhalb der Innenstadt: Bühne auf einem Ponton, langer Landgang vom Leinpfad
	_setzen(t, "buehne", pt, 1500.0)
	_setzen(t, "n_" + id.rstrip("0123456789"), pt, 260.0)
	_kasten(t, pt, Vector3(0, 0.15, 0), Vector3(11.0, 1.4, 5.0))
	_kasten(t, pt, Vector3(-0.6, 1.0, 0.1), Vector3(5.6, 1.1, 4.4))
	_fahne(t, pt, Vector3(0.9, 6.05, -0.2))
	var lang := a.distance_to(b) > 36.0
	var ln := 31.0 if lang else 23.0
	var y1 := wp + 1.55 + (0.66 if lang else 0.56)
	var ende := b - r * 1.4
	var h := ende - r * (ln - 0.3)
	var y0 := t.ground_at(h.x, h.y) + 0.12
	h = ende - r * sqrt(maxf(ln * ln - pow(y0 - y1, 2.0), 100.0))
	y0 = maxf(t.ground_at(h.x, h.y) + 0.12, wp + 0.8)
	_landgang(t, "stegl" if lang else "stegm", h, y0, ende, y1, 0.9)
	# Widerlager aus Sandstein unter dem Gelenk
	var pn := BridgePen.at(pens, Vector3(h.x, 0, h.y))
	pn.top_y = y0
	pn.base_y = y0 - 1.2
	pn.set_part(BridgeMasonry.K_SLAB, 1.0)
	pn.box(Vector3(h.x, y0 - 0.86, h.y) - Vector3(r.x, 0, r.y) * 0.35, Vector3(-r.y, 0, r.x) * 1.35, Vector3(0, 0.80, 0), Vector3(r.x, 0, r.y) * 0.55)
	if lang:
		var m := ende - r * 7.0
		_setzen(t, "stuetzboot", Transform3D(_basis(-r), Vector3(m.x, wasser(m), m.y)), 500.0)


static func _kasten(t: Node3D, x: Transform3D, mitte: Vector3, mass: Vector3) -> void:
	var s := BoxShape3D.new()
	s.size = mass
	_koerper(t, s, x * Transform3D(Basis.IDENTITY, mitte))


static func _fahne(t: Node3D, x: Transform3D, p: Vector3) -> void:
	var f := SteamerModel._flagge({"laenge": 0.0}, {"h": 0.72, "t": 0.0, "z": 0.0, "art": "reederei"})
	# im Spiel weht der Wind überall gleich, die Tücher stehen also in Weltrichtung
	f.transform = Transform3D(Basis(Vector3.UP, 1.1), x * p)
	t.add_child(f)


static func _landgang(t: Node3D, teil: String, h: Vector2, y0: float, e: Vector2, y1: float, halb: float) -> Transform3D:
	var a := Vector3(h.x, y0, h.y)
	var d := (Vector3(e.x, y1, e.y) - a).normalized()
	var x := Vector3.UP.cross(-d).normalized()
	var bs := Basis(x, (-d).cross(x), -d)
	_setzen(t, teil, Transform3D(bs, a), 1300.0)
	var l := {"steg": 15.0, "stegm": 23.0, "stegl": 31.0}[teil] as float
	var s := BoxShape3D.new()
	s.size = Vector3(halb * 2.0, 0.3, l + 1.0)
	_koerper(t, s, Transform3D(bs, a) * Transform3D(Basis.IDENTITY, Vector3(0, -0.15, -l * 0.5)))
	for sg: float in [-1.0, 1.0]:
		var g := BoxShape3D.new()
		g.size = Vector3(0.06, 1.1, l)
		_koerper(t, g, Transform3D(bs, a) * Transform3D(Basis.IDENTITY, Vector3(sg * halb, 0.55, -l * 0.5)))
	return Transform3D(bs, a)


static func _gelaender(t: Terrain, k: Dictionary) -> void:
	## Rohrgeländer 1,5 m hinter der Kante, an jeder Rampe bis zu den Torpfosten geführt
	var zuege: Array = []
	var zug := PackedVector2Array()
	var us: PackedFloat32Array = k["u"]
	var auf := func(u: float) -> Vector2:
		var o := _ort(k, u)
		return (o[0] as Vector2) + Vector2((o[1] as Vector2).y, -(o[1] as Vector2).x) * 1.5
	zug.append(auf.call(0.3))
	var ab := 0.0
	for r: Dictionary in k["rampen"] + [{}]:
		var bis: float = float(k["l"]) - 0.3
		if not r.is_empty():
			bis = float(r["u"]) - float(r["hw"]) - 0.35
		for u in us:
			if u > ab + 1.0 and u < bis - 1.0:
				zug.append(auf.call(u))
		if r.is_empty():
			zug.append(auf.call(bis))
			zuege.append(zug)
			break
		var e: Array = r["ecken"]
		var q := ((e[0] as Vector2) - (e[1] as Vector2)).normalized() * 0.34
		var rr: Vector2 = r["r"]
		zug.append((e[0] as Vector2) + q - rr * 1.5)
		zug.append((e[2] as Vector2) + q)
		zuege.append(zug)
		zug = PackedVector2Array([(e[3] as Vector2) - q, (e[1] as Vector2) - q - rr * 1.5])
		ab = float(r["u"]) + float(r["hw"]) + 0.35
	var netze := _netz("kaigelaender")
	for z: PackedVector2Array in zuege:
		var xs: Array = []
		for i in z.size() - 1:
			var l := z[i].distance_to(z[i + 1])
			if l < 0.2:
				continue
			var n := maxi(1, int(round(l / 2.4)))
			for j in n:
				var p := z[i].lerp(z[i + 1], float(j) / n)
				var q := z[i].lerp(z[i + 1], float(j + 1) / n)
				var a := Vector3(p.x, _hoehe(k, p), p.y)
				var b := Vector3(q.x, _hoehe(k, q), q.y)
				var x := (b - a) / 2.4
				xs.append(Transform3D(Basis(x, Vector3.UP, x.normalized().cross(Vector3.UP).normalized()), a))
		for c in range(0, xs.size(), 14):
			for i in netze.size():
				var mm := MultiMesh.new()
				RenderUtil.fill_multimesh(mm, xs.slice(c, c + 14))
				mm.mesh = netze[i]
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = mm
				mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				mi.visibility_range_begin = [0.0, 60.0, 190.0][i]
				mi.visibility_range_end = [60.0, 190.0, 620.0][i]
				mi.custom_aabb = SteamerModel.huelle(netze, xs.slice(c, c + 14))
				t.add_child(mi)


static func _ringe_setzen(t: Terrain, ketten: Array) -> void:
	## Eiserne Ringe in den Kantensteinen, alle 14 m. Von dort laufen die Drahtseile zu Bug und Heck der Schiffe
	var alle := PackedVector3Array()
	for k: Dictionary in ketten:
		var u := 5.0
		while u < float(k["l"]) - 4.0:
			var frei := true
			for r: Dictionary in k["rampen"]:
				if absf(float(r["u"]) - u) < float(r["hw"]) + 1.6:
					frei = false
			if frei:
				var o := _ort(k, u)
				var s := Vector2((o[1] as Vector2).y, -(o[1] as Vector2).x)
				var p: Vector2 = o[0] + s * 0.75
				var q := Vector3(p.x, _platte(k, u, 0.75), p.y)
				_setzen(t, "anker", Transform3D(_basis(s), q), 90.0)
				alle.append(q)
			u += 14.0
	_lock.lock()
	_ringe[t.center] = alle
	_lock.unlock()


static func ring_nahe(p: Vector2, weit: float) -> Vector3:
	## Nächster Festmacherring im Umkreis, sonst INF (Kachel noch nicht geladen oder kein Kai)
	var r := Vector3.INF
	if not _lock.try_lock():      # nie warten: Ein Kachelfaden hält die Sperre beim Laden und braucht dafür den Hauptfaden. Dann eben im nächsten Bild
		return r
	for a: PackedVector3Array in _ringe.values():
		for q in a:
			var d := Vector2(q.x, q.z).distance_to(p)
			if d < weit:
				weit = d
				r = q
	_lock.unlock()
	return r


static func _kai_ausstatten(t: Terrain, k: Dictionary, q: Dictionary, pt: Transform3D, id: String) -> void:
	var r: Vector2 = q["r"]
	var m: Vector2 = q["m"]
	var tief: float = q["tief"]
	var quer := Vector2(-r.y, r.x)                          # stromauf, wie x des Pontons
	if quer.dot(Vector2(pt.basis.x.x, pt.basis.x.z)) < 0.0:
		quer = -quer
	var bs := _basis(-r)
	var wp := wasser(m)
	var h := m - r * (tief + 0.05)
	var y0 := float(q["y_kopf"]) + 0.06
	var y1 := pt.origin.y + 0.95 + 0.44
	var gang := _landgang(t, "steg", h, y0, h + r * sqrt(225.0 - pow(y0 - y1, 2.0)), y1, 1.0)
	# Nummer des Anlegers im blauen Feld der Tafeln am Geländer (Maße wie in tools/blender/flotte/anleger.py, landgang)
	for seite: float in [-1.0, 1.0]:
		for blick: float in [-1.0, 1.0]:
			var lage := Basis(Vector3(0, 0, blick), Vector3.UP, Vector3(-blick, 0, 0)).scaled_local(Vector3.ONE * 0.38)
			for i in id.length():
				var versatz := blick * (0.21 * (2.0 * i - id.length() + 1.0) * 0.6 - 1.4)
				_setzen(t, "w" + id[i], gang * Transform3D(lage, Vector3(seite * 1.035 - blick * 0.017, 0.41, -9.7 + versatz)), 160.0)
	# c = quer zum Steg (stromauf +), a = landwärts ab Mauerflucht
	var ort := func(c: float, a: float) -> Vector3:
		var p := m + quer * c - r * a
		return Vector3(p.x, _hoehe(k, p), p.y)
	for c: float in [-1.0, 1.0]:
		_setzen(t, "torpfosten", Transform3D(bs, ort.call(c * (HALB + 0.34), tief + 0.20)), 260.0)
		var ring: Vector3 = ort.call(c * 6.6 + 1.2, 0.95)
		_setzen(t, "anker", Transform3D(bs, ring), 90.0)
		_trosse(t, ring + Vector3(0, 0.05, 0), pt * Vector3(4.6 * c, 1.25, 1.9), 22, 0.012, 0.2)
	_setzen(t, "stele", Transform3D(bs, ort.call(HALB + 2.5, tief + 1.4)), 420.0)
	_setzen(t, "papierkorb", Transform3D(bs, ort.call(-HALB - 1.5, tief + 0.6)), 220.0)
	_setzen(t, "fahrplantafel", Transform3D(bs, ort.call(-HALB - 4.6, 1.56)), 420.0)
	_setzen(t, "steinbank", Transform3D(bs, ort.call(HALB + 7.5, 5.2)), 300.0)
	_kasten(t, Transform3D(bs, ort.call(HALB + 2.5, tief + 1.4)), Vector3(0, 1.4, 0), Vector3(0.86, 2.8, 0.42))


static func _trosse(t: Node3D, a: Vector3, b: Vector3, stoff := 23, dick := 0.018, hang := 0.35) -> MeshInstance3D:
	## Festmacherleine (Tauwerk) oder Drahtseil (stoff 22) mit leichtem Durchhang
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 14
	var d := (b - a).normalized()
	var x := d.cross(Vector3.UP).normalized()
	var y := x.cross(d)
	for i in n + 1:
		var f := float(i) / n
		var p := a.lerp(b, f) - Vector3(0, 4.0 * f * (1.0 - f) * hang, 0) - a
		for j in 7:
			var w := TAU * j / 6.0
			var o := x * cos(w) + y * sin(w)
			st.set_color(Color(stoff * 8.0 / 255.0, 1.0, 0.4, 0.1))
			st.set_normal(o)
			st.set_uv(Vector2(f * a.distance_to(b), j / 6.0 * 0.1))
			st.add_vertex(p + o * dick)
	for i in n:
		for j in 6:
			var c := i * 7 + j
			for q: int in [c, c + 1, c + 8, c, c + 8, c + 7]:
				st.add_index(q)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)
	mi.material_override = SteamerModel._material("anleger", "koerper")
	mi.position = a
	mi.visibility_range_end = 160.0
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	t.add_child(mi)
	return mi
