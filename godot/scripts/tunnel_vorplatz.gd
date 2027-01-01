extends RefCounted
## Fahrbahn zwischen der Waldschlößchenbrücke und den Tunnelportalen am Neustädter Kopf.
##
## Die Kartendaten zeichnen hier jede Achse als eigenes Band. Dazwischen blieben Zwickel als Gehweg stehen, ihre Borde liefen schräg durch
## die Einfahrt, und 14 m vor dem Portal schnürten sie die Fahrbahn um 3 m ein. Das Luftbild von 2025 zeigt eine geschlossene Fläche mit
## fast geraden Rändern und einem schmalen Mittelstreifen. Umriss, Achsen und Höhe stehen deshalb hier, bevor terrain.gd daraus Borde,
## Gehwegstreifen und Kollision rechnet. Achsen und "_ohne_bord" zählen zur Prüfsumme des Straßenraums (street_cache.gd): Nur diese
## eine Kachel wird neu gerechnet.

const KACHEL := "414_5656"
## Bordkanten von der Stirnwand zur Brücke. Am Brückenende gilt die Breite des Decks (18,4 m)
const BORD_W := [Vector2(3258.9, -1784.2), Vector2(3259.6, -1782.4), Vector2(3261.7, -1778.6), Vector2(3263.4, -1775.0), Vector2(3265.0, -1770.5), Vector2(3266.4, -1765.0),
	Vector2(3267.5, -1760.0), Vector2(3268.3, -1755.0), Vector2(3268.75, -1751.0), Vector2(3268.85, -1748.0)]
const BORD_O := [Vector2(3289.35, -1784.2), Vector2(3289.2, -1781.5), Vector2(3288.8, -1777.0), Vector2(3288.6, -1771.0), Vector2(3288.35, -1766.0), Vector2(3287.9, -1761.0), Vector2(3287.45, -1756.0), Vector2(3287.2, -1751.5), Vector2(3287.15, -1748.0)]
## Rückkante des Gehwegs links: Fuß der Stützmauer aus der Karte
const MAUER_W := [Vector2(3257.2, -1784.0), Vector2(3257.4, -1781.0), Vector2(3260.0, -1776.5), Vector2(3261.8, -1771.0), Vector2(3262.3, -1765.0), Vector2(3262.6, -1757.0)]
const RUECK_O := 3289.4
## Achsen je Weg: An der Teilung lagen alle drei auf demselben Punkt, die Fahrstreifen sprangen dort um bis zu 3 m zur Seite
const WEGE := {
	28680418: [[3271.2, -1783.4, 2.28], [3271.75, -1779.0, 2.41], [3272.9, -1773.5, 2.55], [3273.65, -1769.4, 2.66]],
	235255130: [[3280.3, -1770.0, 2.65], [3280.7, -1775.0, 2.51], [3281.2, -1784.0, 2.27]],
	132572491: [[3261.7, -1782.8, 2.04], [3264.3, -1779.2, 2.18], [3266.8, -1774.6, 2.38], [3269.0, -1769.4, 2.62]],
	132572488: [[3284.9, -1770.0, 2.63], [3285.5, -1776.0, 2.42], [3285.9, -1783.7, 2.18]],
}
const STIRN := -1783.7
const OBEN := -1762.0            # ab hier liegt die Fahrbahn quer eben
const DECK := -1749.8            # Beginn des Brückendecks
const Y_OBEN := 2.87
const Y_DECK := 3.187            # Fahrbahn am Deckende (assets/models/bruecken/enden.json)


static func vor(city: Dictionary, key: String) -> void:
	## Kartendaten, aufgerufen aus Tile.build nach Underpass.prepare
	# Der Verkehr fährt in den Autobahnröhren auf derselben Aufteilung, die tunnels.gd zeichnet
	for e: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):
		if e.get("tunnel", false) and String(e["cls"]).begins_with("motorway") and not e.has("ab"):
			e["ab"] = Tunnels.mittig(maxi(int(e.get("lanes", 1)), 1), float(e["width"]))
	if key == "414_5658":
		_auseinander(city)
	if not OS.has_environment("DRESDEN_NOTUNNELS"):
		Tunnels.Bramsch.vor(city, key)
	if key != KACHEL or OS.has_environment("DRESDEN_NOTUNNELS"):
		return
	for r: Dictionary in city["roads"]:
		_achse(r, "id")
	for e: Dictionary in (city["graph"] as Dictionary)["edges"]:
		_achse(e, "wid")
	city["_fix"] = (city.get("_fix", []) as Array) + [Belag.new(umriss(), func(z: float) -> float: return _x_bei(MAUER_W, z))]
	# Bordlinien entstehen am Rand der einzelnen Achsbänder. Die äußeren rücken auf den Umriss, was danach noch innen liegt, fällt weg
	var flaeche := umriss()
	city.get_or_add("_fahrbahn", []).append(flaeche)
	city.get_or_add("_ohne_bord", []).append(Geometry2D.offset_polygon(flaeche, -0.25)[0])
	# In den Hallen liegt der Boden des Tunnels, Borde der Karte stünden dort auf dem Dach
	city.get_or_add("_ohne_bord", []).append(PackedVector2Array([Vector2(3254.0, -1783.5), Vector2(3292.0, -1783.5), Vector2(3292.0, -1797.0), Vector2(3254.0, -1797.0)]))
	for k: String in ["lamps", "lamps0"]:
		for q: Array in city.get(k, []):
			if Vector2(q[0], q[1]).distance_to(Vector2(3267.24, -1762.24)) < 0.5:
				q[0] = 3265.0
				q[2] = hoehe(Vector2(3265.0, q[1])) + 0.11
	# Flügelmauer rechts der Einfahrt: heller Beton wie die Stirnwand (Foto der Eröffnung 2013), kein Sandstein
	for b: Dictionary in city.get("barriers", []):
		if String(b["kind"]) == "retaining_wall" and Vector2(b["pts"][0][0], b["pts"][0][1]).distance_to(Vector2(3290.1, -1784.3)) < 1.0:
			b["beton"] = true
	var life: Dictionary = city.get("life", {})
	for q: Array in life.get("signs", []):
		if Vector2(q[2], q[3]).distance_to(Vector2(3265.43, -1773.08)) < 0.5:
			q[2] = 3263.3
	if life.get("litter") is Array:
		life["litter"] = (life["litter"] as Array).filter(func(q: Array) -> bool: return not Geometry2D.is_point_in_polygon(Vector2(q[1], q[2]), flaeche))


static func _achse(r: Dictionary, feld: String) -> void:
	var id := int(r.get(feld, 0))
	if not WEGE.has(id) or (r["pts"] as Array).size() != 2:
		return
	var alt: Array = r["pts"]
	var neu: Array = (WEGE[id] as Array).duplicate(true)
	if Vector2(alt[0][0], alt[0][1]).distance_to(Vector2(neu[0][0], neu[0][1])) > 4.0:
		return
	r["pts"] = neu
	if r.has("len"):
		var l := 0.0
		for i in neu.size() - 1:
			l += Vector2(neu[i][0], neu[i][1]).distance_to(Vector2(neu[i + 1][0], neu[i + 1][1]))
		r["len"] = l


## Flügelmauern der Autobahnportale. Die Karte nennt keinen Baustoff, walls.gd würfelte deshalb je Mauer Ziegel, Sandstein oder Putz und
## führte die Krone jeder Bodenwelle nach. Läuft erst nach den Straßen: Die Mauern gehören zur Prüfsumme des Straßenspeichers
static func mauern(t: Terrain, city: Dictionary) -> void:
	if OS.has_environment("DRESDEN_NOTUNNELS"):
		return
	Tunnels.Bramsch.wege(city, "%d_%d" % [roundi((t.center.x + 410000.0) / 1000.0), roundi((5655200.0 - t.center.y) / 1000.0)])
	# Stützmauern zwischen den Rampen an der Stauffenbergallee: Tunnels._trennwand baut sie als auslaufenden Keil
	var bleibt := []
	for b: Dictionary in city["barriers"]:
		var weg := false
		if b["kind"] == "retaining_wall":
			for q: Array in [b["pts"][0], b["pts"][-1]]:
				weg = weg or Vector2(q[0], q[1]).distance_to(Vector2(3118.5, -2160.3)) < 1.6
		if not weg:
			bleibt.append(b)
	if bleibt.size() < (city["barriers"] as Array).size():
		city["barriers"] = bleibt
	var portale := PackedVector2Array()
	for tn: Dictionary in city.get("tunnels", []):
		if not Tunnels._stil(String(tn.get("name", "")), tn["pts"][0]) in ["berg", "land", "altf"]:
			continue
		for q in ([tn["pts"][0]] if tn.get("p0", false) else []) + ([tn["pts"][-1]] if tn.get("p1", false) else []):
			portale.append(Vector2(q[0], q[1]))
	if portale.is_empty():
		return
	for b: Dictionary in city["barriers"]:
		if not String(b["kind"]) in ["wall", "retaining_wall"] or b.has("top"):
			continue
		var pts: Array = b["pts"]
		var lauf := PackedFloat32Array([0.0])
		var nah := INF
		for i in pts.size():
			var q := Vector2(pts[i][0], pts[i][1])
			for o in portale:
				nah = minf(nah, q.distance_to(o))
			if i > 0:
				lauf.append(lauf[i - 1] + q.distance_to(Vector2(pts[i - 1][0], pts[i - 1][1])))
		var l := lauf[lauf.size() - 1]
		if nah > 13.0 or l < 1.0:
			continue
		if b["kind"] == "wall" and l < 60.0:
			# freistehend: gerade Krone von Ende zu Ende, überall mindestens 1,2 m über dem Boden
			var y := PackedFloat32Array()
			for q: Array in pts:
				y.append(t.height_at(q[0], q[1]))
			var fehlt := 0.0
			var tief := INF
			for i in y.size():
				fehlt = maxf(fehlt, y[i] + 1.2 - lerpf(y[0], y[y.size() - 1], lauf[i] / l) - 1.6)
				tief = minf(tief, y[i])
			var top := []
			for i in y.size():
				top.append(lerpf(y[0], y[y.size() - 1], lauf[i] / l) + 1.6 + fehlt)
			b.merge({"top": top, "bot": tief - 0.6, "thick": 0.45}, true)
			b["kind"] = "retaining_wall"
		b["beton"] = true


## Die Karte führt die beiden Hauptröhren kurz vor dem Brückenkopf bis auf 6,8 m zusammen, gebraucht werden 7,7 m und eine Wand dazwischen:
## Jede Röhre ragte 0,9 m weit in die andere. Beide rücken zu gleichen Teilen auseinander, davor und dahinter über 24 m eingeblendet
static func _auseinander(city: Dictionary) -> void:
	var tl: Array = city.get("tunnels", [])
	if tl.size() < 2:
		return
	var alt := [[], []]
	var neu := [[], []]
	for n in 2:
		for q: Array in tl[n]["pts"]:
			alt[n].append(Vector2(q[0], q[1]))
	for n in 2:
		var a: Array = alt[n]
		var b: Array = alt[1 - n]
		var weg := []
		var fehlt := PackedFloat32Array()
		for p: Vector2 in a:
			var o := Vector2(INF, INF)
			for i in b.size() - 1:
				var c := Geometry2D.get_closest_point_to_segment(p, b[i], b[i + 1])
				if p.distance_squared_to(c) < p.distance_squared_to(o):
					o = c
			weg.append((p - o).normalized())
			fehlt.append(maxf(8.05 - p.distance_to(o), 0.0) * 0.5 if p.distance_to(o) > 4.0 else 0.0)
		for i in a.size():
			var s := 0.0
			for j in range(maxi(i - 12, 0), mini(i + 13, a.size())):
				s = maxf(s, fehlt[j] * (0.5 + 0.5 * cos(PI * absf(j - i) / 12.0)))
			neu[n].append((weg[i] as Vector2) * s)
	for n in 2:
		for i in alt[n].size():
			tl[n]["pts"][i][0] = float(tl[n]["pts"][i][0]) + neu[n][i].x
			tl[n]["pts"][i][1] = float(tl[n]["pts"][i][1]) + neu[n][i].y
	for e: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):
		if not e.get("tunnel", false):
			continue
		for q: Array in e["pts"]:
			for n in 2:
				for i in alt[n].size():
					if (alt[n][i] as Vector2).distance_squared_to(Vector2(q[0], q[1])) < 1.0 and neu[n][i].length_squared() > 1e-6:
						q[0] = float(q[0]) + neu[n][i].x
						q[1] = float(q[1]) + neu[n][i].y
						break


static func umriss() -> PackedVector2Array:
	var pg := PackedVector2Array([Vector2(3258.9, -1790.0), Vector2(3289.35, -1790.0)])
	pg.append_array(PackedVector2Array(BORD_O))
	var w := PackedVector2Array(BORD_W)
	w.reverse()
	pg.append_array(w)
	return pg


static func hoehe(q: Vector2) -> float:
	## Fahrbahnhöhe: an der Stirnwand die der einzelnen Röhren (die Rampen liegen tiefer), bis 20 m davor auf eine Ebene ausgeglichen
	var x := q.x
	var y0 := 2.02
	if x > 3285.9:
		y0 = lerpf(2.18, 2.15, clampf((x - 3285.9) / 4.0, 0.0, 1.0))
	elif x > 3281.2:
		y0 = lerpf(2.27, 2.18, (x - 3281.2) / 4.7)
	elif x > 3271.2:
		y0 = lerpf(2.28, 2.27, (x - 3271.2) / 10.0)
	elif x > 3261.7:
		y0 = lerpf(2.02, 2.28, (x - 3261.7) / 9.5)
	if q.y < OBEN:
		return lerpf(y0, Y_OBEN, clampf((q.y - STIRN) / (OBEN - STIRN), 0.0, 1.0))
	return Y_OBEN + (Y_DECK - Y_OBEN) * (q.y - OBEN) / (DECK - OBEN)


static func _x_bei(linie: Array, z: float) -> float:
	for i in linie.size() - 1:
		if z <= (linie[i + 1] as Vector2).y:
			return lerpf(linie[i].x, linie[i + 1].x, clampf((z - linie[i].y) / (linie[i + 1].y - linie[i].y), 0.0, 1.0))
	return (linie[-1] as Vector2).x


static func boden(t: Terrain, key: String) -> void:
	## Höhen und Kollision, aufgerufen aus Tile.build unmittelbar vor den Straßen. Der Boden unter dem Deckende ist in den Karten-
	## daten um 12 cm abgesenkt, deshalb lag vor der Fahrbahnplatte eine Stufe
	if OS.has_environment("DRESDEN_NOTUNNELS"):
		return
	Tunnels.Bramsch.boden(t, key)
	if key != KACHEL or t.grid_w != 2000:
		return
	var o := t.center - Vector2(1000.0, 1000.0)
	for art in 2:
		# Höhen stehen in der Mitte der Rasterfelder, die Kollision an den Ecken
		var mitte := 0.5 if art == 0 else 0.0
		var breit := 2000 if art == 0 else 2001
		if art == 1 and t._col.size() != 2001 * 2001:
			return
		for r in range(int(STIRN - o.y) - 1, int(DECK - o.y) + 3):
			var z := o.y + r + mitte
			if z < STIRN or z > DECK + 1.7:
				continue
			var w := _x_bei(BORD_W, z)
			var e := _x_bei(BORD_O, z)
			var ra := _x_bei(MAUER_W, z) if z < -1757.0 else w - 0.6
			var re := RUECK_O if z > -1766.5 else 3292.6      # weiter unten liegt daneben die Pflasterplatte aus tunnels.gd
			for c in range(int(ra - o.x), int(re - o.x) + 2):
				var x := o.x + c + mitte
				if x < ra or x > re:
					continue
				var y := hoehe(Vector2(x, z)) - (0.015 if z > DECK - 2.0 else 0.0)
				if x < w - 0.5 or x > e + 0.5:
					if z > -1757.0:
						continue
					y += 0.10 if x < RUECK_O + 0.2 else -0.10
				if art == 0:
					t.heights[r * breit + c] = y
				else:
					t._col[r * breit + c] = y


## Eintrag für city["_fix"] wie bei RoadFix: terrain.gd ruft _paint, bevor es den Straßenraum rechnet und ablegt
class Belag:
	extends RefCounted
	var _old: Array = []
	var _new: Array = []
	var _pg: PackedVector2Array
	var _mauer: Callable

	func _init(pg: PackedVector2Array, mauer: Callable) -> void:
		_pg = pg
		_mauer = mauer

	func _rows(_o: Vector2, _f: float, _last: Vector2i) -> Array:
		return []

	func _paint(mask: Image, o: Vector2, f: float) -> void:
		for z in range(int((-1792.0 - o.y) * f), int((-1749.0 - o.y) * f)):
			for x in range(int((3256.0 - o.x) * f), int((RUECK_O + 1.0 - o.x) * f)):
				var q := o + (Vector2(x, z) + Vector2(0.5, 0.5)) / f
				var a := mask.get_pixel(x, z).a
				# Die Fahrbahn selbst malt terrain.gd erst nach dem Messen der Gehwege ("_fahrbahn")
				if not Geometry2D.is_point_in_polygon(q, _pg) and (q.y < -1757.0 and q.x > float(_mauer.call(q.y)) or mask.get_pixel(x, z).r > 0.5):
					mask.set_pixel(x, z, Color(0.0, 0.0, 1.0, a))
