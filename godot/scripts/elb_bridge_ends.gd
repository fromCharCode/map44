extends RefCounted
## Deckenden der Elbbrücken: Gelände, Kollision und Bordsteine schließen dort in Höhe und Neigung an das Deck an.
##
## Der Datenbau senkt das Gelände unter jedem Deck um rund 12 cm, bis zu drei Meter über das Deckende hinaus. Das gezeichnete
## Netz mittelt zusätzlich über einen Meter. Quer über Fahrbahn und Gehweg stand deshalb an jeder Brücke eine Kante von 4 bis
## 20 cm. level() lässt den Boden vom Deckende in einem Bogen auf seine alte Höhe auslaufen (Aufruf in Terrain._level_steps,
## also vor Mauern und Bordsteinen). borde() führt danach die Bordlinien der Karte genau auf die Borde des Decks (Aufruf vor
## Terrain._level_curbs, das Gelände und Kollision unter den Linien ausrichtet). Kante, Höhe, Neigung und Borde der Decks stehen
## in enden.json (tools/blender/bruecken/enden.py).

const FILE := "res://assets/models/bruecken/enden.json"
const MORE := ["res://assets/bruecken/carola.json", "res://assets/models/loebtau/weisseritz/enden.json"]       # weitere Dateien gleichen Aufbaus, enden.py schreibt nur FILE
const RUN := 6.0               # kürzester Auslauf vor dem Deck
const RUN_MAX := 14.0          # längster Auslauf (Gehwege mit großem Höhenunterschied)
const CLEAR := 0.015           # so tief liegt er dort unter dem Belag
const REACH := 9.0             # so weit reicht der Übergang neben dem Deckende höchstens
const AUF := 2.2               # neben dem Deckende wird höchstens so viel aufgefüllt, tiefere Stellen gehören zur Böschung oder vor eine Mauer
const UNTEN := 1.2             # ab diesem Höhenunterschied gehört ein Weg neben dem Deckende zur unteren Straße und bleibt, wie er ist
const EBEN := 0.35              # Höhenunterschied zum Nachbarfeld, bis zu dem eine befestigte Fläche als Weg gilt
const NEBEN := 1.45             # so weit neben und hinter der Ecke des Decks (je Rasterachse) steht der Boden auf Deckhöhe: Das Netz mittelt sonst den Rand des Gehwegs weg
const SANFT := 0.28            # je Meter nimmt die Änderung neben dem Deckende so viel ab
const DEEP := 11.0             # so weit unter dem Deck wird ausgeglichen (Einschnitte im Deck)
const STEP := 0.5              # Abstand der Stationen in enden.json
const LIFT := 2.0              # tiefere Stellen unter dem Deck gehören zur Böschung und bleiben, außer unmittelbar an der Kante
const CUT := 0.6               # ebenso höhere (Feld "ab" in enden.json erlaubt mehr)
const INNEN := 15.0            # so weit hinter der Deckkante entfallen Bordlinien der Karte
const FANG := 3.0              # so weit seitlich darf eine Bordlinie neben dem Bord des Decks ankommen
const ZIEH := 3.0              # auf dieser Länge wird sie auf ihn geführt, bei großem Versatz auf bis zu 7 m
const BREIT := 12.0             # auf dieser Länge geht die Breite des Gehwegs in die des Decks über
const UNTER := 0.04            # so weit greifen Bord und Gehwegstreifen unter das Deck, sonst bliebe ein Schlitz
const FLACH := 0.012           # Anschlag am freien Ende eines Bords
const KURZ := 1.5               # so kurz darf der flache Auslauf eines Bords werden, wenn dort laut Karte Fahrbahn liegt
const RAND := 1.7              # so weit hinter der Deckkante steht der Boden immer auf Deckhöhe: Netz und Kollision mitteln über einen Meter
const PLATTE := 1.5             # Breite der Randplatte über einer Flügelmauer (Bauskript, Fluegel)
const EINZUG := 0.35           # so nah am Rand bleibt der Boden neben einer Flügelmauer, wie er ist: Das Netz griffe sonst über die Mauer
const SENK := 2.0              # auf den letzten Metern der Flügelmauer läuft der Gehweg auf den Boden aus
const LAGER := 2.5              # so weit hinter der Deckkante enden Gehwegstreifen tiefer liegender Straßen: Terrain._level_curbs senkt
                                # den Boden bis 80 cm über ihr Ende hinaus
const KEYS := ["p", "n", "y", "h", "d", "isl"]

## Deckenden aus enden.json: aus ohne Umgebungsvariable MAP44_PROBE, bis die Messung mit den neuen Modellen bestanden ist
static var an := OS.has_environment("MAP44_PROBE")
## Boden, der hinter der Kante über das Deck ragt, abtragen: ebenso
static var deckel := OS.has_environment("MAP44_PROBE")


static func kennung() -> String:
	## für Zwischenspeicher des Straßenraums: ändert sich mit den Deckenden und den Schaltern. Skripte zählt street_cache.gd (CODE_FREMD)
	var s := "%s %s;" % [an, deckel]
	for f: String in [FILE] + MORE:
		s += FileAccess.get_md5(f) + ";"
	return s + BridgeEnds.kennung()         # bruecken: Deckenden der Stadtbrücken, Bahndamm, Böschungen, Bäche


static func _list(t: Terrain) -> Array:
	var out: Array = []
	for f: String in ([FILE] if an else []) + MORE:
		if FileAccess.file_exists(f):
			var all = JSON.parse_string(FileAccess.get_file_as_string(f))
			if all is Dictionary:
				out.append_array((all as Dictionary).get(Tile.key_at(t.center.x, t.center.y), []))
	return out


static func level(t: Terrain, col: PackedFloat32Array) -> void:
	for e: Dictionary in _list(t):
		_end(t, col, e)


static func _end(t: Terrain, col: PackedFloat32Array, e: Dictionary) -> void:
	var o := Vector2(e["x"], e["z"])
	var n := Vector2(e["nx"], e["nz"])
	var q := Vector2(-n.y, n.x)
	var st: Array = e["st"]                    # je Station: Lage quer, Kante, Höhe, Neigung nach außen, Gehweg, Tiefe unter dem Deck
	var cut := float(e.get("ab", CUT))
	var rand := float(e.get("rand", RAND))
	var unten := float(e.get("unten", UNTEN))
	var wand: Array = e.get("w", [0.0, 0.0])   # Länge der Flügelmauern links und rechts vor der Deckkante, 0 = Böschung
	var vor: Array = e.get("vor", [])          # Widerlagerwand: Abstand hinter der Deckkante, Tiefe des Bodens davor
	var run := PackedFloat32Array()
	for s: Array in st:
		var p := o + q * float(s[0]) + n * (float(s[1]) + RUN + 1.0)
		run.append(clampf(RUN + 25.0 * (absf(t.ground_at(p.x, p.y) - float(s[2])) - 0.15), RUN, RUN_MAX))
	var ends: Array = []                       # je Station: Lage quer, Kante, Höhe, Neigung, Auslauf, Höhe und Neigung an dessen Ende, Tiefe
	var bb := Rect2(o, Vector2.ZERO)
	for i in st.size():
		var r := 0.0
		var c := 0
		for k in range(maxi(i - 3, 0), mini(i + 4, st.size())):
			r += run[k]
			c += 1
		r /= c
		var p := o + q * float(st[i][0]) + n * (float(st[i][1]) + r)
		var b := p + n * 2.0
		var y := t.ground_at(p.x, p.y)
		ends.append(PackedFloat32Array([st[i][0], st[i][1], st[i][2], clampf(st[i][3], -0.08, 0.08), r, y, clampf((t.ground_at(b.x, b.y) - y) * 0.5, -0.08, 0.08), st[i][5]]))
		bb = bb.expand(p).expand(o + q * float(st[i][0]) + n * (float(st[i][1]) - DEEP))
	bb = bb.grow(REACH)
	for b: Array in e.get("b", []):
		if float(wand[1 if float(b[1]) > 0.0 else 0]) > 0.0:
			# Gehweg vor einer Flügelmauer: so weit sein Streifen reicht, fällt er nicht unter die Fahrbahn ab. Dahinter nimmt die
			# Anhebung mit SANFT je Meter ab
			var fahr := _station(ends, float(b[0]) - float(b[1]) * 0.7)
			var rand_y := _station(ends, float(b[0]) + float(b[1]) * (float(b[4]) + 0.3)).x
			for s: PackedFloat32Array in ends:
				var ab_bord := (s[0] - float(b[0])) * float(b[1])
				if ab_bord > float(b[4]) + 0.3:
					s[5] += maxf(fahr.x - rand_y - SANFT * (ab_bord - float(b[4]) - 0.3), 0.0)
				elif ab_bord > 0.0 and s[5] < fahr.x:
					s[5] = fahr.x
					s[6] = fahr.y
	var half := t.world_size * 0.5
	var ox := t.center.x - half
	var oz := t.center.y - half
	for g: Array in [[t.heights, t.grid_w, 0.5], [col, t.grid_w + 1, 0.0]]:
		var h: PackedFloat32Array = g[0]
		var w: int = g[1]
		if h.size() != w * w:
			continue
		var x0 := maxi(int(bb.position.x - ox), 1)
		var z0 := maxi(int(bb.position.y - oz), 1)
		var nx := mini(int(bb.end.x - ox) + 1, w - 1) - x0
		var nz := mini(int(bb.end.y - oz) + 1, w - 1) - z0
		if nx < 2 or nz < 2:
			continue
		# Am Deckende steht die Höhe fest. Daneben klingt die Änderung mit SANFT je Meter ab, vor tiefer liegenden Wegen endet sie:
		# So entsteht im Gelände keine Kante, die vorher nicht da war
		var soll := PackedFloat32Array()       # Höhe des Deckendes an der nächsten Stelle
		var fest := PackedFloat32Array()       # festgelegte Änderung, INF = frei
		var auf := PackedFloat32Array()
		var ab := PackedFloat32Array()
		var fuss := PackedFloat32Array()       # Abstand zum nächsten tiefer liegenden Weg, mal -SANFT
		for f: PackedFloat32Array in [soll, fest, auf, ab, fuss]:
			f.resize(nx * nz)
		fuss.fill(-100.0)
		for z in nz:
			for x in nx:
				var i := z * nx + x
				var p := Vector2(ox + x0 + x + float(g[2]), oz + z0 + z + float(g[2])) - o
				var j := (z0 + z) * w + x0 + x
				var was := h[j]
				var l := p.dot(q)
				var c := _target(ends, e["r"], l, p.dot(n))
				var y := c[0]
				var u := c[2]
				soll[i] = y
				var links := l - float(e["r"][0])      # Abstand vom Rand nach innen
				var rechts := float(e["r"][1]) - l
				if not vor.is_empty() and u < -rand and u > -DEEP - 3.0 and minf(links, rechts) > -REACH:
					# vor der Widerlagerwand steht der Boden frei, er wird nur abgetragen und nach außen flach an das Gelände geführt
					fest[i] = minf(y - float(vor[1]) - 0.35 * maxf(-u - float(vor[0]), 0.0) + 0.6 * maxf(-minf(links, rechts), 0.0) - was, 0.0)
					continue
				var mauer := float(wand[0 if links < rechts else 1])
				if mauer > 0.0 and u < mauer and u > -DEEP and minf(links, rechts) < PLATTE + 0.5:
					# Flügelmauer: außen bleibt der Boden an ihrem Fuß liegen, innen trägt die Randplatte des Modells
					if minf(links, rechts) < EINZUG:
						fest[i] = 0.0
						fuss[i] = 0.0
						continue
					var fahr := y
					for b: Array in e.get("b", []):
						if (float(b[1]) > 0.0) == (rechts < links):
							fahr = _target(ends, e["r"], float(b[0]) - float(b[1]) * 0.7, p.dot(n))[0] + 0.04
					y = lerpf(minf(y - 0.05, fahr), y, smoothstep(mauer - SENK, mauer, u))
				if c[1] > 0.0 and u < c[3]:
					fest[i] = INF
					var eck := q * (l - clampf(l, float(e["r"][0]), float(e["r"][1]))) + n * minf(u, 0.0)
					# Straße oder Weg am Fuß der Böschung; auf der Böschung selbst greift die Karte nur etwas über den Straßenrand hinaus
					if was < y - unten and maxf(maxf(absf(h[j - 1] - was), absf(h[j + 1] - was)), maxf(absf(h[j - w] - was), absf(h[j + w] - was))) < EBEN and _paved(t, p + o):
						fest[i] = 0.0
						fuss[i] = 0.0
					elif mauer <= 0.0 and maxf(absf(eck.x), absf(eck.y)) < NEBEN and cut <= CUT and was - y <= cut:
						fest[i] = (y - was) * (1.0 - smoothstep(0.3, 0.8, u / c[3]))
						auf[i] = clampf(fest[i], 0.0, AUF)
						ab[i] = maxf(-fest[i], 0.0)
				elif u < c[3] and u >= -DEEP and was - y <= cut and not (u < -rand and y - was > LIFT) and not (u < -c[4] and was < y):
					fest[i] = y - was
					if u >= -rand:
						auf[i] = clampf(y - was, 0.0, AUF) if cut <= CUT else 0.0        # auf der Mole wird nur abgetragen
						ab[i] = maxf(was - y, 0.0)
		# Zellen, deren Boden hinter der Kante über das Deck ragte
		for d: Array in e.get("deckel", []) if deckel else []:
			for k in 1 if w == t.grid_w else 4:            # eine Zelle des Rasters berührt vier Punkte der Kollision
				var x := int(d[0]) + k % 2 - x0
				var z := int(d[1]) + k / 2 - z0
				if x < 0 or z < 0 or x >= nx or z >= nz:
					continue
				var i := z * nx + x
				var neu := float(d[2]) - h[(z0 + z) * w + x0 + x]
				if neu < (fest[i] if fest[i] < INF else 0.0):
					fest[i] = neu
					ab[i] = maxf(-neu, 0.0)
		_spread(auf, nx, nz)
		_spread(ab, nx, nz)
		_spread(fuss, nx, nz)
		for i in nx * nz:
			var j := (z0 + i / nx) * w + x0 + i % nx
			if fest[i] < INF:
				h[j] += fest[i]
			else:
				h[j] += clampf(minf(auf[i], -fuss[i]), 0.0, maxf(soll[i] - h[j], 0.0)) - clampf(ab[i], 0.0, maxf(h[j] - soll[i], 0.0))


static func _spread(f: PackedFloat32Array, nx: int, nz: int) -> void:
	## Werte in die Umgebung tragen, je Meter um SANFT kleiner (zwei Durchgänge über das Raster)
	for z in nz:
		for x in nx:
			var i := z * nx + x
			if x > 0:
				f[i] = maxf(f[i], f[i - 1] - SANFT)
			if z > 0:
				f[i] = maxf(f[i], f[i - nx] - SANFT)
				if x > 0:
					f[i] = maxf(f[i], f[i - nx - 1] - 1.414 * SANFT)
				if x < nx - 1:
					f[i] = maxf(f[i], f[i - nx + 1] - 1.414 * SANFT)
	for i in range(nx * nz - 1, -1, -1):
		var x := i % nx
		if x < nx - 1:
			f[i] = maxf(f[i], f[i + 1] - SANFT)
		if i + nx < nx * nz:
			f[i] = maxf(f[i], f[i + nx] - SANFT)
			if x > 0:
				f[i] = maxf(f[i], f[i + nx - 1] - 1.414 * SANFT)
			if x < nx - 1:
				f[i] = maxf(f[i], f[i + nx + 1] - 1.414 * SANFT)


static func _paved(t: Terrain, p: Vector2) -> bool:
	var f := t._s0.get_width() / t.world_size
	var m := t._s0.get_pixel(clampi(int((p.x - t.center.x + t.world_size * 0.5) * f), 0, t._s0.get_width() - 1),
		clampi(int((p.y - t.center.y + t.world_size * 0.5) * f), 0, t._s0.get_height() - 1))
	return m.r + m.g + m.b > 0.5


static func _station(ends: Array, l: float) -> Vector2:
	## Höhe und Neigung am Ende des Auslaufs an der Stelle l quer
	var f := clampf((l - float(ends[0][0])) / STEP, 0.0, ends.size() - 1.0)
	var a: PackedFloat32Array = ends[int(f)]
	var b: PackedFloat32Array = ends[mini(int(f) + 1, ends.size() - 1)]
	return Vector2(lerpf(a[5], b[5], f - int(f)), lerpf(a[6], b[6], f - int(f)))


static func _target(ends: Array, saum: Array, l: float, v: float) -> PackedFloat32Array:
	## Sollhöhe an der Stelle l quer, v nach außen: [Höhe, Abstand seitlich neben dem Deck, Abstand vor der Kante, Auslauf, Tiefe]
	var first: PackedFloat32Array = ends[0]
	var f := clampf((l - first[0]) / STEP, 0.0, ends.size() - 1.001) if ends.size() > 1 else 0.0
	var a: PackedFloat32Array = ends[int(f)]
	var b: PackedFloat32Array = ends[mini(int(f) + 1, ends.size() - 1)]
	var k := f - int(f)
	var u := v - lerpf(a[1], b[1], k)
	var y0 := lerpf(a[2], b[2], k)
	var s0 := lerpf(a[3], b[3], k)
	var r := lerpf(a[4], b[4], k)
	var y := y0 + s0 * u - CLEAR * minf(-u, 1.0)
	if u >= 0.0:
		# kubischer Bogen: am Deck dessen Höhe und Neigung, am Ende die des Geländes
		var x := minf(u / r, 1.0)
		var x2 := x * x
		var x3 := x2 * x
		y = (2.0 * x3 - 3.0 * x2 + 1.0) * y0 + (x3 - 2.0 * x2 + x) * r * s0 + (3.0 * x2 - 2.0 * x3) * lerpf(a[5], b[5], k) + (x3 - x2) * r * lerpf(a[6], b[6], k)
	return PackedFloat32Array([y, maxf(maxf(float(saum[0]) - l, l - float(saum[1])), 0.0), u, r, lerpf(a[7], b[7], k)])


# --- Bordsteine ------------------------------------------------------------------------------------------

static func borde(t: Terrain) -> void:
	## Auf dem Deck hat das Modell eigene Borde: Linien der Karte enden an der Deckkante. Kommt eine neben einem Bord des Decks
	## an, wird sie auf den letzten Metern genau auf ihn geführt (Lage, Anschlag, Breite des Gehwegs). Kommt keine an, läuft der
	## Bord des Decks auf drei Metern flach aus. Linien, zu denen das Deck keinen Bord hat, senken sich davor ab.
	var gemalt := false
	for e: Dictionary in _list(t):
		var neu: Array = []
		var frei: Array = []                   # an der Deckkante gekappte Enden: [Linie, 1 = Ende, 0 = Anfang]
		for c: Dictionary in t.curbs:
			_trim(c, e, neu, frei)
		t.curbs = neu
		_clip_depth(t.curbs, e)
		var fertig: Array = []                 # schon mit einem Bord des Decks verbundene Linien
		for b: Array in e.get("b", []):
			gemalt = _join(t, e, b, frei, fertig) or gemalt
		for w: Array in frei:
			_taper(w[0], int(w[1]))
			_sink(w[0], int(w[1]), e)
		t.curbs = t.curbs.filter(func(c: Dictionary) -> bool: return (c["p"] as PackedVector2Array).size() > 1)
	if gemalt and t.mask.has_mipmaps():
		t.mask.generate_mipmaps()


static func _edge(st: Array, l: float) -> Vector2:
	## Kante und Höhe des Decks an der Stelle l quer
	var f := clampf((l - float(st[0][0])) / STEP, 0.0, st.size() - 1.0)
	var a: Array = st[int(f)]
	var b: Array = st[mini(int(f) + 1, st.size() - 1)]
	return Vector2(lerpf(a[1], b[1], f - int(f)), lerpf(a[2], b[2], f - int(f)))


static func _lu(e: Dictionary, p: Vector2) -> Vector2:
	## Lage quer und Abstand zur Deckkante (positiv = vor dem Deck)
	var n := Vector2(e["nx"], e["nz"])
	var w := p - Vector2(e["x"], e["z"])
	var l := w.dot(Vector2(-n.y, n.x))
	return Vector2(l, w.dot(n) - _edge(e["st"], l).x)


static func _at(e: Dictionary, l: float, u: float) -> Vector2:
	## Umkehrung von _lu
	var n := Vector2(e["nx"], e["nz"])
	return Vector2(e["x"], e["z"]) + Vector2(-n.y, n.x) * l + n * (u + _edge(e["st"], l).x)


static func _empty() -> Dictionary:
	return {"p": PackedVector2Array(), "n": PackedVector2Array(), "y": PackedFloat32Array(), "h": PackedFloat32Array(),
		"d": PackedFloat32Array(), "isl": PackedByteArray(), "closed": false}


static func _add(c: Dictionary, p: Vector2, n: Vector2, y: float, h: float, d: float, isl: int) -> void:
	c["p"].append(p)
	c["n"].append(n)
	c["y"].append(y)
	c["h"].append(h)
	c["d"].append(d)
	c["isl"].append(isl)


static func _between(c: Dictionary, from: Dictionary, i: int, k: int, f: float) -> void:
	## Punkt zwischen den Punkten i und k der Linie from an c anhängen
	_add(c, from["p"][i].lerp(from["p"][k], f), (from["n"][i] as Vector2).lerp(from["n"][k], f).normalized(), lerpf(from["y"][i], from["y"][k], f),
		lerpf(from["h"][i], from["h"][k], f), lerpf(from["d"][i], from["d"][k], f), int(from["isl"][i if f < 0.5 else k]))


static func _trim(c: Dictionary, e: Dictionary, out: Array, frei: Array) -> void:
	## Linie c ohne die Stücke auf dem Deck
	var st: Array = e["st"]
	var l0 := float(st[0][0]) - 0.3
	var l1 := float(st[st.size() - 1][0]) + 0.3
	var o := Vector2(e["x"], e["z"])
	var far := maxf(-l0, l1) + INNEN + 8.0
	var p: PackedVector2Array = c["p"]
	var on := PackedByteArray()                # je Punkt: 1 = auf dem Deck
	var us := PackedFloat32Array()
	on.resize(p.size())
	us.resize(p.size())
	for i in p.size():
		if absf(p[i].x - o.x) > far or absf(p[i].y - o.y) > far:
			us[i] = far
			continue
		var q := _lu(e, p[i])
		us[i] = q.y
		if q.y < 0.0 and q.y > -INNEN and q.x > l0 and q.x < l1 and absf(float(c["y"][i]) - _edge(st, q.x).y) < 0.8:
			on[i] = 1
	if on.count(1) == 0:
		out.append(c)
		return
	var part := _empty()
	for i in p.size():
		if i > 0 and on[i] != on[i - 1]:
			var f := clampf(us[i - 1] / (us[i - 1] - us[i]), 0.0, 1.0) if us[i - 1] * us[i] < 0.0 else 0.5
			_between(part, c, i - 1, i, f)
			if on[i] == 1:
				frei.append([part, 1])
				out.append(part)
				part = _empty()
			else:
				frei.append([part, 0])
		if on[i] == 0:
			_between(part, c, i, i, 0.0)
	if not (part["p"] as PackedVector2Array).is_empty():
		out.append(part)


static func _clip_depth(curbs: Array, e: Dictionary) -> void:
	## Gehwegstreifen anderer Straßen, die quer vor dem Deck liegen, enden an der Deckkante statt auf dem Deck. Streifen von Straßen
	## unter dem Deckende enden vor dem Widerlager: Terrain._level_curbs senkt den Boden unter ihnen auf die untere Straße
	var st: Array = e["st"]
	var l0 := float(st[0][0]) - 0.3
	var l1 := float(st[st.size() - 1][0]) + 0.3
	var o := Vector2(e["x"], e["z"])
	var far := maxf(-l0, l1) + 12.0
	for c: Dictionary in curbs:
		var p: PackedVector2Array = c["p"]
		for i in p.size():
			if absf(p[i].x - o.x) > far or absf(p[i].y - o.y) > far:
				continue
			var a := _lu(e, p[i])
			var d: float = c["d"][i]
			var b := _lu(e, p[i] + (c["n"][i] as Vector2) * d)
			if float(c["y"][i]) < _edge(st, b.x).y - 0.8:
				if a.y > -8.0 and b.y > a.y and b.y > -LAGER and b.x > l0 and b.x < l1:
					c["d"][i] = maxf(d * (-LAGER - a.y) / (b.y - a.y), 0.2)
					c["isl"][i] = 0
				continue
			if a.y < 0.0 or b.y > -0.15 or b.x < l0 or b.x > l1 or absf(float(c["y"][i]) - _edge(st, b.x).y) > 0.8:
				continue
			c["d"][i] = maxf(d * a.y / (a.y - b.y), 0.2)
			c["isl"][i] = 0


static func _join(t: Terrain, e: Dictionary, b: Array, frei: Array, fertig: Array) -> bool:
	## Bord des Decks b = [Lage quer, Seite des Gehwegs, Höhe der Fahrbahn, Höhe des Gehwegs, Breite, Insel] mit der Karte verbinden.
	## Die Fahrbahn liegt rechts der Laufrichtung: Bei Seite +1 läuft die Linie auf das Deck zu, bei -1 davon weg. Rückgabe: Bodenmaske geändert
	var bl := float(b[0])
	var s := float(b[1])
	var n := Vector2(e["nx"], e["nz"])
	var q := Vector2(-n.y, n.x) * s            # zum Gehweg hin
	var best := {}
	var bi := -1
	var bu := 9.0
	for c: Dictionary in t.curbs:
		if fertig.any(func(x: Dictionary) -> bool: return is_same(x, c)):
			continue
		var p: PackedVector2Array = c["p"]
		var way := 0.0
		var i := p.size() - 1 if s > 0.0 else 0
		while i >= 0 and i < p.size() and way < 3.0:
			var lu := _lu(e, p[i])
			if lu.y > 8.0 or lu.y < -1.0 or absf(lu.x - bl) > 8.0:
				break
			if absf(lu.x - bl) < FANG and lu.y > -0.3 and (c["n"][i] as Vector2).dot(q) > 0.5 and absf(float(c["y"][i]) - float(b[2])) < 0.6:
				var fern := maxf(lu.y, 0.0) + absf(lu.x - bl)
				if fern < bu and lu.y < 7.0 and not (lu.y > 0.5 and (_road(t, e, bl + s, lu.y * 0.5) or _road(t, e, bl + s, 0.5))):
					bu = fern
					bi = i
					best = c
				break
			var k := i - int(s)
			if k >= 0 and k < p.size():
				way += p[i].distance_to(p[k])
			i = k
	var hb := float(b[3]) - float(b[2])
	var isl := int(b[5])
	# längs der Deckkante, und zwar so, dass der Streifen auf ganzer Breite an sie heranreicht
	var steil := INF
	for k in range(1, 7):
		var o := float(b[4]) * k / 6.0
		steil = minf(steil, (_edge(e["st"], bl + s * o).x - _edge(e["st"], bl).x) / o)
	var ne := (q + n * steil).normalized()
	var neu := _empty()                        # neue Punkte, von der Karte zum Deck
	if bi < 0:
		# keine Linie der Karte: der Bord läuft flach aus, vor einer Fahrbahn kürzer
		var lang := 0.0
		while lang < ZIEH:
			if _road(t, e, bl + s, lang + 0.5):
				break
			lang += 0.5
		lang = maxf(lang, KURZ)
		for k in 4:
			var u := lang * (1.0 - k / 3.0) if k < 3 else -UNTER
			_deck_point(neu, t, e, b, u, bl, q.lerp(ne, k / 3.0).normalized(), lerpf(FLACH, hb, k / 3.0), float(b[4]), isl)
		var bunt := _paint(t, e, neu, s, 0.0, 3.5)
		if s < 0.0:
			_turn(neu)
		t.curbs.append(neu)
		fertig.append(neu)
		return bunt
	for w: Array in frei:
		if is_same(w[0], best) and int(w[1]) == (1 if s > 0.0 else 0):
			frei.erase(w)
			break
	fertig.append(best)
	# bis zieh Meter vor das Deck zurück, solange die Linie gerade darauf zuläuft
	var p: PackedVector2Array = best["p"]
	var zieh := clampf(2.5 * absf(_lu(e, p[bi]).x - bl), ZIEH, 7.0)
	var end := bi == (p.size() - 1 if s > 0.0 else 0)
	var i := bi
	while _lu(e, p[i]).y < zieh:
		var k := i - int(s)
		if k < 0 or k >= p.size() or (best["n"][k] as Vector2).dot(q) < 0.5 or absf(_lu(e, p[k]).x - bl) > 4.5:
			break
		i = k
	var a := _lu(e, p[i])
	var h: float = best["h"][i]
	if i == bi and end and p.size() > 1:
		h = maxf(h, float(best["h"][i - int(s)]))               # freie Enden sind in der Karte flach ausgezogen
	var kept := _empty()
	for k in range(0, i + 1) if s > 0.0 else range(i, p.size()):
		_between(kept, best, k, k, 0.0)
	# Gehweg der Karte auf BREIT Metern an die Breite auf dem Deck angleichen, soweit daneben befestigte Fläche liegt
	for k in (kept["p"] as PackedVector2Array).size():
		var w := _lu(e, kept["p"][k])
		var d := lerpf(float(b[4]), kept["d"][k], smoothstep(0.0, BREIT, w.y))
		if w.y > 0.0 and w.y < BREIT and absf(w.x - bl) < 5.0 and int(kept["isl"][k]) == 0 and d > float(kept["d"][k]):
			var m := t.mask_at(kept["p"][k].x + kept["n"][k].x * d, kept["p"][k].y + kept["n"][k].y * d)
			if m.r < 0.5 and m.g + m.b > 0.5:
				kept["d"][k] = d
	var last: int = (kept["p"] as PackedVector2Array).size() - 1 if s > 0.0 else 0
	var na: Vector2 = best["n"][i]
	var da: float = kept["d"][last]
	var ia := int(best["isl"][i])
	if a.y > zieh + 0.3 and i != bi:
		# der nächste Punkt liegt weit draußen: die Linie bleibt bis zieh, wie sie ist
		var r := _lu(e, p[i + int(s)])
		var f := clampf((a.y - zieh) / maxf(a.y - r.y, 0.01), 0.0, 1.0)
		var pz := p[i].lerp(p[i + int(s)], f)
		_add(neu, pz, na, lerpf(best["y"][i], best["y"][i + int(s)], f), h, da, ia)
		a = _lu(e, pz)
	else:
		kept["h"][last] = h
	if a.y < 0.15:
		# endet schon an der Deckkante: der letzte Punkt rückt auf den Bord
		for key: String in KEYS:
			kept[key].remove_at(last)
	var m := maxi(1, ceili(a.y / 1.0))
	var ziel := minf(0.2, a.y * 0.3)           # das letzte Stück läuft gerade auf den Bord des Decks zu
	for k in range(1, m + 1):
		var f := smoothstep(0.0, 1.0, a.y * k / m / maxf(a.y - ziel, 0.01))
		if k == m and a.y > 0.4:
			_deck_point(neu, t, e, b, ziel, bl, ne, hb, float(b[4]), isl)
		_deck_point(neu, t, e, b, a.y * (1.0 - float(k) / m) if k < m else -UNTER, lerpf(a.x, bl, f), na.lerp(ne, f).normalized(), lerpf(h, hb, f), lerpf(da, float(b[4]), f), isl if f > 0.5 else ia)
	var gemalt := _paint(t, e, neu, s, (bl - a.x) * s)
	if s < 0.0:
		_turn(neu)
	for key: String in KEYS:
		var x = kept[key] if s > 0.0 else neu[key]
		x.append_array(neu[key] if s > 0.0 else kept[key])
		best[key] = x
	best["closed"] = false
	var mauer := float((e.get("w", [0.0, 0.0]) as Array)[1 if s > 0.0 else 0])
	if mauer > 0.0:
		_an_mauer(t, best, e, b, mauer)
	return gemalt


static func _an_mauer(t: Terrain, c: Dictionary, e: Dictionary, b: Array, mauer: float) -> void:
	## Neben einer Flügelmauer endet der Gehwegstreifen unter der Randplatte des Modells und bleibt bis dorthin eben. Auf den letzten
	## Metern läuft er wie die Platte auf den Boden aus, dahinter gilt wieder die Karte
	var x := _empty()
	var vor := Vector2(INF, INF)               # Lage des vorigen Punkts
	for i in (c["p"] as PackedVector2Array).size():
		var w := _lu(e, c["p"][i])
		if w.y > mauer and w.y < RUN_MAX and absf(w.x - float(b[0])) < 4.0:
			# dahinter endet der Gehweg, wo die Böschung beginnt
			var o := float(b[4])
			while o < float(c["d"][i]):
				if t.ground_at(c["p"][i].x + c["n"][i].x * o, c["p"][i].y + c["n"][i].y * o) < float(c["y"][i]) - 0.2:
					c["d"][i] = o
					break
				o += 0.25
	for i in (c["p"] as PackedVector2Array).size():
		var w := _lu(e, c["p"][i])
		var nah := absf(w.x - float(b[0])) < 4.0 and w.y > -1.0
		if i > 0 and (nah or (absf(vor.x - float(b[0])) < 4.0 and vor.y > -1.0)):
			var marken := [mauer - SENK, mauer, mauer + 0.5]
			if w.y < vor.y:
				marken.reverse()
			for m: float in marken:
				if (m - vor.y) * (m - w.y) < 0.0:
					_between(x, c, i - 1, i, (m - vor.y) / (w.y - vor.y))
					var j := (x["p"] as PackedVector2Array).size() - 1
					if m <= mauer:
						x["d"][j] = float(b[4])
						x["isl"][j] = int(m < mauer)
		vor = w
		if nah and w.y > mauer - SENK and w.y < mauer + 0.5:
			continue
		_between(x, c, i, i, 0.0)
		if nah and w.y <= mauer - SENK:
			var j := (x["p"] as PackedVector2Array).size() - 1
			x["d"][j] = float(b[4])
			x["isl"][j] = 1
	for key: String in KEYS:
		c[key] = x[key]


static func _road(t: Terrain, e: Dictionary, l: float, u: float) -> bool:
	## liegt dort laut Bodenmaske Fahrbahn?
	var v := _at(e, l, u)
	return t.mask_at(v.x, v.y).r > 0.5


static func _deck_point(c: Dictionary, t: Terrain, e: Dictionary, b: Array, u: float, l: float, n: Vector2, h: float, d: float, isl: int) -> void:
	## Bordpunkt im Abstand u vor dem Deck; die Fahrbahnhöhe kommt vom Boden 70 cm davor, an der Kante vom Deck. Was unter das Deck
	## greift, liegt 5 mm tiefer, damit die Flächen nicht flimmern
	var p := _at(e, l, u)
	var g := t.ground_at(p.x - n.x * 0.7, p.y - n.y * 0.7)
	_add(c, p, n, lerpf(float(b[2]), g, smoothstep(0.0, 1.0, u)) - (0.005 if u < 0.0 else 0.0), h, d, isl)


static func _paint(t: Terrain, e: Dictionary, c: Dictionary, s: float, shift: float, keil := 0.0) -> bool:
	## Bodenmaske an den neuen Verlauf angleichen: vor dem Bord Fahrbahn, dahinter Gehweg. c: Bordpunkte von der Karte zum Deck,
	## shift: um so viel ist die Linie an der Deckkante zum Gehweg hin gerückt. keil: so breit wird an der Deckkante
	## die Fahrbahn neben dem Bord ergänzt, wo die Karte schmaler ist als das Deck (läuft bis zum Ende des Bords aus)
	var img: Image = t.mask
	var lu := PackedVector2Array()
	var bb := Rect2((c["p"] as PackedVector2Array)[0], Vector2.ZERO)
	for p: Vector2 in c["p"]:
		lu.append(_lu(e, p))
		bb = bb.expand(p)
	bb = bb.grow(maxf(absf(shift), keil) + 1.0)
	var out := maxf(shift, 0.0) + 0.5          # so weit reicht die Angleichung auf die Fahrbahn
	var back := maxf(-shift, 0.0) + 0.5        # und auf den Gehweg
	var w := img.get_width()
	var px := w / t.world_size
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	var done := false
	for z in range(maxi(int((bb.position.y - o.y) * px), 0), mini(int((bb.end.y - o.y) * px) + 1, w)):
		for x in range(maxi(int((bb.position.x - o.x) * px), 0), mini(int((bb.end.x - o.x) * px) + 1, w)):
			var q := _lu(e, o + Vector2(x + 0.5, z + 0.5) / px)
			if q.y > lu[0].y or q.y < -0.6:
				continue
			var k := 0
			while k < lu.size() - 2 and lu[k + 1].y > q.y:
				k += 1
			var l := lu[lu.size() - 1].x
			if lu.size() > 1:
				l = lerpf(lu[k].x, lu[k + 1].x, clampf((lu[k].y - q.y) / maxf(lu[k].y - lu[k + 1].y, 0.01), 0.0, 1.0))
			var d := (q.x - l) * s
			if d > back or d < -out - keil * clampf(1.0 - q.y / maxf(lu[0].y, 0.1), 0.0, 1.0):
				continue
			var m := img.get_pixel(x, z)
			var road := d < 0.0
			if road == (m.r > 0.5):
				continue
			m.r = 1.0 if road else 0.0
			if not road and m.b < 0.5:
				m.g = 1.0
			img.set_pixel(x, z, m)
			done = true
	return done


static func _turn(c: Dictionary) -> void:
	for key: String in KEYS:
		var x = c[key]
		x.reverse()
		c[key] = x


static func _taper(c: Dictionary, at_end: int) -> void:
	## freies Ende an der Deckkante flach auslaufen lassen (Inseln, die das Deck nicht hat)
	var p: PackedVector2Array = c["p"]
	var m := p.size()
	if m < 2:
		return
	var i := m - 1 if at_end == 1 else 0
	var k := i - 1 if at_end == 1 else 1
	var weg := p[i].distance_to(p[k])
	if weg > 1.4:
		var f := 0.9 / weg
		var x := _empty()
		_between(x, c, i, k, f)
		for key: String in KEYS:
			c[key].insert(m - 1 if at_end == 1 else 1, x[key][0])
		i = m if at_end == 1 else 0
	c["h"][i] = FLACH


static func _sink(c: Dictionary, at_end: int, e: Dictionary) -> void:
	## Bord einer Linie, die das Deck kreuzt, auf den letzten drei Metern vor der Kante absenken
	var st: Array = e["st"]
	var p: PackedVector2Array = c["p"]
	var i := p.size() - 1 if at_end == 1 else 0
	while i >= 0 and i < p.size():
		var q := _lu(e, p[i])
		if q.y > 3.0 or q.x < float(st[0][0]) - 1.0 or q.x > float(st[st.size() - 1][0]) + 1.0:
			break
		c["h"][i] = maxf(FLACH, float(c["h"][i]) * smoothstep(0.0, 1.0, q.y / 3.0))
		i += -1 if at_end == 1 else 1
