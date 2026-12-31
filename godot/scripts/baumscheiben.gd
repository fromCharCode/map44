extends RefCounted
## Baumscheiben: rechteckige Flächen mit Einfassung um Bäume in Gehwegen und auf Plätzen, parallel zum nächsten Bordstein.
##
## Der Belag läuft in der Bodenkarte durch (tools/baumscheiben.py), die Scheibe liegt als eigenes Netz wenige Zentimeter darüber.
## Auf Wiesen und in Parks gibt es keine: Dort bleibt der weiche Übergang des Geländes.
## Maße und Füllung sind eine ANNAHME nach Dresdner Regelbild, gemessen ist nur der Standort des Baums. Beides wechselt je
## Straßenabschnitt, damit eine Reihe einheitlich aussieht. Die Einfassung (Granit oder Betonbord) wählt der Shader nach dem Gehwegbelag.

const FACH := 8.0                               # Raster der Bordsteinstücke
const SUCHE := 9.0                              # bis hierher gilt der Bordstein als Kante, an die sich die Scheibe legt
const WEITER := 5                               # Rasterzellen, in denen sonst noch nach einer Richtung gesucht wird
const FEHLT := 6                                # von 16 Punkten ringsum dürfen so viele unbefestigt sein, wie in tools/baumscheiben.py
const GRUPPE := 4.0                             # zwei Nachbarn näher als das: Gehölz ohne Scheiben
const STEIL := 0.22
const SICHT := 140.0
const SICHT_KRAUT := 45.0
const BORD := 0.17                              # Bordsteinkante und Oberseite, daran schließt die Scheibe an
enum { ERDE, BEWUCHS, ROST }
const KRAUT := [[7.0, Vector2(0.38, 0.22)], [1.0, Vector2(0.34, 0.12)], [2.0, Vector2(0.34, 0.30)], [6.0, Vector2(0.30, 0.20)]]    # Schicht im Grasatlas, Größe
## Hier liegen teils Gitterroste: [Mitte, Radius] für Altstadt mit Prager Straße, Innere Neustadt
const INNENSTADT := [[Vector2(380.0, 60.0), 620.0], [Vector2(200.0, 780.0), 420.0], [Vector2(930.0, -1050.0), 430.0]]

## Vorgabe aus, bis die Bodenkarten geschlossen sind (tools/baumscheiben.py): Sonst schaut das alte grüne Oval unter der Scheibe
## hervor. Zum Ansehen die Umgebungsvariable MAP44_BAUMSCHEIBEN setzen
static var an := OS.has_environment("MAP44_BAUMSCHEIBEN")
static var _netz: ArrayMesh
static var _karte: ShaderMaterial


static func release() -> void:
	_netz = null
	_karte = null


## Läuft im Kachel-Thread (dressing.gd _trees), wenn Bordsteine und Baumliste feststehen
static func build(eltern: Node3D, t: Terrain, trees: Array) -> void:
	if not an or t.mask == null:
		return
	var borde := _raster(t.curbs)
	var scheiben: Array = []
	var belegt := {}                            # Raster -> Nummern in scheiben, gegen Überschneidungen
	for b: Array in _auf_belag(t, trees):
		var s := _scheibe(t, borde, b)
		if not s.is_empty() and _platz(s, scheiben, belegt):
			scheiben.append(s)
	var xfs: Array = []
	var zusatz: Array = []
	var kraut := [[], []]
	for s: Dictionary in scheiben:
		var x := _lage(t, s)
		if maxf(absf(x.basis.x.y) / float(s["lang"]), absf(x.basis.z.y) / float(s["breit"])) > STEIL:
			continue                               # Böschung oder Mauerkante
		xfs.append(x)
		var o: Vector2 = s["stamm"]
		zusatz.append(Color(float(s["art"]) + 0.9 * float(s["zufall"]), o.x, o.y, s["dick"]))
		_kraut(kraut, s, x)
	if xfs.is_empty():
		return
	if _netz == null:
		_netz = _form()
	var stoff := ShaderMaterial.new()
	stoff.shader = load("res://shaders/baumscheibe.gdshader")
	for p in ["splat2", "noise_tex", "albedo_arr", "normal_arr", "rh_arr", "world_size", "tile_center", "tile_m"]:
		stoff.set_shader_parameter(p, t.material.get_shader_parameter(p))
	var lod = preload("res://scripts/park_gardens.gd")._lod(eltern)
	lod.fern("baumscheibe", xfs, _netz, stoff, SICHT, false, zusatz)
	lod.karten("scheibenkraut", kraut[0], kraut[1], Allotments._cross(), _krautstoff(), SICHT_KRAUT)


## Durchgehende Erdstreifen mit Baumreihe statt einzelner Scheiben: spärlicher Bewuchs in den Umrissen ringe [[[x, z], …], …]. Den
## Boden zeichnet das Gelände (Belag "dirt", tools/wegraender.py). Bäume mit geprüftem Standort (achtes Feld, TreeModels.pick) bekommen
## ohnehin keine Scheibe. Läuft im Kachel-Thread, ein Aufruf je Kachel; stauden = Büschel je m²
static func streifen(eltern: Node3D, t: Terrain, ringe: Array, stauden := 0.6) -> void:
	var borde := _raster(t.curbs)
	var kraut := [[], []]
	for punkte: Array in ringe:
		var ring := PackedVector2Array()
		for p: Array in punkte:
			ring.append(Vector2(p[0], p[1]))
		var hof := Rect2(ring[0], Vector2.ZERO)
		for p in ring:
			hof = hof.expand(p)
		# Am Rand wächst mehr als in der Mitte, dort wird der Boden festgetreten
		var innen := Geometry2D.offset_polygon(ring, -0.40)
		var n := int(hof.get_area() * stauden * 2.0)
		for i in n:
			var p := hof.position + hof.size * Vector2(fposmod(i * 0.754877 + 0.31, 1.0), fposmod(i * 0.569840 + 0.77, 1.0))
			if not t.contains(p.x, p.y) or not Geometry2D.is_point_in_polygon(p, ring):
				continue
			var r := TreeModels.hash01(p.x, p.y)
			var r2 := fposmod(r * 17.3, 1.0)
			# in Gruppen von ein bis zwei Metern, dazwischen kahle Erde
			var gruppe := TreeModels.hash01(floorf(p.x / 1.6) * 3.1, floorf(p.y / 1.6) * 1.7)
			var mitte := innen.any(func(q: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(p, q))
			if fposmod(r * 5.9, 1.0) > (0.35 if mitte else 0.75) * (0.3 if gruppe < 0.5 else 1.4):
				continue
			var sorte := 0 if r2 < 0.45 else (1 if r2 < 0.70 else (2 if r2 < 0.88 else 3))
			var gross: Vector2 = KRAUT[sorte][1] * lerpf(0.6, 1.15, fposmod(r * 7.9, 1.0))
			var ort := {"bord": _bord(t, borde, p), "quer": Vector2.ZERO}
			if not ort["bord"].is_empty():
				ort["quer"] = ort["bord"]["quer"]
			var fuss := Vector3(p.x, _hoehe(t, ort, p), p.y)
			kraut[0].append(Transform3D(Basis(Vector3.UP, r2 * TAU).scaled(Vector3(gross.x, gross.y, gross.x)), fuss))
			kraut[1].append(Color(KRAUT[sorte][0], r, 0.0, SICHT_KRAUT))
	if not kraut[0].is_empty():
		preload("res://scripts/park_gardens.gd")._lod(eltern).karten("streifenkraut", kraut[0], kraut[1], Allotments._cross(), _krautstoff(), SICHT_KRAUT)


static func _krautstoff() -> ShaderMaterial:
	if _karte == null:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/veg_card.gdshader")
		m.set_shader_parameter("grass_col", TreeModels.tex("veg_grass_col"))
		_karte = m
	return _karte


## Nächstes Bordsteinstück im Umkreis von SUCHE: Linie, Stützpunkt, Anfang, Ende, Fußpunkt und Richtung weg von der Fahrbahn. Leer, wenn
## keines nah genug ist
static func _bord(t: Terrain, borde: Dictionary, p: Vector2) -> Dictionary:
	var nah := SUCHE
	var bord := {}
	var z := Vector2i((p / FACH).floor())
	for x in range(z.x - 1, z.x + 2):
		for y in range(z.y - 1, z.y + 2):
			for ci: Vector2i in borde.get(Vector2i(x, y), []):
				var c: Dictionary = t.curbs[ci.x]
				var a: Vector2 = c["p"][ci.y]
				var e: Vector2 = c["p"][ci.y + 1]
				var q := Geometry2D.get_closest_point_to_segment(p, a, e)
				var d := p.distance_to(q)
				if d < nah and e.distance_squared_to(a) > 0.01:
					nah = d
					bord = {"c": c, "i": ci.y, "a": a, "e": e, "q": q}
	if not bord.is_empty():
		var quer: Vector2 = (bord["e"] - bord["a"]).normalized().orthogonal()
		bord["quer"] = -quer if quer.dot(bord["c"]["n"][bord["i"]]) < 0.0 else quer
	return bord


## Bordsteinstücke je Rasterzelle: [Linie, Stützpunkt]
static func _raster(curbs: Array) -> Dictionary:
	var r := {}
	for c in curbs.size():
		var p: PackedVector2Array = curbs[c]["p"]
		for i in p.size() - 1:
			var a := (p[i].min(p[i + 1]) / FACH).floor()
			var b := (p[i].max(p[i + 1]) / FACH).floor()
			for x in range(int(a.x), int(b.x) + 1):
				for z in range(int(a.y), int(b.y) + 1):
					var k := Vector2i(x, z)
					if not r.has(k):
						r[k] = []
					r[k].append(Vector2i(c, i))
	return r


## Bäume im befestigten Belag, ohne Gehölze. Alles in einer Schleife über flache Felder: Von 16.000 Bäumen einer Kachel stehen
## die meisten im Grünen, und je Baum ein Funktionsaufruf mit Wörterbüchern kostete die halbe Bauzeit
static func _auf_belag(t: Terrain, trees: Array) -> Array:
	var karte := t.mask.get_data()
	var w := t.mask.get_width()
	var f := w / t.world_size
	var ecke := t.center - Vector2.ONE * t.world_size * 0.5
	# Punkte im Abstand von 1,8 m, dieselben wie in tools/baumscheiben.py. Weiter innen tragen ältere Karten noch die Aussparung
	var ring := PackedInt32Array()
	var saum := ceili(1.8 * f) + 1
	for i in 16:
		var o := (Vector2.from_angle(i * TAU / 16.0) * 1.8 * f).round()
		ring.append((int(o.y) * w + int(o.x)) * 4)
	# verkettete Liste je Rasterzelle für die Suche nach Nachbarn
	var zellen := ceili(t.world_size / GRUPPE) + 2
	var kopf := PackedInt32Array()
	kopf.resize(zellen * zellen)
	kopf.fill(-1)
	var weiter := PackedInt32Array()
	weiter.resize(trees.size())
	var orte := PackedVector2Array()
	orte.resize(trees.size())
	var dabei := PackedInt32Array()
	for i in trees.size():
		var b: Array = trees[i]
		var p := Vector2(b[0], b[1]) - ecke
		if b.size() > 7 and b[7]:                  # Standort und Boden von Hand geprüft
			weiter[i] = -1
			orte[i] = p
			continue
		orte[i] = p
		var z := clampi(int(p.y / GRUPPE) + 1, 0, zellen - 1) * zellen + clampi(int(p.x / GRUPPE) + 1, 0, zellen - 1)
		weiter[i] = kopf[z]
		kopf[z] = i
		if p.x < 0.0 or p.y < 0.0 or p.x >= t.world_size or p.y >= t.world_size:
			continue
		# am Kachelrand rückt der Ring nach innen, sonst reichte er über die Karte hinaus
		var x := clampi(int(p.x * f), saum, w - 1 - saum)
		var y := clampi(int(p.y * f), saum, w - 1 - saum)
		var o := (y * w + x) * 4
		if karte[o] > 127:                         # Fahrbahn
			continue
		var fehlt := 0
		for d in ring:
			if karte.decode_u32(o + d) & 0x808080 == 0:     # weder Fahrbahn noch Gehweg noch Pflaster
				fehlt += 1
				if fehlt > FEHLT:
					break
		if fehlt <= FEHLT:
			dabei.append(i)
	var r: Array = []
	for i in dabei:
		var p := orte[i]
		var z := clampi(int(p.y / GRUPPE) + 1, 1, zellen - 2) * zellen + clampi(int(p.x / GRUPPE) + 1, 1, zellen - 2)
		var n := -1                                # der Baum selbst zählt mit
		for dz: int in [-zellen - 1, -zellen, -zellen + 1, -1, 0, 1, zellen - 1, zellen, zellen + 1]:
			var j := kopf[z + dz]
			while j >= 0:
				if p.distance_squared_to(orte[j]) <= GRUPPE * GRUPPE:
					n += 1
				j = weiter[j]
		if n < 2:
			r.append(trees[i])
	return r


static func _scheibe(t: Terrain, borde: Dictionary, b: Array) -> Dictionary:
	var p := Vector2(b[0], b[1])
	var bord := _bord(t, borde, p)
	var zufall := TreeModels.hash01(p.x, p.y)
	# quer = weg von der Fahrbahn, laengs = in Richtung der Baumreihe
	var quer := Vector2(0.0, 1.0)
	var weg := INF
	var tief := INF
	if bord.is_empty():
		quer = _richtung(t, borde, p, Vector2i((p / FACH).floor()))
	else:
		quer = bord["quer"]
		weg = (p - bord["q"]).dot(quer)
		if weg < 0.1:                              # steht vor dem Bordstein: Kartenversatz, eine Scheibe läge auf der Fahrbahn
			return {}
		if bord["c"]["isl"][bord["i"]]:
			tief = float(bord["c"]["d"][bord["i"]])
			if tief < weg + 0.1:                   # An Inselspitzen ist die Tiefe eines Stücks kleiner als der Abstand des Baums: gilt hier nicht
				tief = INF
	var laengs := Vector2(quer.y, -quer.x)
	# Maße und Füllung je Straßenabschnitt
	var ort := (p / 90.0).floor()
	var strasse := TreeModels.hash01(ort.x * 3.7 + roundf(laengs.angle() * 4.0) * 0.31, ort.y * 5.1)
	var dick := clampf(0.017 * float(b[3]) + 0.05, 0.10, 0.48)
	var breit := maxf(lerpf(1.5, 2.0, strasse), 2.0 * dick + 0.8)
	var lang := maxf(lerpf(1.5, 3.0, fposmod(strasse * 7.3, 1.0)), 2.0 * dick + 0.9)
	var stadt := false
	for k: Array in INNENSTADT:
		stadt = stadt or p.distance_to(k[0]) < k[1]
	var w := fposmod(strasse * 13.1 + zufall * 0.25, 1.0)
	var art := ERDE if w < 0.6 else BEWUCHS
	if stadt:
		art = ROST if fposmod(strasse * 3.3, 1.0) < 0.5 else ERDE
	if art == ROST:                            # Gusseiserne Roste sind quadratisch und liegen mittig um den Stamm
		breit = 1.6 if dick < 0.28 else 1.9
		lang = breit
	var von := weg - breit * 0.5
	var bis := weg + breit * 0.5
	if weg != INF:
		if von < BORD + 0.35:                     # ein schmaler Streifen Platten dazwischen wird nicht gepflastert
			von = BORD
			bis = maxf(von + breit, weg + dick + 0.35)
			if art == ROST and absf((von + bis) * 0.5 - weg) > 0.25:
				art = ERDE
		bis = minf(bis, tief - BORD)
		if bis - weg < dick or bis - von < 0.6:
			return {}
	else:
		von = -breit * 0.5
		bis = breit * 0.5
		weg = 0.0
	return {"mitte": p + quer * ((von + bis) * 0.5 - weg), "laengs": laengs, "quer": quer, "lang": lang, "breit": bis - von, "art": art,
		"zufall": zufall, "stamm": Vector2(0.0, weg - (von + bis) * 0.5), "dick": dick, "bord": bord, "baum": p}


## Ohne Bordstein in der Nähe (Plätze, zweite Baumreihe) zählt nur die Richtung des nächsten in größerem Umkreis
static func _richtung(t: Terrain, borde: Dictionary, p: Vector2, z: Vector2i) -> Vector2:
	var nah := INF
	var quer := Vector2(0.0, 1.0)
	for r in range(2, WEITER + 1):
		for x in range(z.x - r, z.x + r + 1):
			for y in range(z.y - r, z.y + r + 1):
				if maxi(absi(x - z.x), absi(y - z.y)) != r:
					continue
				for ci: Vector2i in borde.get(Vector2i(x, y), []):
					var a: Vector2 = t.curbs[ci.x]["p"][ci.y]
					var e: Vector2 = t.curbs[ci.x]["p"][ci.y + 1]
					var d := p.distance_squared_to((a + e) * 0.5)
					if d < nah and a.distance_squared_to(e) > 0.01:
						nah = d
						quer = (e - a).normalized().orthogonal()
		if nah < INF:
			break
	return quer


## Nachbarn in der Reihe kürzen, bis sie nebeneinander passen; stehen zwei Bäume im selben Feld, bekommt nur der erste eine Scheibe
static func _platz(s: Dictionary, scheiben: Array, belegt: Dictionary) -> bool:
	var p: Vector2 = s["baum"]
	var k := Vector2i((p / 4.0).floor())
	for x in range(k.x - 1, k.x + 2):
		for y in range(k.y - 1, k.y + 2):
			for i: int in belegt.get(Vector2i(x, y), []):
				var o: Dictionary = scheiben[i]
				var d: Vector2 = s["mitte"] - o["mitte"]
				var u := absf(d.dot(o["laengs"]))
				var v := absf(d.dot(o["quer"]))
				if v > (float(s["breit"]) + float(o["breit"])) * 0.5 or u > (float(s["lang"]) + float(o["lang"])) * 0.5:
					continue
				var passt := u - 0.3
				if passt < 1.2:
					return false
				s["lang"] = minf(s["lang"], passt)
				o["lang"] = minf(o["lang"], passt)
	if not belegt.has(k):
		belegt[k] = []
	belegt[k].append(scheiben.size())
	return true


## Sichtbare Höhe: auf dem Gehwegstreifen nach derselben Formel wie sein Netz (roads.gd _curb_section), sonst das Gelände
static func _hoehe(t: Terrain, s: Dictionary, p: Vector2) -> float:
	var b: Dictionary = s["bord"]
	if not b.is_empty():
		var c: Dictionary = b["c"]
		var i: int = b["i"]
		var a: Vector2 = b["a"]
		var r: Vector2 = b["e"] - a
		var f := clampf((p - a).dot(r) / r.length_squared(), 0.0, 1.0)
		var o := (p - a - r * f).dot(s["quer"])
		var d := lerpf(c["d"][i], c["d"][i + 1], f)
		if o >= 0.0 and o < d:
			var oben := lerpf(c["y"][i] + c["h"][i], c["y"][i + 1] + c["h"][i + 1], f)
			if c["isl"][i]:
				return oben
			return maxf(Terrain.apron_y(oben, lerpf(c["e"][i], c["e"][i + 1], f), o / maxf(d, 0.2)), t.ground_at(p.x, p.y) + 0.012)
	return t.height_at(p.x, p.y)


## Ausgleichsebene durch die vier Ecken; die Höhe folgt der höchsten Abweichung, damit kein Belag durch die Fläche kommt
static func _lage(t: Terrain, s: Dictionary) -> Transform3D:
	var m: Vector2 = s["mitte"]
	var l: Vector2 = s["laengs"] * float(s["lang"])
	var q: Vector2 = s["quer"] * float(s["breit"])
	var h: Array = []
	for e: Vector2 in [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(-0.5, 0.5), Vector2(0.5, 0.5)]:
		h.append(_hoehe(t, s, m + l * e.x + q * e.y))
	var hl: float = (h[1] + h[3] - h[0] - h[2]) * 0.5
	var hq: float = (h[2] + h[3] - h[0] - h[1]) * 0.5
	var y: float = (h[0] + h[1] + h[2] + h[3]) * 0.25
	var rest := maxf(absf(h[0] - (y - hl * 0.5 - hq * 0.5)), _hoehe(t, s, m) - y)
	return Transform3D(Basis(Vector3(l.x, hl, l.y), Vector3.UP, Vector3(q.x, hq, q.y)), Vector3(m.x, y + minf(rest, 0.10), m.y))


## Büschel und Kräuter. Sie stehen am Rand und um den Stamm, wo niemand hintritt
static func _kraut(kraut: Array, s: Dictionary, x: Transform3D) -> void:
	if s["art"] == ROST:
		return
	var flaeche := float(s["lang"]) * float(s["breit"])
	var n := int(flaeche * (1.1 if s["art"] == ERDE else 3.6) * lerpf(0.5, 1.5, s["zufall"]))
	for i in n:
		var r := fposmod(float(s["zufall"]) * 91.7 + i * 0.618, 1.0)
		var r2 := fposmod(r * 17.3 + i * 0.377, 1.0)
		var o := Vector2(r - 0.5, r2 - 0.5)
		if s["art"] == ERDE:                       # nach außen gedrängt
			o = Vector2(signf(o.x), signf(o.y)) * Vector2(sqrt(absf(o.x) * 2.0), sqrt(absf(o.y) * 2.0)) * 0.5
		o *= Vector2(1.0 - 0.45 / float(s["lang"]), 1.0 - 0.45 / float(s["breit"]))
		var sorte := 0 if r2 < 0.45 else (1 if r2 < 0.70 else (2 if r2 < 0.88 else 3))
		var gross: Vector2 = KRAUT[sorte][1] * lerpf(0.6, 1.15, fposmod(r * 7.9, 1.0))
		kraut[0].append(Transform3D(Basis(Vector3.UP, r2 * TAU).scaled(Vector3(gross.x, gross.y, gross.x)), x * Vector3(o.x, 0.02, o.y)))
		kraut[1].append(Color(KRAUT[sorte][0], r, 0.0, SICHT_KRAUT))


## Einheitsrechteck mit Einfassung. UV2.x = Abstand vom Rand in Rahmenbreiten, UV2.y: 0 = Fuß außen, 1 = Rahmen, 2 = Füllung.
## Rahmenbreite und Höhen in Metern setzt der Shader, sie hängen von Belag und Füllung ab
static func _form() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ringe := [[0.0, 0.0], [0.0, 1.0], [1.0, 1.0], [1.0, 2.0]]
	var ecken := [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(0.5, 0.5), Vector2(-0.5, 0.5)]
	var punkt := func(e: Vector2, r: Array) -> void:
		st.set_normal(Vector3.UP)
		st.set_uv2(Vector2(r[0], r[1]))
		st.add_vertex(Vector3(e.x, 0.0, e.y))
	for i in 4:
		var a: Vector2 = ecken[i]
		var b: Vector2 = ecken[(i + 1) % 4]
		for k in 3:
			for v: Array in [[a, ringe[k]], [b, ringe[k]], [b, ringe[k + 1]], [a, ringe[k]], [b, ringe[k + 1]], [a, ringe[k + 1]]]:
				punkt.call(v[0], v[1])
	for i: int in [0, 1, 2, 0, 2, 3]:
		punkt.call(ecken[i], ringe[3])
	var netz := st.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)
	netz.custom_aabb = AABB(Vector3(-0.5, -0.1, -0.5), Vector3(1.0, 0.25, 1.0))
	return netz
