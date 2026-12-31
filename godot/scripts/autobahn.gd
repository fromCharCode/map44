class_name Autobahn
extends RefCounted
## Autobahnstrecke einer Kachel: Fahrbahndecke, Markierung samt Ein- und Ausfahrten, Schutzplanken, Leitpfosten, Notrufsäulen und
## Lärmschutzwände. Alles Geometrische steht fertig in assets/strasse/autobahn/<kachel>.json (tools/autobahn_bau.py): Randlinien,
## Einfädelungsstreifen und Planken lassen sich nur über den ganzen Straßenzug planen, die Kartendaten schneiden ihn an der
## Kachelgrenze und an jedem Wechsel der Streifenzahl. Hier kommen nur noch Höhen und Netze dazu.
##
## Straßen und Netzkanten bekommen dabei ihre berichtigte Achse und Aufteilung. In den Kartendaten liegt die Breite mittig zur Achse,
## ein zusätzlicher Streifen schob deshalb beide Ränder um 1,9 m nach außen. "ab" = [Randstreifen links, Streifenbreite, Rand rechts]
## gilt vor der Schätzung aus der Breite (Traffic.mw_layout), pl und pr verschieben das Fahrband gegen die Achse und dürfen negativ sein.
## Geändert wird erst nach Terrain.set_roads: Der Zwischenspeicher des Straßenraums vergleicht die Kartendaten und bleibt so gültig.

const DIR := "res://assets/strasse/autobahn/"
const ZELLE := 125.0
const NAH := 150.0               # ausgeformte Planke, dahinter ein einfacher Holm
const FERN := 900.0
const DECKE := 1600.0
const LINIE := 700.0
const SAUM := 6                  # Klasse der Grundfläche: gemähter Seitenraum, geht vor Wald (terrain.gdshader)
const SENKE := 196               # Kennzahl im Belagsbild: Gelände unter der Decke absenken (terrain.gdshader)

## Holm Profil B: Höhe über Fahrbahn, Tiefe hinter der Vorderkante. Zwei gerundete Wulste mit Sicke, 310 mm hoch
const PROFIL := [Vector2(0.440, 0.062), Vector2(0.446, 0.030), Vector2(0.462, 0.008), Vector2(0.490, 0.0), Vector2(0.520, 0.004), Vector2(0.545, 0.028),
	Vector2(0.568, 0.062), Vector2(0.595, 0.074), Vector2(0.622, 0.062), Vector2(0.645, 0.028), Vector2(0.670, 0.004), Vector2(0.700, 0.0), Vector2(0.728, 0.008),
	Vector2(0.744, 0.030), Vector2(0.750, 0.062)]
const GROB := [Vector2(0.44, 0.03), Vector2(0.50, 0.0), Vector2(0.595, 0.05), Vector2(0.69, 0.0), Vector2(0.75, 0.03)]
const ABSENKUNG := 12.0          # Regelabsenkung an Anfang und Ende

static var _stoffe := {}
static var _netze := {}

var roads: Roads
var terrain: Terrain
var daten: Dictionary
var _decke := {}
var _linie := {}
var _bankett := {}
var _nah := {}
var _fern := {}
var _pfosten := {}
var _leit := {}
var _refl := {}
var _wand := {}
var _farbe := {}
var _platte := {}                # Betonplatten über Unterführungen, die in den Kartendaten keine Brücke sind
var _faces := PackedVector3Array()
var _deck_faces := PackedVector3Array()
var _hoch := {}                  # Zelle 8 m -> Stücke der Decke, siehe _decke_merken
var _wand_faces := PackedVector3Array()
var _busch: Array = []


static func laden(r: Roads, t: Terrain, listen: Array) -> Autobahn:
	## listen: Kartendaten, deren Straßen berichtigt werden (die der Kachel und die Fassung mit kurzen Brücken)
	var fn := DIR + t.data_dir.trim_suffix("/").get_file() + ".json"
	if OS.has_environment("MAP44_AUTOBAHN_ALT") or not FileAccess.file_exists(fn):
		return null
	var js = JSON.parse_string(FileAccess.get_file_as_string(fn))
	if not js is Dictionary or int(js.get("v", 0)) != 1:
		return null
	var a := Autobahn.new()
	a.roads = r
	a.terrain = t
	a.daten = js
	for c: Dictionary in listen:
		a._wege(c["roads"], js.get("wege", []), "id")
	a._wege((listen[0]["graph"] as Dictionary)["edges"], js.get("kanten", []), "wid")
	a._aufraeumen(listen)
	a._boden(js.get("boden", []))
	a._hoehen(js.get("hoehen", []))
	a._raeumen(listen)
	for id in js.get("platten", []):
		r._bahn_platten[int(id)] = true
	a._gelaender()
	return a


const KAPPE := 1.3                # Breite der Brückenkappe neben der Decke: darauf stehen Schutzplanke und Geländer
const BORD := 0.075               # Schrammbord


func _gelaender() -> void:
	## Geländer am Außenrand der Kappen eigener Brückenplatten. Die Schutzplanke steht davor (tools/autobahn_bau.py)
	for q: Array in daten.get("decke", []):
		for sd in 2:
			if not int(q[0]) & (16 << sd):
				continue
			var a := Vector2(q[2 + 2 * sd], q[3 + 2 * sd])
			var b := Vector2(q[12 + 2 * sd], q[13 + 2 * sd])
			var quer := (b - a).normalized().orthogonal() * (KAPPE - 0.2) * (1.0 if sd == 0 else -1.0)
			var glas := int(q[0]) & 4096 != 0          # Schutzwand mit Glasfeldern, wo die Karte sie führt
			roads._bahn_gelaender.append([a.x + quer.x, a.y + quer.y, b.x + quer.x, b.y + quer.y,
				float(q[10 + sd]) + BORD, "glass" if glas else "steel", "#8c9294", 2.7 if glas else 1.1, float(q[20 + sd]) + BORD])


func _wege(liste: Array, neu: Array, key: String) -> void:
	## Zugeordnet wird über Weg und Lage. Der Listenplatz q[0] taugt nicht dafür: road_fix.gd nimmt vorher Straßen heraus, alle folgenden
	## rücken auf, und auf ihnen stünden dann alte Planken und Striche über der neuen Decke
	var nach := {}
	for e: Dictionary in liste:
		var id := int(e.get(key, -1))
		if not nach.has(id):
			nach[id] = []
		(nach[id] as Array).append(e)
	for q: Array in neu:
		var pts: Array = q[8]
		var e := {}
		var best := 44.0                          # Anfang und Ende zusammen
		for k: Dictionary in nach.get(int(q[1]), []):
			var alt: Array = k["pts"]
			var d := Vector2(float(alt[0][0]) - float(pts[0][0]), float(alt[0][1]) - float(pts[0][1])).length() \
				+ Vector2(float(alt[-1][0]) - float(pts[-1][0]), float(alt[-1][1]) - float(pts[-1][1])).length()
			if d < best:
				best = d
				e = k
		if e.is_empty():
			continue                              # eine andere Berichtigung hat den Weg entfernt oder verlegt: Dann bleibt die Karte
		e["pts"] = pts
		e["width"] = q[2]
		e["pl"] = q[3]
		e["pr"] = q[4]
		e["ab"] = Vector3(q[5], q[6], q[7])
		if e.has("len"):
			var l := 0.0
			for k in pts.size() - 1:
				l += Vector2(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]).length()
			e["len"] = l


func _aufraeumen(listen: Array) -> void:
	## Lärmschutzwände standen als Mauerwerk in walls.gd, Bäume näher als 7 m an der Fahrbahn gibt es an der Autobahn nicht
	var weg := {}
	for b: Array in daten.get("baeume", []):
		weg[Vector2i(roundi(float(b[0]) * 10.0), roundi(float(b[1]) * 10.0))] = true
	var anfang := {}
	for w: Array in daten.get("wand", []):
		anfang[Vector2i(roundi(float(w[2]) * 10.0), roundi(float(w[3]) * 10.0))] = true
	var baeume: Array = (listen[0].get("trees", []) as Array).filter(func(b: Array) -> bool:
		return not weg.has(Vector2i(roundi(float(b[0]) * 10.0), roundi(float(b[1]) * 10.0)))) if not weg.is_empty() else []
	var mauern: Array = (listen[0].get("barriers", []) as Array).filter(func(b: Dictionary) -> bool:
		return b["h"] == null or float(b["h"]) < 3.0 or not anfang.has(Vector2i(roundi(float(b["pts"][0][0]) * 10.0), roundi(float(b["pts"][0][1]) * 10.0)))) if not anfang.is_empty() else []
	for c: Dictionary in listen:
		if not weg.is_empty():
			c["trees"] = baeume
		if not anfang.is_empty():
			c["barriers"] = mauern
		_zaeune(c)
		for art: String in ["beton", "wild"]:
			var orte := {}
			for w: Array in daten.get(art, []):
				orte[Vector2i(roundi(float(w[0]) * 10.0), roundi(float(w[1]) * 10.0))] = true
			if not orte.is_empty():
				for b: Dictionary in c.get("barriers", []):
					if orte.has(Vector2i(roundi(float(b["pts"][0][0]) * 10.0), roundi(float(b["pts"][0][1]) * 10.0))):
						b[art] = true
		var fort: Array = daten.get("fort", [])
		if not fort.is_empty():
			c["bridge_meshes"] = (c["bridge_meshes"] as Array).filter(func(b: Dictionary) -> bool: return not fort.has(b.get("id", "")))
		var pf: Array = daten.get("pfeiler", [])
		if not pf.is_empty() and c.get("bridge_arches") is Dictionary:
			for art: String in ["piers", "gpiers"]:
				for p: Array in (c["bridge_arches"] as Dictionary).get(art, []):
					for w: Array in pf:
						if absf(p[0] - w[0]) + absf(p[1] - w[1]) < 0.02:
							p[0] = w[2]
							p[1] = w[3]
							p[2] = w[4]
							break
		for w: Array in daten.get("mast", []):
			c["lamps"] = (c["lamps"] as Array).filter(func(q: Array) -> bool: return absf(q[0] - w[0]) + absf(q[1] - w[1]) > 0.02)
		var gel: Array = daten.get("gel_weg", [])
		roads._bahn_gel_weg = gel
		if not gel.is_empty():
			c["bridge_rails"] = (c["bridge_rails"] as Array).filter(func(g: Array) -> bool:
				return not gel.any(func(p: Array) -> bool: return absf(p[0] - g[0]) + absf(p[1] - g[1]) < 0.02))


func _zaeune(c: Dictionary) -> void:
	## Zäune und Mauern, die nach der alten Achse über die neue Decke liefen: übrig bleiben die Stücke neben ihr
	for z: Array in daten.get("zaun", []):
		var neu: Array = []
		for b: Dictionary in c.get("barriers", []):
			if absf(float(b["pts"][0][0]) - z[0]) + absf(float(b["pts"][0][1]) - z[1]) > 0.02:
				neu.append(b)
				continue
			for t: Array in z[2]:
				var d := b.duplicate()
				d["pts"] = t
				neu.append(d)
		c["barriers"] = neu


func _boden(b: Array) -> void:
	## Bodenmaske und Belagsbild: Asphalt unter der Decke, Rasen im Seitenraum und dort, wo die Karte neben der Decke Asphalt hatte
	if b.size() < 2 or terrain.mask == null or terrain.belag == null or terrain.mask.get_width() != 2000 or terrain.belag.get_width() != 2000:
		return
	var roh := Marshalls.base64_to_raw(b[1]).decompress(int(b[0]), FileAccess.COMPRESSION_DEFLATE)
	var m := terrain.mask
	var g := terrain.belag
	var bew: Image = terrain.cover if terrain.cover != null and terrain.cover.get_width() == 1000 else null
	var wiese: Array[Rect2i] = []
	var kahl: Array[Rect2i] = []
	for i in range(0, roh.size(), 8):
		var r := Rect2i(roh.decode_s16(i + 2), roh.decode_s16(i), 0, 1)
		r.size.x = roh.decode_s16(i + 4) - r.position.x
		match roh.decode_s16(i + 6):
			1:
				g.fill_rect(r, Color8(SAUM * 4, 0, 0))
			2:
				m.fill_rect(r, Color(0, 0, 0, 0))
				g.fill_rect(r, Color8(SAUM * 4, 0, 0))
			3:
				m.fill_rect(r, Color(1, 0, 0, 0))
				g.fill_rect(r, Color8(0, 192, 0))
			4:
				m.fill_rect(r, Color(1, 0, 0, 0))
				g.fill_rect(r, Color8(0, SENKE, 0))
			5:
				m.fill_rect(r, Color(0, 0, 0, 0))
				g.fill_rect(r, Color8(SAUM * 4, SENKE, 0))
		if bew != null:
			# Bewuchsbild: gemähte Wiese im Seitenraum, auf Decke und Bankett wächst nichts
			var q := Rect2i(r.position / 2, Vector2i((r.end.x + 1) / 2 - r.position.x / 2, 1))
			(kahl if roh.decode_s16(i + 6) > 2 else wiese).append(q)
	for q: Rect2i in wiese:
		bew.fill_rect(q, Color(1, 0, 1))
	for q: Rect2i in kahl:
		bew.fill_rect(q, Color(0, 0, 0))
	m.generate_mipmaps()
	g.generate_mipmaps()
	terrain.material.set_shader_parameter("splat0", ImageTexture.create_from_image(m))
	terrain.material.set_shader_parameter("surf_tex", ImageTexture.create_from_image(g))


func _hoehen(h: Array) -> void:
	## Gelände genau auf die Decke legen, daneben über 3 m in die Böschung überleiten: [Bezugshöhe, Läufe (Zeile, Spalte, Zahl), Höhen
	## in 2 mm als Differenz]. Das Laserraster rauscht um Zentimeter, die geglättete Decke läge sonst mal darüber und mal darunter
	if h.size() < 5 or terrain.grid_w != 2000 or terrain.heights.size() != 4000000:
		return
	var lauf := Marshalls.base64_to_raw(h[2]).decompress(int(h[1]), FileAccess.COMPRESSION_DEFLATE)
	var wert := Marshalls.base64_to_raw(h[4]).decompress(int(h[3]), FileAccess.COMPRESSION_DEFLATE)
	var basis := float(h[0])
	var vor := terrain.heights                 # Gelände vor der Änderung
	var g := terrain.heights
	var k := 0
	for i in range(0, lauf.size(), 6):
		var o := lauf.decode_u16(i) * 2000 + lauf.decode_u16(i + 2)
		var v := 0
		for j in lauf.decode_u16(i + 4):
			v = (v + wert.decode_u16(k)) & 0xFFFF
			k += 2
			g[o + j] = basis + v * 0.002
	terrain.heights = g
	terrain.material.set_shader_parameter("heightmap", ImageTexture.create_from_image(Image.create_from_data(2000, 2000, false, Image.FORMAT_RF, g.to_byte_array())))
	# Kollisionsraster an den Ecken der Zellen, 3 cm tiefer: Auf der Fahrbahn trägt die Decke selbst (_decke_stueck). Im Tunnelband liegt es
	# weit unter dem sichtbaren Gelände. Diese Punkte bleiben, sonst stünde am Portal eine unsichtbare Wand
	for n in terrain.get_children():
		var nm := String(n.name)
		if not nm.begins_with("TerrainBody_"):
			continue
		var c0 := int(nm.get_slice("_", 1)) * 500
		var r0 := int(nm.get_slice("_", 2)) * 500
		var sh := (n.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
		if sh.map_width != 501:
			return
		var d := sh.map_data
		var neu := false
		for i in range(0, lauf.size(), 6):
			var r := lauf.decode_u16(i)
			if r < r0 or r > r0 + 500:
				continue
			var a := lauf.decode_u16(i + 2)
			var e := a + lauf.decode_u16(i + 4)
			var o := r * 2000
			var oo := maxi(r - 1, 0) * 2000
			for c in range(maxi(a, c0), mini(e, c0 + 501)):
				var cc := maxi(c - 1, 0)
				if d[(r - r0) * 501 + c - c0] < (vor[o + c] + vor[o + cc] + vor[oo + c] + vor[oo + cc]) * 0.25 - 1.0:
					continue
				d[(r - r0) * 501 + c - c0] = (g[o + c] + g[o + cc] + g[oo + c] + g[oo + cc]) * 0.25 - 0.03
				if r == 1999:
					d[500 * 501 + c - c0] = (g[o + c] + g[o + cc]) * 0.5 - 0.03
			if e == 2000 and c0 == 1500 and d[(r - r0) * 501 + 500] > (vor[o + 1999] + vor[oo + 1999]) * 0.5 - 1.0:
				d[(r - r0) * 501 + 500] = (g[o + 1999] + g[oo + 1999]) * 0.5 - 0.03
			neu = true
		if neu:
			sh.map_data = d


func _raeumen(listen: Array) -> void:
	## Was die Karte nach dem alten Straßenrand gesetzt hat, stünde sonst auf dem Ein- oder Ausfädelungsstreifen: Schilder, Laub, Laternen,
	## geparkte Wagen. Auf der Decke liegt auch kein Kanaldeckel, die Autobahn entwässert über den Rand
	var g := terrain.belag
	roads._bahn_borde = terrain.curbs
	if g == null or g.get_width() != 2000:
		return
	var frei := func(x: float, z: float) -> bool:
		var u := Vector2(x, z) - terrain.center + Vector2(1000.0, 1000.0)
		if u.x < 0.0 or u.y < 0.0 or u.x >= 2000.0 or u.y >= 2000.0:
			return true
		return roundi(g.get_pixel(int(u.x), int(u.y)).g * 255.0) != SENKE
	roads._bahn_borde = _borde(frei)
	for c: Dictionary in listen:
		for k: String in ["lamps", "props", "manholes", "grates", "parked"]:
			if c.get(k) is Array:
				c[k] = (c[k] as Array).filter(func(q: Array) -> bool: return frei.call(float(q[0]), float(q[1])))
		var life: Dictionary = c.get("life", {})
		for k: String in ["furniture", "litter"]:
			if life.get(k) is Array:
				life[k] = (life[k] as Array).filter(func(q: Array) -> bool: return frei.call(float(q[1]), float(q[2])))
		if life.get("signs") is Array:
			life["signs"] = (life["signs"] as Array).filter(func(q: Array) -> bool: return frei.call(float(q[2]), float(q[3])))


func _borde(frei: Callable) -> Array:
	## Kraftfahrstraßen (B 173, Coventrystraße) führt die Karte als Stadtstraße: Bordstein und Gehwegstreifen lägen auf der Decke oder im
	## Bankett. Gezeichnet werden nur die Stücke der Bordlinien, die mehr als 1,5 m neben ihr verlaufen
	var aus: Array = []
	for c: Dictionary in terrain.curbs:
		var p: PackedVector2Array = c["p"]
		var n: PackedVector2Array = c["n"]
		var von := 0
		for i in p.size() + 1:
			var weg := i == p.size()
			if not weg:
				for v: float in [0.0, -1.5, 1.5]:
					var q := p[i] + n[i] * v
					weg = weg or not frei.call(q.x, q.y)
			if not weg:
				continue
			if von == 0 and i == p.size():
				aus.append(c)
			elif i - von > 1:
				var t := c.duplicate()
				for k: String in ["p", "n", "y", "h", "d", "e", "isl"]:
					t[k] = c[k].slice(von, i)
				aus.append(t)
			von = i + 1
	return aus


# --- Sammeln (Nebenfaden, rechnet nur in eigene Felder) ----------------------------------------------------------------------

func _zelle(d: Dictionary, x: float, z: float, uv2 := false) -> Dictionary:
	var k := Vector2i(floori(x / ZELLE), floori(z / ZELLE))
	if not d.has(k):
		d[k] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "uv": PackedVector2Array(), "i": PackedInt32Array(), "c": PackedColorArray()}
		if uv2:
			d[k]["uv2"] = PackedVector2Array()
	return d[k]


func _y(x: float, z: float, y: float, _bruecke: bool, _t: Vector2, daneben := false) -> float:
	## Oberfläche der Decke. Maßgeblich ist die gezeichnete Decke, nicht das Gelände: Es liegt oft einige Zentimeter unter ihr, dort
	## verschwanden sonst alle Linien. Überlappen sich zwei Stücke (Einfädelung), zählt das obere
	var oben := -INF
	for h: Array in _hoch.get(Vector2i(floori(x / 8.0), floori(z / 8.0)), []):
		# Stück der Decke: [Mitte vorn, Richtung, Länge, links vorn, rechts vorn, links hinten, rechts hinten, vier Höhen]
		var p := Vector2(x, z)
		var s: float = (p - (h[0] as Vector2)).dot(h[1]) / float(h[2])
		if s < -0.02 or s > 1.02 or absf(float(h[7]) - y) > 2.0:
			continue
		var l := (h[3] as Vector2).lerp(h[5], s)
		var r := (h[4] as Vector2).lerp(h[6], s)
		var f := (p - l).dot(r - l) / maxf((r - l).length_squared(), 0.01)
		if f > -0.04 and f < 1.04:
			oben = maxf(oben, lerpf(lerpf(h[7], h[9], s), lerpf(h[8], h[10], s), f) + 0.008)
	# Im Portal liegt das Gelände oben auf dem Berg: dort zählt die geplante Höhe
	var g := roads._gy(x, z, y)
	var am_boden := absf(g - y) < 1.5
	if daneben:
		return g if am_boden else y              # Bankett: liegt neben der Decke auf dem Boden
	if oben > -INF:
		return maxf(oben, g) if am_boden and g - oben < 0.05 else oben
	return g if am_boden else y


func sammeln() -> void:
	for q: Array in daten.get("decke", []):
		_decke_merken(q)
	for q: Array in daten.get("decke", []):
		_decke_stueck(q)
	for q: Array in daten.get("linie", []):
		_linien_stueck(q)
	for q: Array in daten.get("sperr", []):
		_sperr_stueck(q)
	for q: Array in daten.get("bankett", []):
		_bankett_stueck(q)
	for q: Array in daten.get("planke", []):
		_planke(q)
	for q: Array in daten.get("wand", []):
		_laermschutz(q)
	for q: Array in daten.get("pfosten", []):
		var b := Basis(Vector3.UP, float(q[3]))
		var oben := 0.12 if int(q[5]) == 1 else 0.0
		_menge(_leit, Transform3D(b, Vector3(q[0], float(q[2]) - 0.03 + oben, q[1])), Color(q[4], q[6], q[7], 0))
	for q: Array in daten.get("refl", []):
		_menge(_refl, Transform3D(Basis(Vector3.UP, float(q[3])), Vector3(q[0], float(q[2]) + 0.80, q[1])))
	for q: Array in daten.get("notruf", []):
		_notruf(q)
	for q: Array in daten.get("daempfer", []):
		_daempfer(q)
	for q: Array in daten.get("busch", []):
		var h := fposmod(sin(float(q[0]) * 12.9898 + float(q[1]) * 78.233) * 43758.5453, 1.0)
		if h < 0.86:
			_busch.append(Transform3D(Basis(Vector3.UP, h * 40.0).scaled(Vector3.ONE * (0.62 + 0.45 * h)), Vector3(float(q[0]) + (h - 0.4) * 0.7, float(q[2]) - 0.05, float(q[1]) + (0.4 - h) * 0.7)))


func _menge(d: Dictionary, xf: Transform3D, eigen := Color(0, 0, 0, 0)) -> void:
	var k := Vector2i(floori(xf.origin.x / ZELLE), floori(xf.origin.z / ZELLE))
	if not d.has(k):
		d[k] = [[], []]
	d[k][0].append(xf)
	d[k][1].append(eigen)


func _decke_merken(q: Array) -> void:
	var l0 := Vector2(q[2], q[3])
	var r0 := Vector2(q[4], q[5])
	var l1 := Vector2(q[12], q[13])
	var r1 := Vector2(q[14], q[15])
	var m0 := (l0 + r0) * 0.5
	var m1 := (l1 + r1) * 0.5
	var ll := m0.distance_to(m1)
	if ll < 0.2:
		return
	var h := [m0, (m1 - m0) / ll, ll, l0, r0, l1, r1, q[10], q[11], q[20], q[21]]
	var box := Rect2(l0, Vector2.ZERO).expand(r0).expand(l1).expand(r1).grow(0.6)
	for cx in range(floori(box.position.x / 8.0), floori(box.end.x / 8.0) + 1):
		for cz in range(floori(box.position.y / 8.0), floori(box.end.y / 8.0) + 1):
			var c := Vector2i(cx, cz)
			if not _hoch.has(c):
				_hoch[c] = []
			_hoch[c].append(h)


func _decke_stueck(q: Array) -> void:
	## [Kennzahl 1 Beton, 2 Brücke, 4 Rampe, 8 Unterführung ohne Brücke in der Karte, Streifenbreite, zwei Zeilen zu je Rand links x z, Rand rechts x z, u links, u rechts, Breite der
	## Streifen, Station, Höhe links, Höhe rechts]. Die Kollision nimmt dieselben Dreiecke: Der Wagen rollt auf dem, was man sieht
	var art := int(q[0])
	var b := _zelle(_decke, q[2], q[3], true)
	var l0 := Vector2(q[2], q[3])
	var r0 := Vector2(q[4], q[5])
	var l1 := Vector2(q[12], q[13])
	var r1 := Vector2(q[14], q[15])
	var n := maxi(int(ceil(maxf(l0.distance_to(r0), l1.distance_to(r1)) / 7.0)), 1)
	var v: PackedVector3Array = b["v"]
	var k := v.size()
	for e in 2:
		var o := 2 + e * 10
		var pl := l0 if e == 0 else l1
		var pr := r0 if e == 0 else r1
		for i in n + 1:
			var f := float(i) / float(n)
			var p := pl.lerp(pr, f)
			v.append(Vector3(p.x, lerpf(q[o + 8], q[o + 9], f), p.y))
			b["uv"].append(Vector2(lerpf(q[o + 4], q[o + 5], f), q[o + 7]))
			b["uv2"].append(Vector2(q[1], q[o + 6]))
			b["c"].append(Color(art & 1, 1.0 if art & 4 else 0.0, 1.0 if art & 2 else 0.0, 1))
	for i in n:
		var a := v[k + i]
		var d := v[k + n + 2 + i]
		_deck_faces.append_array([a, v[k + n + 1 + i], d, a, d, v[k + i + 1]])
	if art & 8:
		# Unterführung ohne Brücke in den Kartendaten: Platte von 0,9 m unter der Decke, damit die Autobahn dort nicht als Blatt schwebt
		var tief := Vector3(0, 0.9, 0)
		var a := v[k]
		var c := v[k + n]
		var d := v[k + n + 1]
		var g := v[k + 2 * n + 1]
		var pb := _zelle(_platte, a.x, a.z)
		var seiten := [[a - tief, c - tief, g - tief, d - tief], [a, a - tief, d - tief, d], [c, g, g - tief, c - tief]]
		for sd in 2:
			if not art & (16 << sd):
				continue
			var i0 := a if sd == 0 else c
			var i1 := d if sd == 0 else g
			# Am Widerlager taucht die Kappe auf 2 m ins Bankett ab, sonst stünde dort eine Kante quer zur Fahrt
			var auf0 := Vector3(0, -0.03 if art & (256 << (2 * sd)) else BORD, 0)
			var auf1 := Vector3(0, -0.03 if art & (512 << (2 * sd)) else BORD, 0)
			var quer := (i1 - i0).cross(Vector3.UP).normalized() * KAPPE * (-1.0 if sd == 0 else 1.0)
			for w: Array in [[i0 - tief, i0 + auf0, i1 + auf1, i1 - tief], [i0 + auf0, i0 + quer + auf0, i1 + quer + auf1, i1 + auf1],
					[i0 + quer + auf0, i0 + quer - tief, i1 + quer - tief, i1 + quer + auf1], [i1 - tief, i1 + quer - tief, i0 + quer - tief, i0 - tief]]:
				if sd == 0:
					w.reverse()                           # gespiegelt, damit die Normalen nach außen zeigen
				seiten.append(w)
			_deck_faces.append_array([i0 + auf0, i0 + quer + auf0, i1 + quer + auf1, i0 + auf0, i1 + quer + auf1, i1 + auf1])
		for w: Array in seiten:
			var o: int = pb["v"].size()
			# Umlauf und Normale passend zueinander: Bei doppelseitigem Material dreht Godot sie auf der Rückseite um, die Kappe lag sonst im Dunkeln
			var nn := ((w[2] - w[0]) as Vector3).cross(w[1] - w[0]).normalized()
			for x: Vector3 in w:
				pb["v"].append(x)
				pb["n"].append(nn)
				pb["uv"].append(Vector2.ZERO)
				pb["c"].append(Color.WHITE)
			pb["i"].append_array([o, o + 1, o + 2, o, o + 2, o + 3])
	# Normale aus Quer- und Längsneigung, je Zeile gemeinsam
	for e in 2:
		var a := v[k + e * (n + 1)]
		var c := v[k + e * (n + 1) + n]
		var m := (v[k + n + 1] - v[k]).cross(c - a)
		m = -m if m.y < 0.0 else m
		m = m.normalized() if m.length_squared() > 1e-8 else Vector3.UP
		for i in n + 1:
			b["n"].append(m)
	for i in n:
		b["i"].append_array([k + i, k + n + 1 + i, k + n + 2 + i, k + i, k + n + 2 + i, k + i + 1])


func _linien_stueck(q: Array) -> void:
	var w := float(q[0])
	var br := int(q[1]) == 1
	var n := (q.size() - 2) / 3
	var b := _zelle(_linie, q[2], q[3], true)
	var s := 0.0
	var k: int = b["v"].size()
	for i in n:
		var o := 2 + i * 3
		var p := Vector2(q[o], q[o + 1])
		var a := Vector2(q[maxi(o - 3, 2)], q[maxi(o - 3, 2) + 1])
		var c := Vector2(q[mini(o + 3, q.size() - 3)], q[mini(o + 3, q.size() - 3) + 1])
		var t := (c - a).normalized()
		var h := Vector2(-t.y, t.x) * w * 0.5
		if i > 0:
			s += p.distance_to(a)
		for sd: float in [-1.0, 1.0]:
			var e := p + h * sd
			b["v"].append(Vector3(e.x, _y(e.x, e.y, q[o + 2], br, t), e.y))
			b["n"].append(Vector3.UP)
			b["uv"].append(Vector2(0.0 if sd < 0.0 else w, s))
			b["uv2"].append(Vector2(w, 0))
		if i > 0:
			var j := k + i * 2
			b["i"].append_array([j - 2, j, j + 1, j - 2, j + 1, j - 1])


func _sperr_stueck(q: Array) -> void:
	## Schrägbalken der Sperrfläche (Zeichen 298): Viereck, längs in zwei Hälften, damit er dem Quergefälle folgt
	var b := _zelle(_linie, q[0], q[1], true)
	var k: int = b["v"].size()
	var a := Vector2(q[0], q[1])
	var c := Vector2(q[2], q[3])
	var d := Vector2(q[4], q[5])
	var e := Vector2(q[6], q[7])
	var t := (c - a).normalized()
	var w := absf((e - a).cross(t))
	for i in 3:
		var f := float(i) * 0.5
		var u := a.lerp(c, f)
		var v := e.lerp(d, f)
		for p: Array in [[u, 0.0], [v, w]]:
			var g: Vector2 = p[0]
			b["v"].append(Vector3(g.x, _y(g.x, g.y, q[8], int(q[9]) == 1, t), g.y))
			b["n"].append(Vector3.UP)
			b["uv"].append(Vector2(p[1], f * a.distance_to(c)))
			b["uv2"].append(Vector2(w, 0))
		if i > 0:
			var j := k + i * 2
			b["i"].append_array([j - 2, j, j + 1, j - 2, j + 1, j - 1])


func _bankett_stueck(q: Array) -> void:
	var b := _zelle(_bankett, q[1], q[2])
	var k: int = b["v"].size()
	for e in 2:
		var o := 1 + e * 6
		for i in 2:
			var x := float(q[o + i * 2])
			var z := float(q[o + i * 2 + 1])
			b["v"].append(Vector3(x, _y(x, z, q[o + 4], false, Vector2.RIGHT, true), z))
			b["n"].append(Vector3.UP)
			b["uv"].append(Vector2(1.5 * i, q[o + 5]))
	b["i"].append_array([k, k + 2, k + 3, k, k + 3, k + 1])


# --- Schutzplanken -----------------------------------------------------------------------------------------------------------

func _planke(q: Array) -> void:
	## Stück einer Schutzplanke: [Bauart, Seite, Absenkung am Anfang, am Ende, Station des Anfangs, x, z, y ...], Stützpunkte alle 4 m.
	## ESP = Einfachschutzplanke, die Linie ist ihre Vorderkante, Seite 1 = rechts der Fahrbahn. DDSP = Doppeldistanzschutzplanke
	## im Mittelstreifen, die Linie ist ihre Mitte
	var doppel := String(q[0]) == "DDSP"
	var n := (q.size() - 5) / 3
	var P := PackedVector3Array()
	var N := PackedVector3Array()
	var S := PackedFloat32Array()
	for i in n:
		P.append(Vector3(q[5 + i * 3], q[7 + i * 3], q[6 + i * 3]))
		S.append(0.0 if i == 0 else S[i - 1] + Vector2(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z).length())
	var l := S[n - 1]
	for i in n:
		var t := P[mini(i + 1, n - 1)] - P[maxi(i - 1, 0)]
		N.append(Vector3(-t.z, 0, t.x).normalized())
		# Absenkung: Der Holm taucht über 12 m in den Boden, die Pfosten mit ihm
		var ab := 0.0
		if int(q[2]) == 1 and S[i] < ABSENKUNG:
			ab = 1.0 - S[i] / ABSENKUNG
		if int(q[3]) == 1 and l - S[i] < ABSENKUNG:
			ab = maxf(ab, 1.0 - (l - S[i]) / ABSENKUNG)
		P[i].y -= ab * 0.80 + 0.01
	var s0 := float(q[4])
	for sd: float in ([1.0, -1.0] if doppel else [float(q[1])]):
		# sd: Richtung von der Vorderkante zum Pfosten. Bei der Doppelplanke liegt die Vorderkante 0,40 m vor der Mitte
		var vor := -0.40 * sd if doppel else 0.0
		_holm(_nah, PROFIL, P, N, S, s0, sd, vor)
		_holm(_fern, GROB, P, N, S, s0, sd, vor)
		for i in n - 1:
			# glatte Wand statt der Wulste: Daran schrammt der Wagen entlang, ohne am Stoß hängen zu bleiben
			var a := P[i] + N[i] * vor
			var b := P[i + 1] + N[i + 1] * vor
			if minf(a.y - float(q[7 + i * 3]), b.y - float(q[7 + (i + 1) * 3])) < -0.45:
				continue
			var u := Vector3(0, 0.05, 0)
			var o := Vector3(0, 0.95, 0)
			_faces.append_array([a + u, b + u, b + o, a + u, b + o, a + o])
	for i in n:
		if i == n - 1 and int(q[3]) == 0:
			continue                              # diesen Pfosten setzt das nächste Stück
		var x := Basis(N[i] * (1.0 if doppel else float(q[1])), Vector3.UP, Vector3.ZERO)
		x.z = x.x.cross(x.y)
		_menge(_pfosten, Transform3D(x, P[i] + (Vector3.ZERO if doppel else x.x * 0.17)), Color(1.0 if doppel else 0.0, 0, 0, 0))


func _holm(d: Dictionary, profil: Array, P: PackedVector3Array, N: PackedVector3Array, S: PackedFloat32Array, s0: float, sd: float, vor: float) -> void:
	var b := _zelle(d, P[0].x, P[0].z)
	var k: int = b["v"].size()
	var m := profil.size()
	for i in P.size():
		for j in m:
			var q: Vector2 = profil[j]
			var a: Vector2 = profil[maxi(j - 1, 0)]
			var c: Vector2 = profil[mini(j + 1, m - 1)]
			b["v"].append(P[i] + N[i] * (vor + q.y * sd) + Vector3(0, q.x, 0))
			var g := (c - a).normalized()              # Steigung des Profils: Normale zeigt zur Fahrbahn
			b["n"].append((N[i] * (-g.x * sd) + Vector3(0, g.y, 0)).normalized())
			b["uv"].append(Vector2(s0 + S[i], (q.x - 0.44) / 0.31))
		if i > 0:
			for j in m - 1:
				var u := k + (i - 1) * m + j
				b["i"].append_array([u, u + m, u + m + 1, u, u + m + 1, u + 1])


static func _pfosten_netz(doppel: bool) -> ArrayMesh:
	## Sigma-Pfosten 100 x 55 mm mit Abstandhalter zum Holm. x zeigt vom Holm weg, bei der Doppelplanke liegt der Pfosten in der Mitte
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Querschnitt als Blechzug: Lippe, Flansch, Steg mit Sicke, Flansch, Lippe
	var z := [Vector2(-0.020, 0.028), Vector2(-0.050, 0.028), Vector2(-0.050, -0.027), Vector2(-0.018, -0.027), Vector2(-0.008, -0.012), Vector2(0.008, -0.012),
		Vector2(0.018, -0.027), Vector2(0.050, -0.027), Vector2(0.050, 0.028), Vector2(0.020, 0.028)]
	for i in z.size() - 1:
		_flaeche(st, Vector3(z[i].x, -0.35, z[i].y), Vector3(z[i + 1].x, -0.35, z[i + 1].y), Vector3(z[i + 1].x, 0.70, z[i + 1].y), Vector3(z[i].x, 0.70, z[i].y))
	for sd: float in ([-1.0, 1.0] if doppel else [-1.0]):
		# Abstandhalter: gekantetes Blech zwischen Pfosten und Holm
		var x0 := 0.05 * sd
		var x1 := (0.33 if doppel else 0.10) * sd
		for y: float in [0.50, 0.69]:
			_flaeche(st, Vector3(x0, y, -0.035), Vector3(x1, y, -0.035), Vector3(x1, y, 0.035), Vector3(x0, y, 0.035))
		for w: float in [-0.035, 0.035]:
			_flaeche(st, Vector3(x0, 0.50, w), Vector3(x1, 0.50, w), Vector3(x1, 0.69, w), Vector3(x0, 0.69, w))
	st.generate_normals()
	return st.commit()


static func _flaeche(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, farbe := Color.WHITE) -> void:
	for p: Vector3 in [a, b, c, a, c, d]:
		st.set_color(farbe)
		st.add_vertex(p)


static func _kasten(st: SurfaceTool, m: Vector3, g: Vector3, farbe := Color.WHITE, dach := 0.0) -> void:
	## Quader um m mit den Maßen g, Oberseite um dach zur Vorderseite geneigt
	var h := g * 0.5
	var e := [Vector3(-h.x, -h.y, -h.z), Vector3(h.x, -h.y, -h.z), Vector3(h.x, -h.y, h.z), Vector3(-h.x, -h.y, h.z),
		Vector3(-h.x, h.y, -h.z), Vector3(h.x, h.y, -h.z), Vector3(h.x, h.y - dach, h.z), Vector3(-h.x, h.y - dach, h.z)]
	for f: Array in [[0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7], [4, 5, 6, 7]]:
		_flaeche(st, m + e[f[0]], m + e[f[3]], m + e[f[2]], m + e[f[1]], farbe)


static func _leit_netz() -> ArrayMesh:
	## Leitpfosten: hohler Querschnitt 120 x 80 mm mit gerundetem Rücken, den schrägen Kopf formt der Shader je nach Seite. Vorn (+z) zeigt gegen die Fahrtrichtung
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var z := [Vector2(-0.060, 0.040), Vector2(0.060, 0.040), Vector2(0.056, 0.0), Vector2(0.030, -0.036), Vector2(-0.030, -0.036), Vector2(-0.056, 0.0)]
	var oben := func(p: Vector2) -> Vector3: return Vector3(p.x, 1.05, p.y)
	for i in z.size():
		var a: Vector2 = z[i]
		var b: Vector2 = z[(i + 1) % z.size()]
		_flaeche(st, Vector3(a.x, -0.3, a.y), Vector3(b.x, -0.3, b.y), oben.call(b), oben.call(a))
		if i > 0 and i < z.size() - 1:
			for p: Vector3 in [oben.call(z[0]), oben.call(a), oben.call(b)]:
				st.add_vertex(p)
	st.generate_normals()
	return st.commit()


static func _refl_netz() -> ArrayMesh:
	## Schutzplankenreflektor: kleiner Winkel auf dem Holm mit weißem Rückstrahler
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_kasten(st, Vector3(0, 0, 0), Vector3(0.09, 0.11, 0.02), Color(0.35, 0.36, 0.37, 1.0))
	_flaeche(st, Vector3(-0.036, -0.045, 0.012), Vector3(0.036, -0.045, 0.012), Vector3(0.036, 0.045, 0.012), Vector3(-0.036, 0.045, 0.012), Color(0.52, 0.53, 0.54, 0.2))
	st.generate_normals()
	return st.commit()


const SOS := ["01110 01110 01110", "10001 10001 10001", "10000 10001 10000", "01110 10001 01110", "00001 10001 00001", "10001 10001 10001", "01110 01110 01110"]


func _notruf(q: Array) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var orange := Color(0.72, 0.20, 0.012)
	_kasten(st, Vector3(0, 0.03, 0), Vector3(0.9, 0.12, 0.9), Color(0.30, 0.295, 0.28))
	_kasten(st, Vector3(0, 0.86, 0), Vector3(0.36, 1.55, 0.30), orange)
	_kasten(st, Vector3(0, 1.72, 0.02), Vector3(0.42, 0.18, 0.38), orange, 0.06)
	_kasten(st, Vector3(0, 1.12, 0.151), Vector3(0.24, 0.30, 0.012), Color(0.05, 0.05, 0.055))
	_kasten(st, Vector3(0, 0.98, 0.162), Vector3(0.10, 0.035, 0.012), Color(0.55, 0.42, 0.02))
	# Schriftzug auf Haube, Front und Seiten aus kleinen Feldern
	for f: Array in [[Basis(), Vector3(0, 1.71, 0.212), 0.0125], [Basis(), Vector3(0, 1.42, 0.152), 0.0125], [Basis(Vector3.UP, PI * 0.5), Vector3(0.182, 1.30, 0), 0.0125],
			[Basis(Vector3.UP, -PI * 0.5), Vector3(-0.182, 1.30, 0), 0.0125]]:
		var g: float = f[2]
		for zeile in 7:
			for sp in 17:
				if SOS[zeile][sp] == "1":
					var p := Vector2((sp - 8) * g, (3 - zeile) * g)
					var e := g * 0.52
					_flaeche(st, f[1] + f[0] * Vector3(p.x - e, p.y - e, 0), f[1] + f[0] * Vector3(p.x + e, p.y - e, 0), f[1] + f[0] * Vector3(p.x + e, p.y + e, 0),
						f[1] + f[0] * Vector3(p.x - e, p.y + e, 0), Color(0.68, 0.68, 0.67, 0.6))
	st.generate_normals()
	_menge(_farbe, Transform3D(Basis(Vector3.UP, float(q[3]) + 0.35), Vector3(q[0], q[2], q[1])))
	_netze["notruf"] = st.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)


func _daempfer(q: Array) -> void:
	## Anpralldämpfer an der Trenninselspitze: Rückwand, fünf Kammern, gelb-schwarze Nase
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 5:
		_kasten(st, Vector3(0, 0.47, -0.55 - i * 0.92), Vector3(0.62 + i * 0.06, 0.78, 0.80), Color(0.50, 0.51, 0.50) if i > 0 else Color(0.60, 0.42, 0.015))
	_kasten(st, Vector3(0, 0.47, -0.06), Vector3(0.60, 0.80, 0.14), Color(0.62, 0.44, 0.015))
	for i in 3:
		_kasten(st, Vector3(-0.2 + i * 0.2, 0.47, 0.012), Vector3(0.09, 0.80, 0.008), Color(0.02, 0.02, 0.02))
	st.generate_normals()
	_netze["daempfer"] = st.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)
	var xf := Transform3D(Basis(Vector3.UP, float(q[3])), Vector3(q[0], q[2], q[1]))
	_menge(_farbe, xf, Color(1, 0, 0, 0))
	var a := [Vector3(-0.35, 0, 0), Vector3(0.35, 0, 0), Vector3(0.45, 0, -4.7), Vector3(-0.45, 0, -4.7)]
	for i in 4:
		var u: Vector3 = xf * (a[i] as Vector3)
		var v: Vector3 = xf * (a[(i + 1) % 4] as Vector3)
		var o := Vector3(0, 0.9, 0)
		_faces.append_array([u, v, v + o, u, v + o, u + o])


func _laermschutz(q: Array) -> void:
	## [Höhe, Seite, Anfang x, z, danach die Pfostenpunkte alle 4 m]
	var h := float(q[0])
	var sd := float(q[1])
	var n := (q.size() - 4) / 2
	var art := 1.0 if h > 5.0 else 0.0            # 6-m-Wände aus Alukassetten, 4-m-Wände aus Holzbeton
	var b := _zelle(_wand, q[4], q[5], true)
	var fl := func(a: Vector3, c: Vector3, d: Vector3, e: Vector3, nrm: Vector3, u0: float, u1: float, y0: float, y1: float, wh: Vector2) -> void:
		var k: int = b["v"].size()
		b["v"].append_array([a, c, d, e])
		b["n"].append_array([nrm, nrm, nrm, nrm])
		b["uv"].append_array([Vector2(u0, y0), Vector2(u1, y0), Vector2(u1, y1), Vector2(u0, y1)])
		b["uv2"].append_array([wh, wh, wh, wh])
		b["i"].append_array([k, k + 1, k + 2, k, k + 2, k + 3])
	for i in n - 1:
		var p := Vector2(q[4 + i * 2], q[5 + i * 2])
		var r := Vector2(q[6 + i * 2], q[7 + i * 2])
		var l := p.distance_to(r)
		if l < 0.3:
			continue
		var t := (r - p) / l
		var m := Vector2(-t.y, t.x)
		# jedes Feld steht waagerecht, der Sockel gleicht das Gelände aus
		var g0 := terrain.height_at(p.x, p.y)
		var g1 := terrain.height_at(r.x, r.y)
		var y := (g0 + g1) * 0.5
		var u := minf(g0, g1) - y - 0.4
		var o := h
		for s: float in [-0.06, 0.06]:
			var a := Vector3(p.x + m.x * s, y, p.y + m.y * s)
			var c := Vector3(r.x + m.x * s, y, r.y + m.y * s)
			fl.call(a + Vector3(0, u, 0), c + Vector3(0, u, 0), c + Vector3(0, o, 0), a + Vector3(0, o, 0), Vector3(m.x, 0, m.y) * signf(s), 0.0, l, u, o, Vector2(h, art))
		var a0 := Vector3(p.x - m.x * 0.09, y + o, p.y - m.y * 0.09)
		var c0 := Vector3(r.x - m.x * 0.09, y + o, r.y - m.y * 0.09)
		var q0 := Vector3(m.x, 0, m.y) * 0.18
		fl.call(a0, c0, c0 + q0, a0 + q0, Vector3.UP, 0.0, l, 0.3, 0.3, Vector2(h, art))
		_wand_faces.append_array([Vector3(p.x, y + u, p.y), Vector3(r.x, y + u, r.y), Vector3(r.x, y + o, r.y), Vector3(p.x, y + u, p.y), Vector3(r.x, y + o, r.y), Vector3(p.x, y + o, p.y)])
		# HEB 180 zwischen den Feldern: Der Pfosten ist ein I, die Flansche liegen vor und hinter der Wand
		_menge(_pfosten, Transform3D(Basis(Vector3(m.x, 0, m.y), Vector3(0, h + 0.05 - u, 0), Vector3(m.x, 0, m.y).cross(Vector3.UP)), Vector3(p.x, y + u, p.y)), Color(2, sd, 0, 0))


static func _heb_netz() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_kasten(st, Vector3(-0.09, 0.5, 0), Vector3(0.014, 1.0, 0.18))
	_kasten(st, Vector3(0.09, 0.5, 0), Vector3(0.014, 1.0, 0.18))
	_kasten(st, Vector3(0, 0.5, 0), Vector3(0.18, 1.0, 0.009))
	st.generate_normals()
	return st.commit()


# --- Netze anlegen (Kachelfaden) ---------------------------------------------------------------------------------------------

static func _stoff(art: int) -> ShaderMaterial:
	if not _stoffe.has(art):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/autobahn_teil.gdshader")
		m.set_shader_parameter("art", art)
		_stoffe[art] = m
	var s: ShaderMaterial = _stoffe[art]
	return s


func fertig() -> void:
	var nt: Variant = terrain.material.get_shader_parameter("noise_tex")
	for art in 5:
		_stoff(art).set_shader_parameter("noise_tex", nt)
	_setzen(_decke, roads._ground_mat("res://shaders/autobahn.gdshader"), 0.0, DECKE)
	if not _platte.is_empty():
		if not _stoffe.has("platte"):
			var m := StandardMaterial3D.new()
			m.albedo_color = Color(0.55, 0.55, 0.535)
			m.roughness = 0.9
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
			_stoffe["platte"] = m
		_setzen(_platte, _stoffe["platte"], 0.0, 1200.0, true)
	var linie := roads._ground_mat("res://shaders/autobahn_linie.gdshader")
	linie.render_priority = 2
	_setzen(_linie, linie, 0.0, LINIE)
	var bankett := roads._ground_mat("res://shaders/autobahn_bankett.gdshader")
	bankett.render_priority = 1
	_setzen(_bankett, bankett, 0.0, 250.0)
	_setzen(_nah, _stoff(0), 0.0, NAH, true)
	_setzen(_fern, _stoff(0), NAH, FERN)
	_setzen(_wand, _stoff(3), 0.0, 1500.0, true)
	if not _netze.has("esp"):
		_netze["esp"] = _pfosten_netz(false)
		_netze["ddsp"] = _pfosten_netz(true)
		_netze["heb"] = _heb_netz()
		_netze["leit"] = _leit_netz()
		_netze["refl"] = _refl_netz()
	_mengen(_pfosten, func(c: Color) -> String: return ["esp", "ddsp", "heb"][int(c.r)], 1, {"esp": 170.0, "ddsp": 170.0, "heb": 700.0}, true)
	_mengen(_leit, func(_c: Color) -> String: return "leit", 2, {"leit": 320.0}, false)
	_mengen(_refl, func(_c: Color) -> String: return "refl", 4, {"refl": 260.0}, false)
	_mengen(_farbe, func(c: Color) -> String: return "daempfer" if c.r > 0.5 else "notruf", 4, {"daempfer": 500.0, "notruf": 450.0}, true)
	if not _deck_faces.is_empty():
		roads._static_faces(_deck_faces, "deck")
	if not _faces.is_empty():
		roads._static_faces(_faces, "guard")
	if not _wand_faces.is_empty():
		roads._static_faces(_wand_faces, "wall")
	if not _busch.is_empty():
		var g := [[], []]
		for k in _busch.size():
			g[0 if k % 3 else 1].append(_busch[k])
		for k in 2:
			GroundCover.add_shrubs(roads, ["strauch_b", "strauch_c"][k], g[k], 40.0, 380.0)
	if OS.has_environment("MAP44_AUTOBAHN_PRUEF"):
		(load("res://scripts/dev/autobahn_pruef.gd") as GDScript).call("laufen", self, OS.get_environment("MAP44_AUTOBAHN_PRUEF"))
	daten = {}


func _setzen(d: Dictionary, stoff: Material, von: float, bis: float, schatten := false) -> void:
	for k in d:
		var b: Dictionary = d[k]
		if (b["i"] as PackedInt32Array).is_empty():
			continue
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = b["v"]
		arr[Mesh.ARRAY_NORMAL] = b["n"]
		arr[Mesh.ARRAY_TEX_UV] = b["uv"]
		arr[Mesh.ARRAY_INDEX] = b["i"]
		if b.has("uv2"):
			arr[Mesh.ARRAY_TEX_UV2] = b["uv2"]
		if not (b["c"] as PackedColorArray).is_empty():
			arr[Mesh.ARRAY_COLOR] = b["c"]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		Ladetakt.netz(arr)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = stoff
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		var halb := RenderUtil.mesh_half(mesh)
		if von > 0.0:
			mi.visibility_range_begin = RenderUtil.cell_range(von, halb)
		mi.visibility_range_end = RenderUtil.cell_range(bis, halb)
		roads.add_child(mi)


func _mengen(d: Dictionary, name: Callable, art: int, weit: Dictionary, schatten: bool) -> void:
	for k in d:
		var teile := {}
		for i in (d[k][0] as Array).size():
			var n: String = name.call(d[k][1][i])
			if not teile.has(n):
				teile[n] = [[], []]
			teile[n][0].append(d[k][0][i])
			teile[n][1].append(d[k][1][i])
		for n: String in teile:
			var xfs: Array = teile[n][0]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = _netze[n]
			RenderUtil.fill_multimesh(mm, xfs, Transform3D.IDENTITY, [], teile[n][1])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = _stoff(art)
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = RenderUtil.cell_range(weit[n], RenderUtil.half_extent(xfs))
			roads.add_child(mi)
