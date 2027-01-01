extends RefCounted
## Die beiden offenen Tröge des Tunnels Bramschstraße: Fröbelstraße in der Friedrichstadt und Coventrystraße in Löbtau.
##
## Beide Fahrbahnen liegen jeweils in einer gemeinsamen Grube. Ihre Außenwand läuft am Tunnelende im Bogen über die Fahrbahnen hinweg, die
## Öffnungen sitzen unten in dieser gebogenen Wand (Luftbilder von 2018, 2022, 2025 und 2026, Foto der Fröbelstraße vom 12. Juni 2022).
## Aus den Kartendaten allein entstanden dort gerade Kästen, die bis 9 m vor oder hinter der Wand frei in der Grube standen, doppelte
## Stützwände und dazwischen Löcher im Gelände, weil das Höhenraster bis hinter die Wand auf Fahrbahnhöhe abgesenkt ist.
##
## Ablauf: vor() ändert die Kartendaten vor dem Gelände, boden() die Höhen vor den Straßen, vorbereiten() und bauen() laufen in Tunnels.build.

const ROEHRE := "Tunnel Bramsch"
const BRUESTUNG := 1.0           # Wandkrone über dem Boden dahinter (geschätzt aus den Schattenbreiten der Luftbilder)
const DICK := 0.40               # Wandstärke der Brüstung
const PLATTE := 0.16              # Stärke der Abdeckplatte auf der Brüstung (Tunnels._krone)
const KAPPE := 0.60              # Schrammbord am Wandfuß
const VOR := 16.0                # so weit reicht die Tunnelachse vor das Portal der Karte, dort beginnt je nach Querlage die Decke
const HINTER := 34.0
const REIHEN := 10
const BLENDE := 6.0              # so weit hinter der Wand reicht der angeschnittene Teil, dort setzt das Licht der Leuchten ein
const INSEL := 4.2               # ab diesem Abstand von der Wand ist das Gelände selbst der Boden der Grube

## Wandlinie von der Nordwand über das Tunnelende zur Südwand. Lage: Mittel der vier Bildflüge, geprüft an den Laternen des Katasters
const GRUBEN := {
	"408_5656": [Vector2(-2056.2, 11.3), Vector2(-2103.5, 30.0), Vector2(-2150.0, 48.4), Vector2(-2180.0, 60.2), Vector2(-2188.0, 63.4), Vector2(-2190.6, 64.7),
		Vector2(-2192.9, 66.3), Vector2(-2194.9, 68.3), Vector2(-2196.4, 70.5), Vector2(-2197.4, 73.0), Vector2(-2197.7, 75.5), Vector2(-2197.2, 78.0),
		Vector2(-2196.0, 80.1), Vector2(-2194.2, 81.8), Vector2(-2192.0, 82.95), Vector2(-2189.4, 83.6), Vector2(-2186.5, 83.75), Vector2(-2183.5, 83.4),
		Vector2(-2180.6, 82.7), Vector2(-2177.5, 81.75), Vector2(-2174.0, 80.5), Vector2(-2165.6, 77.26), Vector2(-2125.0, 61.3), Vector2(-2085.4, 45.7)],
	"408_5654": [Vector2(-2914.7, 260.8), Vector2(-2914.2, 263.4), Vector2(-2912.5, 265.5), Vector2(-2909.0, 266.5), Vector2(-2899.6, 265.3), Vector2(-2888.2, 263.6),
		Vector2(-2876.9, 261.9), Vector2(-2865.0, 260.2), Vector2(-2854.8, 258.0), Vector2(-2844.7, 256.0), Vector2(-2840.3, 255.4), Vector2(-2836.5, 255.5),
		Vector2(-2833.4, 256.5), Vector2(-2830.5, 258.4), Vector2(-2829.0, 260.1), Vector2(-2828.0, 262.6), Vector2(-2835.3, 264.8), Vector2(-2836.2, 268.4),
		Vector2(-2836.5, 272.5), Vector2(-2834.9, 276.3), Vector2(-2834.8, 278.0), Vector2(-2826.4, 276.6), Vector2(-2826.0, 279.5), Vector2(-2826.7, 282.1),
		Vector2(-2829.0, 284.7), Vector2(-2832.1, 286.8), Vector2(-2835.0, 288.0), Vector2(-2839.7, 288.8), Vector2(-2849.2, 289.5), Vector2(-2862.6, 289.9),
		Vector2(-2890.0, 290.8), Vector2(-2920.7, 291.8), Vector2(-2925.1, 292.3), Vector2(-2930.6, 293.8), Vector2(-2933.8, 296.2), Vector2(-2935.5, 299.4), Vector2(-2935.7, 302.1)],
}
## Bepflanzter Block zwischen den beiden Röhren in Löbtau: Höhe seiner Oberfläche
const BLOCK := [Vector2(-2828.0, 262.6), Vector2(-2835.3, 264.8), Vector2(-2836.2, 268.4), Vector2(-2836.5, 272.5), Vector2(-2834.9, 276.3), Vector2(-2834.8, 278.0), Vector2(-2826.4, 276.6), Vector2(-2825.5, 270.0)]
## Trennwand zwischen den Fahrbahnen an der Fröbelstraße: vom Kopf zur Rückwand ansteigend, Krone hell (Foto und Luftbilder)
const MITTE := [Vector2(-2170.9, 67.9), Vector2(-2185.0, 73.5), Vector2(-2197.65, 78.13)]
## Ränder der Fahrbahnen zur Mittelinsel (Luftbild 2025), je von der offenen Seite zum Tunnel. Dazwischen und bis an die Wand liegt Asphalt
const FAHRBAHN := {
	"408_5656": [[Vector2(-2098.3, 37.8), Vector2(-2135.5, 53.6), Vector2(-2136.6, 54.9), Vector2(-2135.2, 56.2), Vector2(-2097.9, 40.8)]],
	"408_5654": [[Vector2(-2928.0, 269.8), Vector2(-2928.0, 280.3), Vector2(-2909.8, 278.3), Vector2(-2896.9, 276.9), Vector2(-2868.4, 273.6), Vector2(-2852.8, 269.6), Vector2(-2844.0, 266.3), Vector2(-2838.0, 264.2)],
		[Vector2(-2836.6, 277.3), Vector2(-2837.4, 278.5), Vector2(-2852.8, 279.6), Vector2(-2868.8, 281.2), Vector2(-2888.0, 282.4), Vector2(-2920.0, 283.1)]],
}
const NASE := Vector2(-2135.35, 54.9)       # Kopf der Mittelinsel an der Fröbelstraße

static var _plan := {}               # Kachel -> Grube, von vor() bis bauen()
static var _sperre := Mutex.new()


class Grube:
	extends RefCounted
	var key := ""
	var pg := PackedVector2Array()        # Wandlinie, die Kante vom letzten zum ersten Punkt ist offen
	var aus := PackedVector2Array()       # Normale je Wandkante, von der Grube weg
	var weg := PackedFloat32Array()       # Strecke je Wandpunkt
	var kante := PackedFloat32Array()     # Höhe des Bodens hinter der Wand alle 2 m
	var achsen: Array = []                # Fahrbahnachsen, ausgedünnt: PackedVector3Array
	var halb := PackedFloat32Array()      # halbe Fahrbahnbreiten
	var tor := Vector2.ZERO               # Normale der offenen Kante nach außen
	var portale := PackedVector2Array()   # Portale der Karte: Bis dorthin zeichnen die Straßendaten die Fahrbahn
	var holz: Array = []                  # Lärmschutzwände aus Holz neben der Grube, aus city["barriers"]

	func _init(k: String) -> void:
		key = k
		pg = PackedVector2Array(GRUBEN[k])
		var fl := 0.0
		var n := pg.size()
		for i in n:
			fl += pg[i].cross(pg[(i + 1) % n])
		weg.append(0.0)
		for i in n:
			var d := (pg[(i + 1) % n] - pg[i]).normalized()
			var no := Vector2(d.y, -d.x) if fl > 0.0 else Vector2(-d.y, d.x)
			if i < n - 1:
				aus.append(no)
				weg.append(weg[i] + pg[i].distance_to(pg[i + 1]))
			else:
				tor = no

	func laenge() -> float:
		return weg[weg.size() - 1]

	## x = Abstand zur Wand (in der Grube positiv), y = Strecke auf der Wandlinie
	func wand(q: Vector2) -> Vector2:
		var best := INF
		var s := 0.0
		for i in pg.size() - 1:
			var c := Geometry2D.get_closest_point_to_segment(q, pg[i], pg[i + 1])
			var d := q.distance_squared_to(c)
			if d < best:
				best = d
				s = weg[i] + pg[i].distance_to(c)
		return Vector2(sqrt(best) * (1.0 if drin(q) else -1.0), s)

	func drin(q: Vector2) -> bool:
		return Geometry2D.is_point_in_polygon(q, pg)

	func punkt(s: float) -> Vector2:
		var i := clampi(weg.bsearch(s) - 1, 0, pg.size() - 2)
		return pg[i].lerp(pg[i + 1], clampf((s - weg[i]) / maxf(weg[i + 1] - weg[i], 0.01), 0.0, 1.0))

	func normale(s: float) -> Vector2:
		return aus[clampi(weg.bsearch(s) - 1, 0, aus.size() - 1)]

	func hinten(s: float) -> float:
		var f := clampf(s / 2.0, 0.0, kante.size() - 1.001)
		return lerpf(kante[int(f)], kante[int(f) + 1], f - int(f))

	func krone(s: float) -> float:
		# am Anfang der Rampen läuft die Brüstung auf den letzten Metern niedriger aus
		var rand := minf(s, laenge() - s)
		return hinten(s) + BRUESTUNG * lerpf(0.55, 1.0, smoothstep(0.0, 5.0, rand))

	## Lage zur Fahrbahn a: x quer (rechts der Laufrichtung nach innen +), y Höhe, z Abstand zur Achse
	func quer(a: int, q: Vector2) -> Vector3:
		var p: PackedVector3Array = achsen[a]
		var best := INF
		var res := Vector3.ZERO
		for i in p.size() - 1:
			var u := Vector2(p[i].x, p[i].z)
			var ab := Vector2(p[i + 1].x, p[i + 1].z) - u
			var f := clampf((q - u).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
			var d := q.distance_squared_to(u + ab * f)
			if d < best:
				best = d
				res = Vector3((q - u - ab * f).dot(ab.normalized().rotated(PI * 0.5)), lerpf(p[i].y, p[i + 1].y, f), sqrt(d))
		return res

	## Fahrbahnhöhe: auf jeder Fahrbahn ihr Längsprofil, dazwischen und daneben gemittelt
	func grund(q: Vector2) -> float:
		var su := 0.0
		var ge := 0.0
		for a in achsen.size():
			var l := quer(a, q)
			var d := maxf(l.z - halb[a] + 0.4, 0.0)
			var w := 1.0 / (d * d * d + 0.25)
			su += w * l.y
			ge += w
		return su / maxf(ge, 1e-6)


static func _holen(key: String) -> Grube:
	_sperre.lock()
	var g: Grube = _plan.get(key)
	_sperre.unlock()
	return g


static func _innen(tn: Dictionary, ende: int) -> int:
	return 0 if ende == 0 else (tn["pts"] as Array).size() - 1


## Kartendaten, aufgerufen aus Vorplatz.vor: Die Tunnelachsen reichen bis vor die gebogene Wand, die Rampen beginnen erst dort.
## Stützmauern der Karte stehen hier doppelt, Bäume und Schilder in der Grube
static func vor(city: Dictionary, key: String) -> void:
	if not GRUBEN.has(key):
		return
	var g := Grube.new(key)
	for tn: Dictionary in city.get("tunnels", []):
		if not String(tn.get("name", "")).begins_with(ROEHRE):
			continue
		for ende in 2:
			if not bool(tn.get("p0" if ende == 0 else "p1", false)):
				continue
			var pts: Array = tn["pts"]
			var i := _innen(tn, ende)
			var o := Vector2(pts[i][0], pts[i][1])
			var j := i + (3 if ende == 0 else -3)
			var hin := (o - Vector2(pts[j][0], pts[j][1])).normalized()          # aus der Röhre heraus
			var achse := []
			for tr: Dictionary in city.get("troughs", []):
				var rp: Array = tr["pts"]
				if rp.size() < 6 or Vector2(rp[0][0], rp[0][1]).distance_to(o) > 4.0:
					continue
				var rest := []
				var vorn := []
				for q: Array in rp:
					var u := (Vector2(q[0], q[1]) - o).dot(hin)
					if u > VOR:
						rest.append(q)
					elif u > 1.2:
						vorn.append(q)
				if rest.is_empty() or vorn.is_empty():
					continue
				for q: Array in vorn:
					var neu := [q[0], q[1], q[2], q[2]]
					if ende == 0:
						pts.push_front(neu)
						(tn["box"] as Array).push_front(1)
					else:
						pts.append(neu)
						(tn["box"] as Array).append(1)
				rest.push_front(vorn[-1])
				tr["pts"] = rest
				for q: Array in rest:
					achse.push_front(q)
				break
			# ausgedünnte Achse von draußen nach drinnen
			var tief := pts.slice(0, 40) if ende == 0 else pts.slice(-40)
			if ende == 1:
				tief.reverse()
			var p := PackedVector3Array()
			achse.append_array(tief)
			for k in range(0, achse.size(), 3):
				p.append(Vector3(achse[k][0], achse[k][2], achse[k][1]))
			g.achsen.append(p)
			g.portale.append(o)
			g.halb.append(float(tn["w"]) * 0.5)
	if g.achsen.size() != 2:
		return
	g.holz = (city.get("barriers", []) as Array).filter(func(b: Dictionary) -> bool: return _ist_holz(b, key))
	_sperre.lock()
	_plan[key] = g
	_sperre.unlock()
	_belag(city, g)
	var bleibt := []
	for b: Dictionary in city.get("barriers", []):
		var innen := 0
		for q: Array in b["pts"]:
			if g.wand(Vector2(q[0], q[1])).x > -1.6:
				innen += 1
		if innen < maxi((b["pts"] as Array).size() / 2, 1) + (b["pts"] as Array).size() % 2:
			bleibt.append(b)
	city["barriers"] = bleibt
	if city.get("trees") is Array:
		city["trees"] = (city["trees"] as Array).filter(func(q: Array) -> bool: return not (q[0] is float and q[1] is float) or g.wand(Vector2(q[0], q[1])).x < -0.7)
	for q: Array in (city.get("life", {}) as Dictionary).get("names", []):
		if q[4] == "Bramschstraße" and Vector2(q[0], q[1]).distance_to(Vector2(-2845.24, 256.01)) < 0.5:
			q[1] = 253.4                                    # stand mit der abgesenkten Böschung in der Grube


## Asphalt von Wand zu Wand und bis an die Mittelinsel. Die Bodenkarte endete an den Bändern der Straßendaten, der Rest lag als ausgefranster
## Gehweg oder als Gras in der Grube. Bordsteine an der Wand fallen weg, dort steht der Schrammbord
static func _belag(city: Dictionary, g: Grube) -> void:
	var innen := PackedVector2Array()
	var aussen := PackedVector2Array()
	var fuss := PackedVector2Array()            # Asphalt bis unter die Wand, sonst bleibt an ihrem Fuß ein Saum aus Gras
	var n := g.pg.size()
	for i in n:
		var no := (g.aus[maxi(i - 1, 0)] + g.aus[mini(i, n - 2)]).normalized()
		innen.append(g.pg[i] - no * 1.0)
		aussen.append(g.pg[i] + no * 0.6)
		fuss.append(g.pg[i] + no * 0.5)
	aussen.reverse()
	innen.append_array(aussen)
	city.get_or_add("_ohne_bord", []).append(innen)
	var ringe: Array = city.get_or_add("_fahrbahn", [])
	var rand: Array = FAHRBAHN[g.key]
	if rand.size() == 1:
		var pg := PackedVector2Array(rand[0])
		var a := g.wand(rand[0][-1]).y
		var b := g.wand(rand[0][0]).y
		pg.append(g.punkt(a))
		for i in range(n - 1, -1, -1):
			if g.weg[i] < a and g.weg[i] > b:
				pg.append(fuss[i])
		pg.append(g.punkt(b))
		ringe.append(pg)
		# Die Karte führt die Insel bis an die Trennwand, wirklich endet sie 35 m davor (_nase)
		var frei := PackedVector2Array([Vector2(NASE.x, 42.0)])
		for i in n:
			if g.pg[i].x < NASE.x - 1.0:
				frei.append(g.pg[i])
		frei.append(Vector2(NASE.x, 66.5))
		(city["_ohne_bord"] as Array).append(frei)
		return
	# Löbtau: Nordfahrbahn bis zur Ecke des Blocks, Südfahrbahn ab dessen Südwand
	var nord := PackedVector2Array(rand[0])
	for i in range(16, 4, -1):
		nord.append(fuss[i])
	ringe.append(nord)
	var sued := PackedVector2Array(rand[1])
	for i in range(31, 21, -1):
		sued.append(fuss[i])
	sued.append_array(PackedVector2Array([Vector2(-2825.9, 275.9), Vector2(-2834.7, 277.3)]))
	# Der Bord der Karte wandert mit dem Rand des Asphalts mit. Hinter der Südwand des Blocks zöge er den Rasen auf Fahrbahnhöhe herunter
	(city["_ohne_bord"] as Array).append(PackedVector2Array([Vector2(-2838.4, 274.0), Vector2(-2823.5, 274.0), Vector2(-2823.5, 277.6), Vector2(-2838.4, 279.2)]))
	ringe.append(sued)


## Höhen und Kollision, aufgerufen aus Vorplatz.boden unmittelbar vor den Straßen. Hinter der Wand gilt der Boden aus 3,4 m Abstand,
## davor die Fahrbahn: Die Karte hatte das Raster bis zu einen Meter hinter die Wand abgesenkt, dort brach die Straße daneben ab
static func boden(t: Terrain, key: String) -> void:
	var g := _holen(key)
	if g == null or t.grid_w != 2000:
		return
	var o := t.center - Vector2(1000.0, 1000.0)
	var block := PackedVector2Array(BLOCK)
	var roh := PackedFloat32Array()
	var s := 0.0
	while s < g.laenge() + 2.0:
		var o1 := g.punkt(s)
		var no := g.normale(minf(s, g.laenge()))
		var q := o1 + no * 3.4
		var y := -INF
		if key == "408_5654" and Geometry2D.is_point_in_polygon(q, block):
			y = _block(q)
		else:
			# Über den Röhren ist auch der Boden hinter der Wand bis auf die Fahrbahn abgesenkt, in Löbtau 6 m weit
			for a: float in [3.4, 4.2, 5.0, 6.0]:
				y = maxf(y, t.ground_at(o1.x + no.x * a, o1.y + no.y * a))
			var fern := t.ground_at(o1.x + no.x * 8.0, o1.y + no.y * 8.0)
			if fern > y + 2.0:
				y = fern
		roh.append(y)
		s += 2.0
	for i in roh.size():
		var su := 0.0
		var za := 0
		for j in range(maxi(i - 2, 0), mini(i + 3, roh.size())):
			if absf(roh[j] - roh[i]) < 0.8:
				su += roh[j]
				za += 1
		g.kante.append(su / za)
	var box := Rect2(g.pg[0], Vector2.ZERO)
	for q in g.pg:
		box = box.expand(q)
	box = box.grow(12.0)
	var hat_col := t._col.size() == 2001 * 2001
	for r in range(int(box.position.y - o.y), int(box.end.y - o.y) + 1):
		for c in range(int(box.position.x - o.x), int(box.end.x - o.x) + 1):
			for art in 2:
				var q := o + Vector2(c, r) + (Vector2(0.5, 0.5) if art == 0 else Vector2.ZERO)
				if art == 1 and not hat_col or r < 0 or c < 0 or r > 1999 or c > 1999:
					continue
				var w := g.wand(q)
				var ix := r * 2000 + c if art == 0 else r * 2001 + c
				var alt: float = t.heights[ix] if art == 0 else t._col[ix]
				var frei := (q - g.pg[0]).dot(g.tor)                       # vor der offenen Kante negativ
				var beet := key == "408_5654" and w.x < 0.0 and Geometry2D.is_point_in_polygon(q, block)
				if art == 0 and w.x < 0.0 and w.x > -11.0 and frei < -30.0:
					for a in 2:
						if g.quer(a, q).z < g.halb[a] + 2.2:
							alt = maxf(alt, g.hinten(w.y))                  # Decke der Röhre
				if w.x < -4.0 and not beet:
					if art == 0:
						t.heights[ix] = alt
					continue
				var neu := alt
				if w.x >= 0.0:
					neu = lerpf(alt, g.grund(q), smoothstep(0.0, 6.0, -frei))
				elif frei < 0.0:
					if beet:
						neu = _block(q)
					else:
						neu = lerpf(g.hinten(w.y), alt, smoothstep(2.2, 3.6, -w.x))
				if art == 0:
					t.heights[ix] = neu
					continue
				if w.x > -1.0 and frei < -2.0:
					neu = minf(neu, g.grund(q)) - 0.25                       # Boden und Streifen hinter der Wand tragen als Netz (bauen)
				elif w.x < 0.0:
					for a in 2:
						var l := g.quer(a, q)
						if absf(l.x) < g.halb[a] + 1.2 and absf(l.x) > l.z - 0.3 and _tief(g, a, q):
							neu = l.y - 0.6
				t._col[ix] = neu


static func _block(q: Vector2) -> float:
	return 15.55 + clampf((q.x + 2836.5) * 0.08, 0.0, 0.9)


## Liegt q von der Wand aus im Tunnel und nicht vor der offenen Kante?
static func _tief(g: Grube, _a: int, q: Vector2) -> bool:
	return (q - g.pg[0]).dot(g.tor) < -30.0


# ---------------------------------------------------------------------------------------------------------------- Fußwege

const GEHWEG := 1.9                  # Abstand der Weglinie zur Wand: Paare und Ausweichende gehen bis 1,3 m neben ihr, die Wand ist 0,4 m dick


## Gehwege rechnet peds.gd aus der Straßenbreite, von den Wänden weiß es nichts: Der südliche Weg der Bramschstraße lag 44 m weit genau in
## der Nordwand. Was zu nah an der Wand liegt, rückt von ihr ab. Ist zwischen Fahrbahn und Wand dafür kein Platz oder liegt der Weg in der
## Grube, entfällt das Stück, man geht auf der anderen Straßenseite. Aufgerufen aus Vorplatz.mauern, da sind die Wege gerechnet und noch nicht verteilt
static func wege(city: Dictionary, key: String) -> void:
	if not GRUBEN.has(key):
		return
	if (city.get("barriers", []) as Array).any(func(b: Dictionary) -> bool: return _ist_holz(b, key)):
		city["barriers"] = (city["barriers"] as Array).filter(func(b: Dictionary) -> bool: return not _ist_holz(b, key))
	var g := Grube.new(key)
	var box := Rect2(g.pg[0], Vector2.ZERO)
	for q in g.pg:
		box = box.expand(q)
	box = box.grow(GEHWEG + 1.0)
	var walks: Array = city.get("walks", [])
	for i in walks.size():
		if walks[i] == null:
			continue
		for seite in 2:
			var neu := []
			for teil: Array in walks[i][seite]:
				neu.append_array(_gehweg(g, box, teil, city["roads"][i]))
			walks[i][seite] = neu
	var fern := func(q: Vector2) -> bool: return not box.has_point(q) or g.wand(q).x < -GEHWEG + 0.1
	city["hots"] = (city.get("hots", []) as Array).filter(func(h: Array) -> bool: return fern.call(h[0]))
	var platz: Dictionary = city.get("plaza", {})
	if platz.has("spots"):
		platz["spots"] = (platz["spots"] as Array).filter(func(h: Array) -> bool: return fern.call(h[0]))
	if platz.has("paths"):
		platz["paths"] = (platz["paths"] as Array).filter(func(w: Array) -> bool:
			var a: Vector2 = w[0]
			var b: Vector2 = w[1]
			if not box.intersects(Rect2(a, Vector2.ZERO).expand(b).grow(0.1)):
				return true
			var n := maxi(ceili(a.distance_to(b)), 1)
			for i in n + 1:
				if not fern.call(a.lerp(b, float(i) / n)):
					return false
			return true)


## Ein Stück Gehweg [Punkte, Anfang gekürzt, Ende gekürzt, Querungen [von s, bis s, Mitte, Richtung]] an der Grube r entlang führen
static func _gehweg(g: Grube, box: Rect2, teil: Array, r: Dictionary) -> Array:
	var pts: Array = teil[0]
	var um := Rect2(pts[0], Vector2.ZERO)
	for q: Vector2 in pts:
		um = um.expand(q)
	if not box.intersects(um.grow(0.1)):
		return [teil]
	var orte := PackedVector2Array()
	var gut := PackedByteArray()
	var fest := PackedByteArray()                 # Punkt muss bleiben
	var weg := PackedFloat32Array()               # Strecke auf dem alten Weg
	var s := 0.0
	var anders := false
	for i in pts.size():
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[mini(i + 1, pts.size() - 1)]
		var l := a.distance_to(b)
		var n := maxi(ceili(l), 1)
		for j in (n if i < pts.size() - 1 else 1):
			var q := a.lerp(b, float(j) / n)
			var ok := true
			var neu := q
			if box.has_point(q):
				var w := g.wand(q)
				if g.wand(_mitte(r, q)).x > 0.5:
					ok = false                                # die Straße selbst liegt in der Grube
				elif w.x > -GEHWEG and (w.x > 0.0 or (q - g.punkt(w.y)).dot(g.normale(w.y)) > 0.0):      # an den freien Enden liegt auch die Straße davor außerhalb
					neu = g.punkt(w.y) + g.normale(w.y) * GEHWEG
					ok = w.x < 2.5 and g.wand(neu).x < -GEHWEG * 0.9 and neu.distance_to(_mitte(r, neu)) > float(r["width"]) * 0.5 + 0.3
			anders = anders or not ok or neu != q
			orte.append(neu)
			gut.append(int(ok))
			fest.append(int(j == 0 or neu != q))
			weg.append(s + l * j / n)
		s += l
	if not anders:
		return [teil]
	var out := []
	var i0 := 0
	while i0 < orte.size():
		if gut[i0] == 0:
			i0 += 1
			continue
		var i1 := i0
		while i1 + 1 < orte.size() and gut[i1 + 1] == 1:
			i1 += 1
		var lauf := [orte[i0]]
		var neu_s := PackedFloat32Array([0.0])
		for i in range(i0 + 1, i1 + 1):
			neu_s.append(neu_s[i - i0 - 1] + orte[i].distance_to(orte[i - 1]))
			if i == i1 or fest[i] == 1 and orte[i].distance_to(lauf[-1]) > 0.5:
				lauf.append(orte[i])
		var quer := []
		for x: Array in teil[3]:
			if float(x[0]) >= weg[i0] - 0.6 and float(x[1]) <= weg[i1] + 0.6:
				var u := clampi(weg.bsearch(x[0]), i0, i1)
				var v := clampi(weg.bsearch(x[1]), i0, i1)
				quer.append([neu_s[u - i0], neu_s[v - i0], x[2], x[3]])
		if lauf.size() > 1:
			out.append([lauf, teil[1] if i0 == 0 else true, teil[2] if i1 == orte.size() - 1 else true, quer])
		i0 = i1 + 1
	return out


## nächster Punkt der Straßenachse
static func _mitte(r: Dictionary, q: Vector2) -> Vector2:
	var p: Array = r["pts"]
	var best := Vector2(p[0][0], p[0][1])
	for i in p.size() - 1:
		var c := Geometry2D.get_closest_point_to_segment(q, Vector2(p[i][0], p[i][1]), Vector2(p[i + 1][0], p[i + 1][1]))
		if c.distance_squared_to(q) < best.distance_squared_to(q):
			best = c
	return best


# ------------------------------------------------------------------------------------------------------------------ Bau

## Querlage der Wand: Bis zu welcher Strecke reicht die Grube an der Querlage q? Von innen nach außen gesucht
static func _schnitt(g: Grube, k: Tunnels.Kette, ende: int, q: float) -> float:
	var n := k.s.size() - 1
	var hin := 1.0 if ende == 0 else -1.0
	var x0 := k.s[0] if ende == 0 else k.s[n]
	var alt := HINTER
	var d := HINTER
	while d >= 0.0:
		var b := k.bei(x0 + hin * d)
		if g.drin(Tunnels._xz(b[0] + b[1] * q)):
			var u := d
			for i in 6:
				var m := (u + alt) * 0.5
				b = k.bei(x0 + hin * m)
				if g.drin(Tunnels._xz(b[0] + b[1] * q)):
					u = m
				else:
					alt = m
			return x0 + hin * (u + alt) * 0.5
		alt = d
		d -= 0.4
	return INF


static func vorbereiten(tn: Tunnels, key: String) -> void:
	## vor den Röhren: Wo beginnt je Querlage die Decke, ab welchem Stützpunkt gilt der volle Querschnitt?
	var g := _holen(key)
	if g == null:
		return
	for k: Tunnels.Kette in tn._ketten:
		if k.stil != "bram":
			continue
		for ende in 2:
			if not (k.p0 if ende == 0 else k.p1):
				continue
			var hin := 1.0 if ende == 0 else -1.0
			var tab := PackedFloat32Array()
			for i in 25:
				tab.append(_schnitt(g, k, ende, lerpf(k.ql, k.qr, i / 24.0)))
			var gut := INF
			for i in 25:
				if tab[i] != INF:
					gut = tab[i]
					break
			if gut == INF:
				continue
			var tief := -INF
			for i in 25:
				if tab[i] == INF:
					tab[i] = gut
				gut = tab[i]
				tief = maxf(tief, tab[i] * hin)
			var j := 0 if ende == 0 else k.s.size() - 1
			while k.s[j] * hin < tief + BLENDE:
				j += int(hin)
			k.schnitt[ende] = tab
			for o in g.portale:
				var l := k.lage(o)
				if l.z < 0.5 and Tunnels._xz(k.p[int(l.x)]).distance_to(o) < 4.0:
					k.rand[ende] = lerpf(k.s[int(l.x)], k.s[mini(int(l.x) + 1, k.s.size() - 1)], l.x - int(l.x))
			k.set_meta("halle%d" % ende, true)
			var m := tab[12]
			for i in k.s.size():
				k.t[i] = minf(k.t[i], maxf((k.s[i] - m) * hin, 0.0)) if absf(k.s[i] - m) < 150.0 else k.t[i]
			if ende == 0:
				k.von = j
			else:
				k.bis = j


static func bauen(tn: Tunnels, key: String) -> void:
	var g := _holen(key)
	if g == null:
		return
	_sperre.lock()
	_plan.erase(key)
	_sperre.unlock()
	var ks := []
	for k: Tunnels.Kette in tn._ketten:
		for ende in 2:
			if not (k.schnitt[ende] as PackedFloat32Array).is_empty():
				ks.append([k, ende])
				_uebergang(tn, g, k, ende)
	var teile := tn._neu()
	_wand(tn, g, ks, teile)
	_grubenboden(tn, g)
	_fangnetz(tn, g)
	_holm(tn, g, teile["einbau"])
	if key == "408_5656":
		_trennwand(tn, g, teile)
		_sperrflaeche(g, teile["einbau"])
		_nase(tn, g, teile["kappe"])
	_zeichen(tn, g, ks, teile)
	tn._ablegen(teile, null, 1100.0)
	for b: Dictionary in g.holz:
		_holzwand(tn, g, b)
	# Das Höhenraster mittelt an der Wand auf einem Meter zwischen oben und Fahrbahn: Wer dicht dahinter ging, hing auf halber Höhe in der Mauer
	for i in g.pg.size() - 1:
		var band := PackedVector2Array([g.pg[i], g.pg[i + 1]])
		for j: int in [i + 1, i]:
			band.append(g.pg[j] + (g.aus[maxi(j - 1, 0)] + g.aus[mini(j, g.aus.size() - 1)]).normalized() * 2.0)
		tn._auflagen.append([band, func(q: Vector2) -> float: return g.hinten(g.wand(q).y)])
	var weit: Array = Geometry2D.offset_polygon(g.pg, 1.3)
	if not weit.is_empty():
		# Vor den Wänden entfällt das Gelände ganz, weiter innen nur, was mehr als 0,3 m übersteht: Bord und Belag der Mittelinsel bleiben
		tn._zonen.append([weit[0], func(q: Vector2) -> float: return g.grund(q) + (0.15 if g.wand(q).x > INSEL else 0.0),
			func(q: Vector2) -> float: return 30.0 if g.wand(q).x > INSEL else 9.0])
	_schatten(tn, g, ks)


## Anfang der Röhre: derselbe Querschnitt, an der gebogenen Wand schräg abgeschnitten. Jede Querlage beginnt dort, wo ihre Wand steht
static func _uebergang(tn: Tunnels, g: Grube, k: Tunnels.Kette, ende: int) -> void:
	var teile := tn._neu()
	var ab := k.von if ende == 0 else k.bis
	var sx := k.s[ab]
	for st: Array in tn._querschnitt(k):
		var nz: Tunnels.Netz = teile[st[0]]
		var q0: float = st[1]
		var q1: float = st[3]
		var tl := PackedFloat32Array()
		for z in maxi(1, ceili(absf(q1 - q0) / 0.6)) + 1:
			tl.append(float(z) / maxi(1, ceili(absf(q1 - q0) / 0.6)))
		if absf(q1 - q0) > 0.5:
			for v in g.pg:                                 # an jedem Knick der Wand eine Stützstelle, sonst klafft dort ein Spalt zum Sturz
				var l := k.lage(v)
				var f := (l.y - q0) / (q1 - q0)
				if f > 0.004 and f < 0.996 and l.z < 0.5 and absf(lerpf(k.s[int(l.x)], k.s[mini(int(l.x) + 1, k.s.size() - 1)], l.x - int(l.x)) - k.beginn(ende, l.y)) < 1.5:
					tl.append(f)
			tl.sort()
		var zahl := tl.size() - 1
		var no: Vector2 = st[5]
		var i0 := nz.v.size()
		for z in zahl + 1:
			var f := tl[z]
			var q := lerpf(q0, q1, f)
			var h := lerpf(st[2], st[4], f)
			var xa := _schnitt(g, k, ende, q)
			if xa == INF:
				xa = k.beginn(ende, q)
			var platte := String(st[0]) == "fahrbahn"
			if platte:
				# Die Bodenkarte endet unscharf, am Rand schien Rasen durch. In Löbtau läuft die Wand 8 m neben der Einfahrt her
				var vorlauf := 1.5
				if g.key == "408_5654" and ende == 0:
					vorlauf += 7.0 * (1.0 - smoothstep(0.1, 1.2, q - k.cl))
				xa -= vorlauf if ende == 0 else -vorlauf
			for j in REIHEN + 1:
				var x := lerpf(xa, sx, float(j) / REIHEN)
				var b := k.bei(x)
				nz.punkt((b[0] as Vector3) + (b[1] as Vector3) * q + Vector3(0, h if j > 0 or not platte else 0.004, 0), (b[1] as Vector3) * no.x + Vector3(0, no.y, 0), Vector2(x, lerpf(st[7], st[8], f)),
					Vector2(q, h), Tunnels._farbe(no.x, no.y, k.t[ab] * j / REIHEN, 0.36 * (1.0 - smoothstep(0.0, 1.0, float(j) / REIHEN))))
		for z in zahl:
			for j in REIHEN:
				var a := i0 + z * (REIHEN + 1) + j
				var c := a + REIHEN + 1
				nz.flaeche(a, a + 1, c + 1, c)
				tn._quad(nz.v[a], nz.v[a + 1], nz.v[c + 1], nz.v[c])
	# Boden über dem schrägen Anfang: Das Kollisionsraster ist im Tunnelband abgesenkt
	var breit := k.w * 0.5 + 2.6
	var felder := ceili(breit * 2.0)
	for z in felder:
		var e := []
		for v: int in [z, z + 1]:
			var q := lerpf(-breit, breit, float(v) / felder)
			var xa := k.beginn(ende, q)
			for j in 9:
				var b := k.bei(lerpf(xa, sx, j / 8.0))
				var o: Vector3 = b[0] + b[1] * q
				# An der Wand mittelt das Höhenraster zwischen Grube und Oberfläche, der Deckel hing dort unsichtbar in der Einfahrt
				var w := g.wand(Tunnels._xz(o))
				o.y = maxf(g.hinten(w.y) if w.x > -2.0 else tn.terrain.height_at(o.x, o.z), (b[0] as Vector3).y + k.h + 0.05)
				e.append(o)
		for j in 8:
			var m: Vector3 = (e[j] + e[j + 10]) * 0.5
			if g.wand(Tunnels._xz(m)).x < 0.3:
				tn._lid.append_array(PackedVector3Array([e[j], e[j + 1], e[j + 10], e[j], e[j + 10], e[j + 9]]))
	var x0 := k.beginn(ende, 0.0)
	for q: float in [k.ql, k.qr]:
		x0 = minf(x0, k.beginn(ende, q)) if ende == 0 else maxf(x0, k.beginn(ende, q))
	x0 = minf(x0, k.rand[0]) if ende == 0 else maxf(x0, k.rand[1])
	tn._einbauten(k, minf(x0, sx), maxf(x0, sx), teile)
	tn._ablegen(teile, k, 1100.0)
	# Geländeausschnitt des schrägen Stücks
	var pg := PackedVector2Array()
	for i in 13:
		var q := lerpf(k.ql - 0.3, k.qr + 0.3, i / 12.0)
		var b := k.bei(k.beginn(ende, q))
		pg.append(Tunnels._xz(b[0] + b[1] * q))
	for q: float in [k.qr + 0.3, k.ql - 0.3]:
		var b := k.bei(sx + (1.5 if ende == 0 else -1.5))
		pg.append(Tunnels._xz(b[0] + b[1] * q))
	tn._zonen.append([pg, func(q: Vector2) -> float: return k.hoehe(k.lage(q).x), k.h + 0.03])


## Schattenwerfer hinter Wänden und Decke. Die sichtbaren Flächen sind einfach, an ihrem Fuß und in den Vouten schien die Sonne deshalb als
## heller Strich durch: Der Schatten beginnt immer ein Stück hinter der Fläche, die ihn wirft
static func _schatten(tn: Tunnels, g: Grube, ks: Array) -> void:
	var nz := Tunnels.Netz.new()
	var viereck := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
		var i0 := nz.v.size()
		for v: Vector3 in [a, b, c, d]:
			nz.punkt(v, Vector3.UP, Vector2.ZERO, Vector2.ZERO, Color.WHITE)
		# in beiden Umlaufrichtungen: Reine Schattenwerfer kennen kein DOUBLE_SIDED
		nz.ix.append_array(PackedInt32Array([i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3, i0, i0 + 2, i0 + 1, i0, i0 + 3, i0 + 2]))
	for i in g.pg.size() - 1:
		var zahl := maxi(1, ceili(g.pg[i].distance_to(g.pg[i + 1]) / 2.0))
		for j in zahl:
			var e := []
			for f: float in [float(j) / zahl, float(j + 1) / zahl]:
				var q := g.pg[i].lerp(g.pg[i + 1], f)
				var s := lerpf(g.weg[i], g.weg[i + 1], f)
				var unten := g.grund(q) - 0.6
				for k: Array in ks:
					if _offen(k[0], k[1], g.pg[i].lerp(g.pg[i + 1], (j + 0.5) / zahl)):
						unten = _sturz(k[0], q) + 0.02
				var o := q + g.aus[i] * (DICK - 0.03)
				e.append(Vector3(o.x, g.hinten(s) + 0.1, o.y))
				e.append(Vector3(o.x, minf(unten, g.hinten(s)), o.y))
			viereck.call(e[0], e[2], e[3], e[1])
	for z: Array in ks:
		var k: Tunnels.Kette = z[0]
		var ende: int = z[1]
		var hin := 1.0 if ende == 0 else -1.0
		var tief := (k.s[k.von] if ende == 0 else k.s[k.bis]) + hin * 45.0
		var profil := [Vector2(k.ql - 0.3, -0.6), Vector2(k.ql - 0.3, k.h + 0.3)]
		for i in range(1, 8):
			profil.append(Vector2(lerpf(k.ql, k.qr, i / 8.0), k.h + 0.3))
		profil.append_array([Vector2(k.qr + 0.3, k.h + 0.3), Vector2(k.qr + 0.3, -0.6)])
		for i in profil.size() - 1:
			var alt := []
			for j in 13:
				var jetzt := []
				for v: Vector2 in [profil[i], profil[i + 1]]:
					var o := k.bei(lerpf(k.beginn(ende, v.x) + hin * 0.3, tief, j / 12.0))
					jetzt.append((o[0] as Vector3) + (o[1] as Vector3) * v.x + Vector3(0, v.y, 0))
				if j > 0:
					viereck.call(alt[0], jetzt[0], jetzt[1], alt[1])
				alt = jetzt
	var m := ArrayMesh.new()
	nz.in_netz(m, tn._mat("beton"))
	var mi := MeshInstance3D.new()
	mi.name = "Tunnelschatten"
	mi.mesh = m
	mi.layers = Tunnels.EBENE
	mi.visibility_range_end = 400.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	tn.add_child(mi)


## Außenwand als Band: unten die Fahrbahn oder der Sturz über einer Öffnung, oben die Krone
static func _wand(tn: Tunnels, g: Grube, ks: Array, teile: Dictionary) -> void:
	var nz: Tunnels.Netz = teile["beton"]
	var ka: Tunnels.Netz = teile["kappe"]
	var lauf := PackedVector3Array()
	var ri := PackedVector3Array()
	var lauf_s := 0.0
	var n := g.pg.size()
	for i in n - 1:
		var a := g.pg[i]
		var b := g.pg[i + 1]
		var l := a.distance_to(b)
		var na := g.aus[i]
		var nb := na
		var knick := i > 0 and g.aus[i - 1].dot(na) < 0.80
		if i > 0 and not knick:
			na = (na + g.aus[i - 1]).normalized()
		if i < n - 2 and g.aus[i + 1].dot(nb) >= 0.80:
			nb = (nb + g.aus[i + 1]).normalized()
		if knick and lauf.size() > 1:
			tn._krone(teile, lauf, Vector3.ZERO, DICK, lauf_s, false, ri)
			lauf = PackedVector3Array()
			ri = PackedVector3Array()
		if lauf.is_empty():
			lauf_s = g.weg[i]
		# Teilpunkte: alle 1,2 m, dazu die Kanten der Öffnungen und ihrer Vouten
		var tl := PackedFloat32Array()
		var zahl := maxi(1, ceili(l / 1.2))
		for j in zahl + 1:
			tl.append(float(j) / zahl)
		for e: Array in ks:
			var k: Tunnels.Kette = e[0]
			var alt := k.lage(a).y
			var fein := ceili(l / 0.25)
			for j in range(1, fein + 1):
				var jetzt := k.lage(a.lerp(b, float(j) / fein)).y
				for v: float in [k.ql, k.ql + 0.35, k.qr - 0.35, k.qr]:
					if (alt - v) * (jetzt - v) < 0.0:
						tl.append((j - 1 + (v - alt) / (jetzt - alt)) / fein)
				alt = jetzt
		tl.sort()
		for j in tl.size() - 1:
			if (tl[j + 1] - tl[j]) * l < 0.004:
				continue
			var qa := a.lerp(b, tl[j])
			var qb := a.lerp(b, tl[j + 1])
			var sa := g.weg[i] + l * tl[j]
			var sb := g.weg[i] + l * tl[j + 1]
			var ra := na.lerp(nb, tl[j]).normalized()
			var rb := na.lerp(nb, tl[j + 1]).normalized()
			var oa := Vector3(qa.x, g.krone(sa), qa.y)
			var ob := Vector3(qb.x, g.krone(sb), qb.y)
			if lauf.is_empty():
				lauf.append(oa)
				ri.append(Vector3(ra.x, 0, ra.y))
			lauf.append(ob)
			ri.append(Vector3(rb.x, 0, rb.y))
			var sturz: Tunnels.Kette = null
			for e: Array in ks:
				if _offen(e[0], e[1], (qa + qb) * 0.5):
					sturz = e[0]
			var ua := Vector3(qa.x, (g.grund(qa) - 0.6) if sturz == null else _sturz(sturz, qa), qa.y)
			var ub := Vector3(qb.x, (g.grund(qb) - 0.6) if sturz == null else _sturz(sturz, qb), qb.y)
			_flaeche(nz, oa, ob, ua, ub, -ra, -rb, sa, sb)
			var deck := Vector3(0, PLATTE, 0)
			tn._quad(oa + deck, ob + deck, ub, ua)
			# Rückseite der Brüstung
			var da := Vector3(ra.x, 0, ra.y) * DICK
			var db := Vector3(rb.x, 0, rb.y) * DICK
			var ha := Vector3(qa.x, g.hinten(sa) - 0.5, qa.y) + da
			var hb := Vector3(qb.x, g.hinten(sb) - 0.5, qb.y) + db
			_flaeche(nz, oa + da, ob + db, ha, hb, ra, rb, sa, sb)
			tn._quad(oa + da + deck, ob + db + deck, hb, ha)
			# Oberseite: Zwischen Vorder- und Rückseite blieb ein Schacht offen, in den man von oben hineinfiel
			tn._quad(oa + deck, ob + deck, ob + db + deck, oa + da + deck)
			if knick and j == 0:
				var dv := Vector3(g.aus[i - 1].x, 0, g.aus[i - 1].y) * DICK          # Zwickel an scharfen Ecken
				tn._faces.append_array(PackedVector3Array([oa + deck, oa + dv + deck, oa + da + deck]))
				tn._quad(oa + dv + deck, oa + da + deck, ha, Vector3(oa.x, ha.y, oa.z) + dv)
			if sturz == null:
				_bord(tn, g, ks, ka, qa, qb, ra, rb, sa, sb)
			_streifen(tn, g, qa, qb, ra, rb, sa, sb)
	if lauf.size() > 1:
		tn._krone(teile, lauf, Vector3.ZERO, DICK, lauf_s, false, ri)
	# Stirnflächen an den beiden freien Enden
	for ende in 2:
		var s := 0.0 if ende == 0 else g.laenge()
		var q := g.pg[0 if ende == 0 else n - 1]
		var no := g.aus[0 if ende == 0 else n - 2]
		var o := Vector3(q.x, g.krone(s), q.y)
		var u := Vector3(q.x, minf(g.grund(q), g.hinten(s)) - 0.5, q.y)
		var d := Vector3(no.x, 0, no.y) * DICK
		var hin := (g.pg[0] - g.pg[1] if ende == 0 else g.pg[n - 1] - g.pg[n - 2]).normalized()
		_flaeche(nz, o, o + d, u, u + d, hin, hin, 0.0, DICK)
		tn._quad(o, o + d, u + d, u)


static func _offen(k: Tunnels.Kette, ende: int, q: Vector2) -> bool:
	var l := k.lage(q)
	if l.y <= k.ql or l.y >= k.qr or l.x <= 0.0 or l.x >= k.p.size() - 1.001:
		return false
	var i := clampi(int(l.x), 0, k.s.size() - 2)
	return absf(lerpf(k.s[i], k.s[i + 1], l.x - i) - k.beginn(ende, l.y)) < 1.2


static func _sturz(k: Tunnels.Kette, q: Vector2) -> float:
	var l := k.lage(q)
	return k.hoehe(l.x) + k.h - clampf(0.35 - minf(l.y - k.ql, k.qr - l.y), 0.0, 0.35)


static func _flaeche(nz: Tunnels.Netz, oa: Vector3, ob: Vector3, ua: Vector3, ub: Vector3, na: Vector2, nb: Vector2, sa: float, sb: float) -> void:
	## Beton mit den Koordinaten von BridgeParts.concrete: UV.x Abstand zur Oberkante, UV2.x Strecke
	var i0 := nz.v.size()
	for e: Array in [[oa, na, sa, 0.0], [ob, nb, sb, 0.0], [ub, nb, sb, ob.y - ub.y], [ua, na, sa, oa.y - ua.y]]:
		nz.punkt(e[0], Vector3((e[1] as Vector2).x, 0, (e[1] as Vector2).y), Vector2(e[3], 0.0), Vector2(e[2], 1.0), Color(0.5, 0.5, 0, 0))
	nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)


## Schrammbord am Wandfuß. Vor den Öffnungen läuft er an der Kappe der Röhre aus, statt in den Fahrstreifen zu ragen
static func _bord(tn: Tunnels, g: Grube, ks: Array, ka: Tunnels.Netz, qa: Vector2, qb: Vector2, ra: Vector2, rb: Vector2, sa: float, sb: float) -> void:
	var o := []
	for e: Array in [[qa, ra], [qb, rb]]:
		var b := KAPPE
		for z in 7:
			var q: Vector2 = e[0] - e[1] * KAPPE * z / 6.0
			var frei := true
			for f: Array in ks:
				var l := (f[0] as Tunnels.Kette).lage(q)
				if l.y > (f[0] as Tunnels.Kette).cl and l.y < (f[0] as Tunnels.Kette).cr and l.x > 0.0:
					frei = false
			if not frei:
				b = KAPPE * maxi(z - 1, 0) / 6.0
				break
		var q1: Vector2 = e[0] - e[1] * b
		o.append([Vector3(e[0].x, g.grund(e[0]) + Tunnels.BORD, e[0].y), Vector3(q1.x, g.grund(q1) + Tunnels.BORD, q1.y), b])
	if float(o[0][2]) + float(o[1][2]) < 0.05:
		return
	var tief := Vector3(0, -0.22, 0)
	var wa: Vector3 = o[0][0]
	var wb: Vector3 = o[1][0]
	var va: Vector3 = o[0][1]
	var vb: Vector3 = o[1][1]
	ka.viereck([va, vb, wb, wa], Vector3.UP, [Vector2(sa, 0), Vector2(sb, 0), Vector2(sb, o[1][2]), Vector2(sa, o[0][2])], Vector2(0, Tunnels.BORD), Tunnels._farbe(0, 1, 0, 1.0))
	var no := -(ra + rb).normalized()
	ka.viereck([va, vb, vb + tief, va + tief], Vector3(no.x, 0, no.y), [Vector2(sa, 0), Vector2(sb, 0), Vector2(sb, 0.2), Vector2(sa, 0.2)], Vector2(0, 0.1), Tunnels._farbe(1, 0, 0, 1.0))
	tn._quad(va, vb, wb, wa)
	var an := Vector3(no.x * 0.08, 0, no.y * 0.08)
	tn._quad(va, vb, vb + tief + an, va + tief + an)


## g: Boden der Grube. Abseits der Wände liegt er knapp unter dem Gelände, das dort sichtbar bleibt. Die Kollision folgt der Fahrbahn
static func _dreieck(tn: Tunnels, a: Vector3, b: Vector3, c: Vector3, g: Grube = null) -> void:
	tn._faces.append_array(PackedVector3Array([a, b, c]))
	var e := PackedVector3Array([a, c, b] if (b - a).cross(c - a).y > 0.0 else [a, b, c])
	if g != null:
		for i in 3:
			e[i].y -= 0.04 * smoothstep(INSEL - 1.0, INSEL + 0.4, g.wand(Tunnels._xz(e[i])).x)
	tn._belag.append_array(e)


## Streifen hinter der Wand im Material des Geländes: Das Raster kann nicht senkrecht springen und fällt dort schon vor der Wand ab
static func _streifen(tn: Tunnels, g: Grube, qa: Vector2, qb: Vector2, ra: Vector2, rb: Vector2, sa: float, sb: float) -> void:
	var e := []
	for v: Array in [[qa, ra, sa], [qb, rb, sb]]:
		for a: Vector2 in [Vector2(DICK - 0.08, 0.02), Vector2(1.6, 0.02), Vector2(2.35, -0.05)]:
			var q: Vector2 = v[0] + v[1] * a.x
			var y := g.hinten(v[2])
			if a.x > 1.0:
				y = lerpf(y, tn.terrain.height_at(q.x, q.y), clampf((a.x - 1.0) * 0.8, 0.0, 1.0))
			e.append(Vector3(q.x, y + a.y, q.y))
	for i in 2:
		_dreieck(tn, e[i], e[i + 1], e[i + 4])
		_dreieck(tn, e[i], e[i + 4], e[i + 3])


## Fahrbahn der Grube als eigenes Netz im Material des Geländes. Das Gelände selbst entfällt dort ganz (_zonen), denn seine groben Fernstufen
## steigen schon mehrere Meter vor der Wand an und ließen gezackte Löcher stehen
static func _grubenboden(tn: Tunnels, g: Grube) -> void:
	var t := tn.terrain
	var pg := g.pg.duplicate()
	pg.append(g.pg[g.pg.size() - 1] + g.tor * 3.0)
	pg.append(g.pg[0] + g.tor * 3.0)
	var weit: Array = Geometry2D.offset_polygon(pg, 0.12)
	if not weit.is_empty():
		pg = weit[0]
	var box := Rect2(pg[0], Vector2.ZERO)
	for q in pg:
		box = box.expand(q)
	var o := t.center - Vector2(1000.0, 1000.0)
	var c0 := Vector2i(int(box.position.x - o.x) - 1, int(box.position.y - o.y) - 1)
	var br := int(box.size.x) + 4
	var ho := int(box.size.y) + 4
	var y := PackedFloat32Array()
	var innen := PackedByteArray()
	for r in ho:
		for c in br:
			var q := o + Vector2(c0.x + c + 0.5, c0.y + r + 0.5)
			var d := g.wand(q).x
			var drin := Geometry2D.is_point_in_polygon(q, pg)
			innen.append(1 if drin else 0)
			var tor := (q - g.pg[0]).dot(g.tor)
			if d < -3.0 and not drin:
				y.append(0.0)
			elif tor > -1.0:
				y.append(t.ground_at(q.x, q.y))
			else:
				y.append(lerpf(g.grund(q), t.ground_at(q.x, q.y), smoothstep(1.4, 2.4, d)))
	for r in ho - 1:
		for c in br - 1:
			var i := r * br + c
			var zahl := innen[i] + innen[i + 1] + innen[i + br] + innen[i + br + 1]
			var a := o + Vector2(c0.x + c + 0.5, c0.y + r + 0.5)
			var h := [y[i], y[i + 1], y[i + br + 1], y[i + br]]
			if zahl == 4:
				var e := [Vector3(a.x, h[0], a.y), Vector3(a.x + 1.0, h[1], a.y), Vector3(a.x + 1.0, h[2], a.y + 1.0), Vector3(a.x, h[3], a.y + 1.0)]
				_dreieck(tn, e[0], e[1], e[2], g)
				_dreieck(tn, e[0], e[2], e[3], g)
				continue
			if zahl == 0 and absf(g.wand(a + Vector2(0.5, 0.5)).x) > 1.0:
				continue
			for st: PackedVector2Array in Geometry2D.intersect_polygons(PackedVector2Array([a, a + Vector2(1, 0), a + Vector2(1, 1), a + Vector2(0, 1)]), pg):
				var tri := Geometry2D.triangulate_polygon(st)
				var e := PackedVector3Array()
				for q in st:
					e.append(Vector3(q.x, g.grund(q) if (q - g.pg[0]).dot(g.tor) < -1.0 else t.ground_at(q.x, q.y), q.y))
				for f in range(0, tri.size(), 3):
					_dreieck(tn, e[tri[f]], e[tri[f + 1]], e[tri[f + 2]], g)


## Zweite Lage Kollision knapp unter der sichtbaren Oberfläche. Das Kollisionsraster ist über den Röhren und hinter den Wänden bis auf die
## Fahrbahn abgesenkt, Deckel und Streifen ersetzen es. Zwischen ihnen blieben schmale Spalte, hinter der Wand in Löbtau lag ein ganzes Band
## zu tief, durch einen fiel man bis in den Tunnel. Das Netz reicht ohne Fuge bis unter die Wandkrone
static func _fangnetz(tn: Tunnels, g: Grube) -> void:
	var t := tn.terrain
	var o := t.center - Vector2(1000.0, 1000.0) + Vector2(0.5, 0.5)       # Stützpunkte des sichtbaren Geländes
	var umriss := Rect2(g.pg[0], Vector2.ZERO)
	for q in g.pg:
		umriss = umriss.expand(q)
	umriss = umriss.grow(9.0)
	var felder := {}                                    # Feld -> Abschnitte der Röhren darunter: [Kette, von, bis]
	for k: Tunnels.Kette in tn._ketten:
		if k.stil != "bram":
			continue
		var n := k.p.size()
		for i in n - 2:
			# unter der Fahrbahn, um eine halbe Länge versetzt: Strahlen und Räder treffen sonst genau auf die Fugen
			tn._quad((k.ort(i, k.ql, -0.06) + k.ort(i + 1, k.ql, -0.06)) * 0.5, (k.ort(i + 1, k.ql, -0.06) + k.ort(i + 2, k.ql, -0.06)) * 0.5,
				(k.ort(i + 1, k.qr, -0.06) + k.ort(i + 2, k.qr, -0.06)) * 0.5, (k.ort(i, k.qr, -0.06) + k.ort(i + 1, k.qr, -0.06)) * 0.5)
		var halb := k.w * 0.5 + 5.0
		for i in range(0, n - 1, 10):
			var j := mini(i + 10, n - 1)
			var a := Tunnels._xz(k.p[i])
			var b := Tunnels._xz(k.p[j])
			var box := Rect2(a, Vector2.ZERO).expand(b).grow(halb)
			for r in range(maxi(int(box.position.y - o.y), 0), mini(int(box.end.y - o.y) + 2, 1999)):
				for c in range(maxi(int(box.position.x - o.x), 0), mini(int(box.end.x - o.x) + 2, 1999)):
					var q := o + Vector2(c + 0.5, r + 0.5)
					if q.distance_squared_to(Geometry2D.get_closest_point_to_segment(q, a, b)) > halb * halb or umriss.has_point(q) and g.wand(q).x > 1.0:
						continue
					var f := Vector2i(c, r)
					if not felder.has(f):
						felder[f] = []
					(felder[f] as Array).append([k, maxi(i - 1, 0), mini(j + 1, n - 1)])
	for r in range(maxi(int(umriss.position.y - o.y), 0), mini(int(umriss.end.y - o.y) + 1, 1999)):
		for c in range(maxi(int(umriss.position.x - o.x), 0), mini(int(umriss.end.x - o.x) + 1, 1999)):
			var q := o + Vector2(c + 0.5, r + 0.5)
			var f := Vector2i(c, r)
			if felder.has(f) or (q - g.pg[0]).dot(g.tor) > -1.5:
				continue
			var w := g.wand(q).x
			if w < 1.0 and w > -8.0:
				felder[f] = []
	var hoehen := {}                                    # Stützpunkt -> [Höhe, Abstand zur Wand]
	for f: Vector2i in felder:
		var ecken := PackedVector2Array()
		var netz := PackedVector3Array()
		var nah := false
		for d: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
			var q := o + Vector2(f + d)
			if not hoehen.has(f + d):
				hoehen[f + d] = _netzhoehe(t, g, q, umriss)
			var h: Vector2 = hoehen[f + d]
			ecken.append(q)
			netz.append(Vector3(q.x, h.x, q.y))
			nah = nah or h.y > -1.5
		if nah:
			# an der Wand in 0,25 m feinen Stücken, nur was ganz dahinter liegt: So endet das Netz immer unter der 0,4 m breiten Krone. In die
			# Grube darf nichts ragen, in der flachen Rampe hinge es in Kopfhöhe
			var fein: Array[Vector3] = []
			var wand := PackedFloat32Array()
			for z in 25:
				var q := ecken[0] + Vector2(z % 5, z / 5) * 0.25
				var h := _netzhoehe(t, g, q, umriss)
				fein.append(Vector3(q.x, h.x, q.y))
				wand.append(h.y)
			for z in 20:
				if z % 5 < 4 and maxf(maxf(wand[z], wand[z + 1]), maxf(wand[z + 5], wand[z + 6])) < -0.02:
					tn._lid.append_array(PackedVector3Array([fein[z], fein[z + 1], fein[z + 6], fein[z], fein[z + 6], fein[z + 5]]))
			continue
		# Wo die Rampe am anderen Ende offen liegt, hinge das Netz sonst in der Fahrbahn
		var frei := true
		for e: Array in felder[f]:
			var k: Tunnels.Kette = e[0]
			var l := k.lage(ecken[0].lerp(ecken[2], 0.5), e[1], e[2])
			if l.y > k.ql - 1.0 and l.y < k.qr + 1.0 and minf(minf(netz[0].y, netz[1].y), minf(netz[2].y, netz[3].y)) < k.hoehe(l.x) + k.h + 0.05:
				frei = false
		if frei:
			tn._lid.append_array(PackedVector3Array([netz[0], netz[1], netz[2], netz[0], netz[2], netz[3]]))


static func _netzhoehe(t: Terrain, g: Grube, q: Vector2, umriss: Rect2) -> Vector2:
	var w := g.wand(q) if umriss.has_point(q) else Vector2(-99.0, 0.0)
	return Vector2((g.hinten(w.y) if w.x > -2.2 and (q - g.pg[0]).dot(g.tor) < 0.0 else t.height_at(q.x, q.y)) - 0.05, w.x)


## Wand zwischen den Fahrbahnen an der Fröbelstraße, 1 m stark. Ihre helle Krone steigt vom Kopf bis zur Krone der Rückwand an
static func _trennwand(tn: Tunnels, g: Grube, teile: Dictionary) -> void:
	var nz: Tunnels.Netz = teile["beton"]
	var ein: Tunnels.Netz = teile["einbau"]
	var linie := PackedVector2Array(MITTE)
	var l0 := linie[0].distance_to(linie[1])
	var l1 := linie[1].distance_to(linie[2])
	var ende := g.krone(g.wand(linie[2]).y)
	var zahl := 22
	var alt := []
	for i in zahl + 1:
		var s := (l0 + l1) * i / zahl
		var q := linie[0].lerp(linie[1], s / l0) if s <= l0 else linie[1].lerp(linie[2], (s - l0) / l1)
		var d := ((linie[1] - linie[0]).normalized()).lerp((linie[2] - linie[1]).normalized(), smoothstep(l0 - 3.0, l0 + 3.0, s)).normalized()
		var re := Vector2(-d.y, d.x) * 0.5
		var y := g.grund(q)
		var jetzt := [q - re, q + re, y - 0.5, lerpf(g.grund(linie[0]) + 0.9, ende, float(i) / zahl), s, re.normalized()]
		if i > 0:
			var oben := []
			for v: Array in [alt, jetzt]:
				for e in 2:
					oben.append(Vector3(v[e].x, v[3], v[e].y))
			for e in 2:
				var no: Vector2 = jetzt[5] * (-1.0 if e == 0 else 1.0)
				var ua := Vector3(oben[e].x, alt[2], oben[e].z)
				var ub := Vector3(oben[e + 2].x, jetzt[2], oben[e + 2].z)
				_flaeche(nz, oben[e], oben[e + 2], ua, ub, no, no, alt[4], s)
				tn._quad(oben[e], oben[e + 2], ub, ua)
			var i0 := ein.v.size()
			for e: int in [0, 1, 3, 2]:
				ein.punkt((oben[e] as Vector3) + Vector3(0, 0.02, 0), Vector3.UP, Vector2(alt[4] if e < 2 else s, e % 2), Vector2(0, 9.0), Tunnels._farbe(0, 1, 0, 1.0))
			ein.faerbe(Color(0.60, 0.60, 0.585, 0.15), 4)
			ein.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
			tn._quad(oben[0], oben[1], oben[3], oben[2])
		else:
			var vor := -d
			var a := Vector3(jetzt[0].x, jetzt[3], jetzt[0].y)
			var b := Vector3(jetzt[1].x, jetzt[3], jetzt[1].y)
			_flaeche(nz, a, b, Vector3(a.x, jetzt[2], a.z), Vector3(b.x, jetzt[2], b.z), vor, vor, 0.0, 1.0)
			tn._quad(a, b, Vector3(b.x, jetzt[2], b.z), Vector3(a.x, jetzt[2], a.z))
		alt = jetzt


## Markierung zwischen dem Kopf der Trennwand und der Mittelinsel: zwei unterbrochene Randlinien, dazwischen kurze Striche (Luftbild 2025)
static func _sperrflaeche(g: Grube, ein: Tunnels.Netz) -> void:
	var a := Vector2(-2138.6, 55.4)
	var b := Vector2(-2168.8, 67.1)
	var l := a.distance_to(b)
	var d := (b - a) / l
	var re := Vector2(-d.y, d.x)
	for reihe: Array in [[-1.35, 0.12, 1.5, 3.0], [1.35, 0.12, 1.5, 3.0], [-0.42, 0.18, 0.5, 1.5], [0.42, 0.18, 0.5, 1.5]]:
		var s := 0.0
		while s + float(reihe[2]) < l:
			var i0 := ein.v.size()
			for e: Vector2 in [Vector2(0, -0.5), Vector2(1, -0.5), Vector2(1, 0.5), Vector2(0, 0.5)]:
				var x := s + e.x * float(reihe[2])
				var q := a + d * x + re * (float(reihe[0]) * lerpf(1.0, 0.5, x / l) + e.y * float(reihe[1]))
				ein.punkt(Vector3(q.x, g.grund(q) + 0.03, q.y), Vector3.UP, Vector2(x, e.y), Vector2(0, 0.03), Tunnels._farbe(0, 1, 0, 1.0))
			ein.faerbe(Color(0.62, 0.62, 0.60, 0.1), 4)
			ein.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
			s += float(reihe[3])


## Gerundeter Kopf der Mittelinsel, daran schließen die Bordsteine der Karte an
static func _nase(tn: Tunnels, g: Grube, ka: Tunnels.Netz) -> void:
	var y := g.grund(NASE)
	var mitte := Vector3(NASE.x, y + 0.13, NASE.y)
	var alt := Vector3.ZERO
	for i in 11:
		var w := lerpf(deg_to_rad(96.0), deg_to_rad(276.0), i / 10.0)
		var o := mitte + Vector3(cos(w), 0, sin(w)) * 1.32
		if i > 0:
			var i0 := ka.v.size()
			for v: Vector3 in [mitte, alt, o]:
				ka.punkt(v, Vector3.UP, Vector2(v.x - mitte.x, v.z - mitte.z), Vector2(0, Tunnels.BORD), Tunnels._farbe(0, 1, 0, 1.0))
			ka.dreieck(i0, i0 + 1, i0 + 2)
			var no := ((alt + o) * 0.5 - mitte).normalized()
			var tief := Vector3(0, -0.22, 0)
			ka.viereck([alt, o, o + tief, alt + tief], no, [Vector2(i, 0), Vector2(i + 0.4, 0), Vector2(i + 0.4, 0.2), Vector2(i, 0.2)], Vector2(0, 0.1), Tunnels._farbe(1, 0, 0, 1.0))
			tn._faces.append_array(PackedVector3Array([mitte, alt, o]))
			tn._quad(alt, o, o + tief + no * 0.1, alt + tief + no * 0.1)
		alt = o


## Querträger über der Südfahrbahn in Löbtau, von einem Stiel an der Betriebsfläche bis auf die Wandkrone (Luftbilder). Was daran hängt, ist
## von oben nicht zu erkennen, angenommen sind die Fahrstreifensignale der Einfahrt
static func _traeger(g: Grube, k: Tunnels.Kette, teile: Dictionary) -> void:
	var ein: Tunnels.Netz = teile["einbau"]
	var ze: Tunnels.Netz = teile["zeichen"]
	var a := Vector2(-2851.3, 280.0)
	var b := Vector2(-2851.8, 289.75)
	var d := Vector3(b.x - a.x, 0, b.y - a.y)
	var l := d.length()
	d /= l
	var vor := Vector3(-1, 0, 0).slide(d).normalized()
	var stahl := Color(0.40, 0.41, 0.41, 0.85)
	var lage := [0.0, 0.0, 9.0, 0.0, d]
	var y := maxf(g.krone(g.wand(b).y) + 0.32, g.grund(Vector2(-2851.6, 285.0)) + 5.3)
	var u := g.grund(a)
	ein.quader(Vector3((a.x + b.x) * 0.5, y, (a.y + b.y) * 0.5), d, Vector3.UP, vor, Vector3(l + 0.2, 0.32, 0.22), stahl, lage)
	ein.quader(Vector3(a.x, (u + y) * 0.5, a.y), d, Vector3.UP, vor, Vector3(0.22, y - u, 0.22), stahl, lage)
	for j in k.spuren.size() - 1:
		var o := k.bei(k.s[0] + 1.2)
		var m: Vector3 = o[0] + o[1] * (k.spuren[j] + k.spuren[j + 1]) * 0.5
		m = Vector3(a.x, y - 0.12, a.y) + d * (m - Vector3(a.x, 0, a.y)).dot(d) + vor * 0.26
		ein.quader(m, d, Vector3.UP, vor, Vector3(0.80, 0.80, 0.26), Color(0.03, 0.03, 0.032, 0.3), lage)
		ze.zeichen(m + vor * 0.135, vor, d, 0.76, 0.76, Tunnels.Netz.PFEIL, 6.0)


## Warnstreifen an der Kante der Einfahrt, an der die Wand in die Fahrbahn schwenkt (Foto 2022), und das Tunnelschild davor
static func _zeichen(tn: Tunnels, g: Grube, ks: Array, teile: Dictionary) -> void:
	var ein: Tunnels.Netz = teile["einbau"]
	var ze: Tunnels.Netz = teile["zeichen"]
	for e: Array in ks:
		var k: Tunnels.Kette = e[0]
		if int(e[1]) != 0:                              # nur Einfahrten
			continue
		if g.key == "408_5654":
			_traeger(g, k, teile)
		var b := k.bei(k.beginn(0, k.qr))
		var re: Vector3 = b[1]
		var hin := Vector3.UP.cross(re)
		var fuss: Vector3 = b[0] + re * (k.qr - 0.02)
		for z in 14:
			var rot := z % 2 == 0
			ein.quader(fuss - hin * 0.12 + Vector3(0, Tunnels.BORD + 0.17 + z * 0.33, 0), re, Vector3.UP, hin, Vector3(0.05, 0.33, 0.30), Color(0.50, 0.03, 0.02, 0.3) if rot else Color(0.62, 0.62, 0.60, 0.3), [0.0, 0.0, 9.0, 0.0, re])
		var v := k.bei(k.s[0] + 1.0)
		var f: Vector3 = v[0] + v[1] * (k.qr + 0.05)
		var w := g.wand(Tunnels._xz(f))
		if w.x < 0.1:
			f -= (v[1] as Vector3) * (0.25 - w.x)
		var m := f + Vector3(0, 2.9, 0)
		ein.quader(f + Vector3(0, 1.65, 0), v[1], Vector3.UP, hin, Vector3(0.076, 3.3, 0.076), Color(0.40, 0.41, 0.41, 0.85), [0.0, 0.0, 9.0, 0.0, v[1]])
		ein.quader(m - hin * 0.05, v[1], Vector3.UP, hin, Vector3(0.80, 0.80, 0.03), Color(0.4, 0.4, 0.4, 0.6), [0.0, 0.0, 9.0, 0.0, v[1]])
		ze.zeichen(m - hin * 0.07, -hin, v[1], 0.80, 0.80, Tunnels.Netz.Z327, 0.05)


# ---------------------------------------------------------------------------------------------------------------- Geländer und Lärmschutzwand

## Rohr auf kurzen Pfosten über der Brüstung (Fotos der Ostseite 2017 und 2022, in Löbtau ebenso angenommen). Die freien Enden der Wände
## tragen keins. Es hält auch die Figur zurück: Wand, Platte und Rohr sind zusammen höher als ihr Sprung
static func _holm(tn: Tunnels, g: Grube, ein: Tunnels.Netz) -> void:
	var farbe := Color(0.53, 0.45, 0.36, 0.60)
	var lagen := PackedFloat32Array()
	var s := 6.0
	while s < g.laenge() - 6.0:
		lagen.append(s)
		s += 1.5
	for w in g.weg:
		if w > 6.0 and w < g.laenge() - 6.0:
			lagen.append(w)
	lagen.sort()
	var vor := []                                       # Ring am letzten Schnitt: [Mitte, quer, Strecke]
	for w in lagen:
		if not vor.is_empty() and w - float(vor[2]) < 0.05:
			continue
		var q := g.punkt(w)
		var no := (g.normale(maxf(w - 0.02, 0.0)) + g.normale(w + 0.02)).normalized()
		var r := Vector3(no.x, 0, no.y)
		var fuss := Vector3(q.x, g.krone(w) + PLATTE, q.y) + r * (DICK * 0.5)
		var m := fuss + Vector3(0, 0.34, 0)
		ein.quader(fuss + Vector3(0, 0.15, 0), r, Vector3.UP, r.cross(Vector3.UP), Vector3(0.05, 0.34, 0.05), farbe, [w, 0.0, 9.0, 0.0, r])
		if not vor.is_empty():
			var i0 := ein.v.size()
			for e: Array in [[vor[0], vor[1], vor[2]], [m, r, w]]:
				for k in 9:
					var u := TAU * k / 8.0
					var nr := (e[1] as Vector3) * cos(u) + Vector3.UP * sin(u)
					ein.punkt((e[0] as Vector3) + nr * 0.06, nr, Vector2(e[2], u * 0.06), Vector2(0.0, 9.0), Color(cos(u) * 0.5 + 0.5, sin(u) * 0.5 + 0.5, 1.0, 0.0))
					ein.faerbe(farbe, 1)
			for k in 8:
				ein.flaeche(i0 + k, i0 + k + 1, i0 + k + 10, i0 + k + 9)
			var hoch := Vector3(0, 0.40, 0)
			tn._quad((vor[0] as Vector3) - Vector3(0, 0.34, 0), fuss, fuss + hoch, (vor[0] as Vector3) - Vector3(0, 0.34, 0) + hoch)
		vor = [m, r, w]


## Die Wände an der Fröbelstraße führt die Karte als Holz, walls.gd kennt dafür nur glatten Putz. vor() merkt sie sich, wege() nimmt sie kurz
## vor walls.gd aus der Karte: Bis dahin zählen sie dort als Hindernis für Fußwege
static func _ist_holz(b: Dictionary, key: String) -> bool:
	if b["kind"] != "wall" or b.get("mat", "") != "wood" or b.get("bridge", false):
		return false
	return (b["pts"] as Array).any(func(q: Array) -> bool: return Vector2(q[0], q[1]).distance_to(GRUBEN[key][0]) < 260.0)


## Lärmschutzwand zwischen Abfahrt und Kleingärten nach Foto von 2017: senkrechte, grau verwitterte Bretter zwischen dunklen Stahlpfosten,
## Betonsockel, dünne Abdeckung aus Blech. Höhe aus der Karte (2,0 m)
static func _holzwand(tn: Tunnels, g: Grube, b: Dictionary) -> void:
	var hoehe := float(b["h"]) if b.get("h") != null else 2.0
	var roh: Array = b["pts"]
	var punkte := PackedVector2Array()
	for i in roh.size() - 1:
		var a := Vector2(roh[i][0], roh[i][1])
		var c := Vector2(roh[i + 1][0], roh[i + 1][1])
		var n := maxi(1, roundi(a.distance_to(c) / 4.0))
		for k in n:
			punkte.append(a.lerp(c, float(k) / n))
	punkte.append(Vector2(roh[-1][0], roh[-1][1]))
	var y := PackedFloat32Array()
	for q in punkte:
		y.append(tn.terrain.height_at(q.x, q.y))
	var mitte := (g.pg[0] + g.pg[g.pg.size() - 1]) * 0.5
	var bretter := Tunnels.Netz.new()
	var teile := tn._neu()
	var ein: Tunnels.Netz = teile["einbau"]
	for i in punkte.size():
		var ist := i < punkte.size() - 1
		var a := punkte[i]
		var c := punkte[i + 1] if ist else punkte[i - 1]
		var l := a.distance_to(c)
		if l < 0.05:
			continue
		var d2 := (c - a) / l * (1.0 if ist else -1.0)
		var d := Vector3(d2.x, 0, d2.y)
		var no := Vector3(-d2.y, 0, d2.x)
		if (mitte - a).dot(Vector2(no.x, no.z)) < 0.0:
			no = -no
		var lage := [i * 4.0, 0.0, 9.0, 0.0, no]
		ein.quader(Vector3(a.x, y[i] + hoehe * 0.5 - 0.1, a.y), no, Vector3.UP, d, Vector3(0.20, hoehe + 0.3, 0.14), Color(0.085, 0.075, 0.066, 0.70), lage)
		if ist:
			var steig := Vector3(0, y[i + 1] - y[i], 0)
			var o := Vector3(a.x, y[i], a.y)
			var mit := o + d * (l * 0.5) + steig * 0.5
			var schraeg := (d * l + steig).normalized()
			ein.quader(mit + Vector3(0, 0.10, 0), no, Vector3.UP, schraeg, Vector3(0.10, 0.50, l), Color(0.33, 0.32, 0.30, 0.95), lage)
			ein.quader(mit + Vector3(0, hoehe, 0), no, Vector3.UP, schraeg, Vector3(0.15, 0.045, l), Color(0.56, 0.57, 0.57, 0.45), lage)
			var zahl := maxi(1, roundi(l / 0.19))
			for k in zahl:
				# jedes zweite Brett liegt auf seinen Nachbarn auf
				var vorn := 0.055 if k % 2 == 0 else 0.030
				var x0 := l * k / zahl
				var x1 := l * (k + 1) / zahl
				var f0 := o + d * x0 + steig * (x0 / l) + no * vorn
				var f1 := o + d * x1 + steig * (x1 / l) + no * vorn
				var unten := Vector3(0, 0.34, 0)
				var oben := Vector3(0, hoehe - 0.02, 0)
				var v := fposmod(k * 0.731 + i * 1.37, 5.0)
				bretter.viereck([f0 + unten, f1 + unten, f1 + oben, f0 + oben], no, [Vector2(0.34, v), Vector2(0.34, v + 0.19), Vector2(hoehe, v + 0.19), Vector2(hoehe, v)], Vector2.ZERO, Color.WHITE)
				if k % 2 == 0:
					var tief := no * -0.03
					for e: Array in [[f0, -d], [f1, d]]:
						bretter.viereck([(e[0] as Vector3) + unten, (e[0] as Vector3) + unten + tief, (e[0] as Vector3) + oben + tief, (e[0] as Vector3) + oben], e[1],
							[Vector2(0.34, v), Vector2(0.34, v + 0.03), Vector2(hoehe, v + 0.03), Vector2(hoehe, v)], Vector2.ZERO, Color.WHITE)
			var h0 := o - no * 0.04
			var h1 := h0 + d * l + steig
			bretter.viereck([h0, h1, h1 + Vector3(0, hoehe, 0), h0 + Vector3(0, hoehe, 0)], -no, [Vector2(0, 0), Vector2(0, l), Vector2(hoehe, l), Vector2(hoehe, 0)], Vector2.ZERO, Color.WHITE)
			tn._quad(o - Vector3(0, 0.4, 0), o + d * l + steig - Vector3(0, 0.4, 0), o + d * l + steig + Vector3(0, hoehe, 0), o + Vector3(0, hoehe, 0))
		if (i % 12 == 11 or i == punkte.size() - 1) and not bretter.leer():
			var m := ArrayMesh.new()
			bretter.in_netz(m, load("res://assets/materials/bridge_wood_timber.tres"))
			var mi := MeshInstance3D.new()
			mi.name = "Laermschutz"
			mi.mesh = m
			mi.visibility_range_end = 420.0
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			tn.add_child(mi)
			bretter = Tunnels.Netz.new()
	tn._ablegen(teile, null, 420.0)
	if b.get("h") != null:
		_strauchreihe(tn, punkte, mitte)


## Vor der Wand an der Abfahrt wächst auf ganzer Länge dichtes Gebüsch (Fotos 2017 und 2022, Luftbild 2026). Nur auf offenem Boden, der Gehweg
## bleibt frei
static func _strauchreihe(tn: Tunnels, punkte: PackedVector2Array, mitte: Vector2) -> void:
	if TreeModels._shrub.is_empty():                    # kopflose Prüfungen ohne geladenen Bewuchs
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 408
	var felder := {}
	for i in punkte.size() - 1:
		var d := (punkte[i + 1] - punkte[i])
		var no := Vector2(-d.y, d.x).normalized()
		if (mitte - punkte[i]).dot(no) < 0.0:
			no = -no
		for k in 3:
			for ab: float in [0.9, 2.0]:
				var q := punkte[i] + d * ((k + rng.randf_range(0.2, 0.8)) / 3.0) + no * (ab + rng.randf_range(-0.2, 0.2))
				if q.x < -2240.0 or q.x > -2060.0:      # so weit reichen die Belege
					continue
				var frei := true
				for v: float in [0.0, 0.8]:
					frei = frei and tn.terrain.cover_at(q.x + no.x * v, q.y + no.y * v).b >= 0.5
				if not frei:
					continue
				var art := "strauch_b" if rng.randf() < 0.65 else "strauch_a"
				var s := rng.randf_range(0.95, 1.35) if art == "strauch_b" else rng.randf_range(0.55, 0.78)
				var feld := [floori(q.x / 24.0), art]
				if not felder.has(feld):
					felder[feld] = []
				(felder[feld] as Array).append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.9, 1.1), s)),
					Vector3(q.x, tn.terrain.height_at(q.x, q.y) - 0.06, q.y)))
	for feld: Array in felder:
		GroundCover.add_shrubs(tn, feld[1], felder[feld], 17.0, 260.0, true, true)
