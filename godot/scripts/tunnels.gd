class_name Tunnels
extends Node3D
## Befahrbare Straßentunnel einer Kachel (Pipeline tools/tunnels.py -> city["tunnels"], city["troughs"]).
##
## Jede Tunnelkette bekommt einen Querschnitt nach ihrer Bauweise (BAU): Rechteck für die Tunnel in offener Bauweise, Gewölbe für die
## bergmännischen Röhren der A 17. Die Breite folgt den Fahrstreifen aus LaneLayout, damit Linien, Bord und Verkehr zusammenpassen.
## Dazu kommen Kappen, Leuchten, Notrufkabinen, Fluchttüren, Lüfter, Portale und die Wände der offenen Rampen davor.
## Das sichtbare Gelände bleibt unverändert, der Gelände-Shader blendet es in der Röhre aus (mask_image). Das Kollisionsraster ist im
## Tunnelband abgesenkt (Pipeline), über der Röhre liegt ein Kollisionsdeckel in Geländehöhe.
## Tunnels.inside(p) sagt dem Hauptprogramm, dass der Spieler im Tunnel ist (sonst "unter dem Gelände" -> Rücksetzen).

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const Netz := preload("res://scripts/tunnel_netz.gd")
const Vorplatz := preload("res://scripts/tunnel_vorplatz.gd")   # Fahrbahn vor den Portalen am Waldschlößchen
const Bramsch := preload("res://scripts/tunnel_bramsch.gd")     # offene Tröge an beiden Enden des Tunnels Bramschstraße
const CLEAR := 4.5               # Halle am Brückenkopf Waldschlößchen, wie die Röhren dahinter
const ROOF := 0.6
const DUENN := 0.05              # Liegt der Boden mindestens so weit über der Innenseite, schließt er die Röhre selbst ab, ohne Deckenplatte
const WALL := 1.2
const SLAB := 0.5
const CELL := 32.0
const BORD := 0.15                   # Höhe der Kappen über der Fahrbahn
const ABSCHNITT := 160.0             # Länge eines Netzes in der Röhre
const EBENE := 1 << 17               # eigene Lichtebene: Die Leuchten der Röhre sind in den Wänden schon eingerechnet

## Bauweisen. form 0 Rechteck, 1 Gewölbe; h lichte Höhe; reihen, abstand, kraft, licht: Leuchten; hoehe: Oberkante des Anstrichs;
## rampe: Wände davor ("" keine); not/tuer: Abstand der Notrufkabinen und Fluchttüren; luefter: Abstand der Strahlventilatoren
const BAU := {
	"wald": {"form": 0, "h": 4.5, "reihen": 2, "abstand": 6.0, "kraft": 1.0, "licht": Color(1.0, 0.985, 0.955), "anstrich": Color(0.60, 0.60, 0.585), "hoehe": 3.3, "rampe": "platten", "not": 75.0, "tuer": 150.0, "luefter": 0.0, "signal": true},
	"berg": {"form": 1, "h": 4.8, "reihen": 2, "abstand": 9.0, "kraft": 1.9, "licht": Color(1.0, 0.95, 0.87), "anstrich": Color(0.54, 0.537, 0.52), "hoehe": 3.0, "rampe": "", "not": 150.0, "tuer": 300.0, "luefter": 150.0, "signal": true},
	"land": {"form": 0, "h": 5.2, "reihen": 2, "abstand": 9.0, "kraft": 1.7, "licht": Color(1.0, 0.985, 0.955), "anstrich": Color(0.56, 0.56, 0.545), "hoehe": 3.0, "rampe": "", "not": 0.0, "tuer": 0.0, "luefter": 0.0, "signal": false},
	"altf": {"form": 0, "h": 5.3, "reihen": 2, "abstand": 8.0, "kraft": 1.6, "licht": Color(1.0, 0.98, 0.945), "anstrich": Color(0.55, 0.55, 0.535), "hoehe": 3.0, "rampe": "beton", "not": 150.0, "tuer": 0.0, "luefter": 0.0, "signal": true},
	"bram": {"form": 0, "h": 4.8, "reihen": 2, "abstand": 7.0, "kraft": 1.2, "licht": Color(1.0, 0.93, 0.82), "anstrich": Color(0.48, 0.478, 0.46), "hoehe": 3.0, "rampe": "beton", "not": 150.0, "tuer": 300.0, "luefter": 0.0, "signal": true},
	"wien": {"form": 0, "h": 4.8, "reihen": 2, "abstand": 6.0, "kraft": 1.2, "licht": Color(1.0, 0.95, 0.87), "anstrich": Color(0.50, 0.498, 0.48), "hoehe": 3.2, "rampe": "wien", "not": 150.0, "tuer": 150.0, "luefter": 0.0, "signal": true},
	"stadt": {"form": 0, "h": 4.8, "reihen": 1, "abstand": 7.0, "kraft": 1.4, "licht": Color(1.0, 0.98, 0.945), "anstrich": Color(0.48, 0.48, 0.465), "hoehe": 2.6, "rampe": "beton", "not": 0.0, "tuer": 0.0, "luefter": 0.0, "signal": false},
}

static var _registry := {}          # instance_id -> Array [[Vector2 a, Vector2 b, float hw, float ya, float yb, float Höhe der Decke]]
static var _grid := {}              # Vector2i (32-m-Zelle) -> Array derselben Einträge (für inside() je Bild)
static var _mats := {}
static var _sperre := Mutex.new()
static var _portale: Array = []
static var _rand := {}                # Kachel -> Röhren aus der Nachbarkachel
static var _regen: Node3D = null
static var _takt := 0                # Zeitpunkt der nächsten Regenprüfung in ms

var terrain: Terrain
var _cor: Array = []
var _ketten: Array = []
var _fremd: Array = []               # Röhren der Nachbarkachel, deren Portal bis hierher reicht: nur Ausschnitt und Kollision
var _glatt: Array = []               # Rampen, neben deren Wänden das Kollisionsraster nicht ansteigen darf: [pts, halbe Breite, links, rechts]
var _belag := PackedVector3Array()    # Dreiecke neben den Rampenwänden, die das Geländematerial tragen (_belag_ablegen)
var _troege: Array = []              # Rampen, an deren Wänden das Gelände weichen muss: [pts, halbe Breite, links, rechts]
var _auflagen: Array = []            # Dächer und Platten über Löchern im Höhenmodell: [Vieleck, Höhe (Callable)]
var _zonen: Array = []               # weitere Flächen für die Maske: [Vieleck, Höhe (Callable), Art]
var _lights: Array = []              # [Ort, Farbe] der echten Lichtquellen für Fahrzeuge
# Kollisionsflächen als Member: Packed*Arrays werden in GDScript als Wert übergeben (Anhängen an einen
# Parameter ginge an einer Kopie verloren)
var _faces := PackedVector3Array()
var _lid := PackedVector3Array()
var _x0 := 0.0
var _z0 := 0.0


class Kette:
	var nr := 0
	var stil := "stadt"
	var bau: Dictionary
	var w := 7.0
	var p := PackedVector3Array()     # Achse in Fahrbahnhöhe
	var r := PackedVector3Array()     # rechts der Laufrichtung, waagerecht
	var versatz := PackedFloat32Array([0.0, 0.0])     # so weit liegen die Fahrstreifen vor dem Portal rechts von denen der Röhre
	var s := PackedFloat32Array()     # Strecke, null am Kachelrand: beide Kacheln zählen Leuchten und Fugen gleich
	var t := PackedFloat32Array()     # Tiefe ab dem nächsten Portal
	var box := PackedByteArray()
	var p0 := false
	var p1 := false
	var einbahn := true
	var autobahn := false
	var spuren := PackedFloat32Array()
	var ql := 0.0                     # Innenkante der linken und rechten Wand, Bordkanten
	var qr := 0.0
	var cl := 0.0
	var cr := 0.0
	var h := 4.8
	var rad := 0.0                    # Gewölbe: Halbmesser und Höhe des Mittelpunkts
	var hc := 0.0
	var von := 0                      # Stützpunkte, zwischen denen die Röhre gebaut wird
	var bis := 0
	## Anfang und Ende an einer gebogenen Wand: Strecke, ab der die Decke steht, 25 Werte von ql bis qr. Leer = gerades Portal
	var schnitt := [PackedFloat32Array(), PackedFloat32Array()]
	var rand := PackedFloat32Array([0.0, 0.0])        # Strecke der Portale aus der Karte, bis dorthin reicht die Fahrbahn der Straßendaten

	func beginn(ende: int, q: float) -> float:
		var tab: PackedFloat32Array = schnitt[ende]
		var f := clampf((q - ql) / (qr - ql), 0.0, 1.0) * (tab.size() - 1)
		var i := mini(int(f), tab.size() - 2)
		return lerpf(tab[i], tab[i + 1], f - i)

	## Strecken a bis b auf den Teil gekürzt, der an der Querlage q unter der Decke liegt. strasse: samt der Fahrbahn davor
	func innen(a: float, b: float, q: float, strasse := false) -> Vector2:
		if not (schnitt[0] as PackedFloat32Array).is_empty():
			a = maxf(a, minf(beginn(0, q), rand[0]) if strasse else beginn(0, q))
		if not (schnitt[1] as PackedFloat32Array).is_empty():
			b = minf(b, maxf(beginn(1, q), rand[1]) if strasse else beginn(1, q))
		return Vector2(a, b)

	## Hat ein Einbau von der Länge l an der Strecke x und der Querlage q Decke über sich?
	func ueberdeckt(x: float, q: float, l: float) -> bool:
		var g := innen(x - l, x + l, q)
		return g.y - g.x > l * 1.99

	## seitliche Lage der Markierung: am Portal wie auf der Decke davor, nach 50 m wie in der Röhre
	func dq(x: float) -> float:
		var v := 0.0
		if versatz[0] != 0.0:
			v += versatz[0] * (1.0 - smoothstep(0.0, 50.0, x - s[0]))
		if versatz[1] != 0.0:
			v += versatz[1] * (1.0 - smoothstep(0.0, 50.0, s[s.size() - 1] - x))
		return v

	func mitte() -> float:
		return (ql + qr) * 0.5

	## Decke über der Fahrbahn an der Querlage q
	func decke(q: float) -> float:
		if rad <= 0.0:
			return h
		var d := q - mitte()
		return hc + sqrt(maxf(rad * rad - d * d, 0.0))

	func ort(i: int, q: float, y: float) -> Vector3:
		return p[i] + r[i] * q + Vector3(0, y, 0)

	## Ort, rechts und Tiefe an der Strecke x
	func bei(x: float) -> Array:
		var i := clampi(s.bsearch(x) - 1, 0, s.size() - 2)
		var f := clampf((x - s[i]) / maxf(s[i + 1] - s[i], 0.01), 0.0, 1.0)
		return [p[i].lerp(p[i + 1], f), r[i].lerp(r[i + 1], f).normalized(), lerpf(t[i], t[i + 1], f), i]

	## Lage eines Punkts zur Kette: x Stützpunkt mit Bruchteil, y quer (rechts +), z Abstand zum Lichtraum
	func lage(q: Vector2, a := 0, b := -1) -> Vector3:
		var best := INF
		var res := Vector3(0, 0, INF)
		for i in range(a, (p.size() if b < 0 else b + 1) - 1):
			var u := Vector2(p[i].x, p[i].z)
			var ab := Vector2(p[i + 1].x, p[i + 1].z) - u
			var f := clampf((q - u).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
			var d := q.distance_squared_to(u + ab * f)
			if d < best:
				best = d
				var lat := (q - u - ab * f).dot(Vector2(r[i].x, r[i].z))
				res = Vector3(i + f, lat, maxf(sqrt(d) - maxf(-ql, qr), 0.0))
		return res

	func hoehe(st: float) -> float:
		var i := clampi(int(st), 0, p.size() - 2)
		return lerpf(p[i].y, p[i + 1].y, st - i)


static func inside(p: Vector3) -> bool:
	## Liegt p im Lichtraum einer geladenen Tunnelröhre? (Spieler-Rücksetzen, KI-Höhe)
	var cell: Array = _grid.get(Vector2i(floori(p.x / CELL), floori(p.z / CELL)), [])
	if cell.is_empty():
		return false
	var q := Vector2(p.x, p.z)
	for c in cell:
		var a: Vector2 = c[0]
		var b: Vector2 = c[1]
		var ab := b - a
		var l2 := ab.length_squared()
		if l2 < 1e-6:
			continue
		var t := clampf((q - a).dot(ab) / l2, 0.0, 1.0)
		if q.distance_to(a + ab * t) > float(c[2]):
			continue
		var y: float = lerpf(float(c[3]), float(c[4]), t)
		# nur bis zur Decke: Wer auf der Straße über der Röhre steht, ist nicht im Tunnel
		if p.y > y - 3.0 and p.y < y + float(c[5]) + 0.1:
			return true
	return false


static func _rebuild_grid() -> void:
	_grid.clear()
	for k in _registry:
		for c in _registry[k]:
			var a: Vector2 = c[0]
			var b: Vector2 = c[1]
			var r: float = float(c[2])
			for cx in range(floori((minf(a.x, b.x) - r) / CELL), floori((maxf(a.x, b.x) + r) / CELL) + 1):
				for cz in range(floori((minf(a.y, b.y) - r) / CELL), floori((maxf(a.y, b.y) + r) / CELL) + 1):
					var key := Vector2i(cx, cz)
					if not _grid.has(key):
						_grid[key] = []
					(_grid[key] as Array).append(c)


func _enter_tree() -> void:
	if not _cor.is_empty():
		_registry[get_instance_id()] = _cor
		_rebuild_grid()


func _exit_tree() -> void:
	if _registry.erase(get_instance_id()):
		_rebuild_grid()
	if is_instance_valid(_regen):
		_regen.visible = true


func _process(_delta: float) -> void:
	## Kein Regen in der Röhre: Die Tropfen fallen rund um die Kamera, ohne die Decke zu kennen. Achtmal je Sekunde prüft die Kachel,
	## die gerade an der Reihe ist, für alle (auch für die Durchfahrten aus altstadt.gd, die nur im Register stehen)
	var jetzt := Time.get_ticks_msec()
	if jetzt < _takt:
		return
	_takt = jetzt + 120
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	if not is_instance_valid(_regen):
		_takt = jetzt + 1000
		_regen = get_tree().root.find_child("Rain", true, false) as Node3D
		if _regen == null:
			return
	_regen.visible = not inside(cam.global_position)


static func _mat(key: String, k: Kette = null) -> Material:
	## Werkstoffe je Bauteil und Bauweise, für alle Kacheln dieselben
	var name := key if k == null else "%s|%s|%.2f|%.2f|%.2f" % [key, k.stil, k.ql, k.qr, k.h]
	_sperre.lock()
	var da = _mats.get(name)
	_sperre.unlock()
	if da != null:
		return da
	var m: Material
	match key:
		"beton":
			m = BridgeParts.concrete(true, true)
		"wien":
			m = BridgeParts.concrete(true, true, true)
		"pflaster":
			m = TexLib.tri_material("paving_sandstone", 1.05)
		"gras":
			m = TexLib.tri_material("grass_wild", 0.62)
		"zeichen":
			var z := ShaderMaterial.new()
			z.shader = load("res://shaders/tunnel_zeichen.gdshader")
			z.set_shader_parameter("blatt", load("res://assets/textures/tunnel/zeichen.png"))
			m = z
		_:
			var sm := ShaderMaterial.new()
			sm.shader = load("res://shaders/tunnel.gdshader")
			var teil: int = {"wand": 0, "fahrbahn": 1, "kappe": 2, "platten": 3, "stirn": 3, "mauer": 3, "einbau": 4, "hallenwand": 0, "hallenboden": 1, "hallenkappe": 2, "hallenlinie": 4}[key]
			sm.set_shader_parameter("teil", teil)
			sm.set_shader_parameter("tex_farbe", TexLib.texture("asphalt_worn" if teil == 1 else "concrete", "albedo"))
			sm.set_shader_parameter("tex_normale", TexLib.texture("asphalt_worn" if teil == 1 else "concrete", "normal"))
			if key == "stirn":
				sm.set_shader_parameter("platten_farbe", Vector3(0.40, 0.388, 0.36))      # helle Stirnwand am Brückenkopf (Foto 2013)
				sm.set_shader_parameter("platten_mass", Vector2(5.0, 2.4))
			if key == "mauer":
				sm.set_shader_parameter("mauerkarte", true)
			if key.begins_with("hallen"):
				sm.set_shader_parameter("gebacken", true)
			if k != null:
				var b := k.bau
				var o := k.decke(k.mitte() + _reihe(k)) - 0.22
				sm.set_shader_parameter("reihe", Vector4(_reihe(k), o, float(b["abstand"]), k.mitte()))
				sm.set_shader_parameter("lampe", b["licht"])
				sm.set_shader_parameter("kraft", float(b["kraft"]))
				sm.set_shader_parameter("anstrich", Vector3((b["anstrich"] as Color).r, (b["anstrich"] as Color).g, (b["anstrich"] as Color).b))
				sm.set_shader_parameter("hoehe", float(b["hoehe"]))
				if k.autobahn:
					sm.set_shader_parameter("vorn", Vector3(0.112, 0.110, 0.106))      # heller Belag der Autobahndecken davor
				elif k.stil == "bram":
					sm.set_shader_parameter("vorn", Vector3(0.090, 0.0885, 0.0805))      # hier stoßen beide Beläge in der Sonne aneinander
			m = sm
	_sperre.lock()
	if not _mats.has(name):
		_mats[name] = m
	m = _mats[name]
	_sperre.unlock()
	return m


## Stützmauern der Karte neben den Rampen am Waldschlößchen (walls.gd) in denselben Fertigteilplatten wie die Rampenwände hier
static func rampenmauer() -> Material:
	var m := _mat("mauer")
	return m


static func _reihe(k: Kette) -> float:
	if int(k.bau["reihen"]) < 2:
		return 0.0
	return minf((k.qr - k.ql) * 0.30, 3.2) if k.rad <= 0.0 else k.rad * 0.55


static func _stil(name: String, q: Array) -> String:
	if name.begins_with("Waldschl") or (float(q[0]) > 3000.0 and float(q[0]) < 3700.0 and float(q[1]) > -2300.0 and float(q[1]) < -1700.0):
		return "wald"
	if name.begins_with("Tunnel Dölzschen") or name.begins_with("Tunnel Coschütz"):
		return "berg"
	if name.begins_with("Landschaftstunnel"):
		return "land"
	if name.begins_with("Tunnel Altfranken") or (name == "" and float(q[0]) < -5000.0):
		return "altf"
	if name.begins_with("Tunnel Bramsch"):
		return "bram"
	if name.begins_with("Wiener Platz"):
		return "wien"
	return "stadt"


## Randstreifen, Streifenbreite, Rand rechts für Traffic.mw_layout: In den Röhren liegen die Fahrstreifen mittig. Aus der Breite der Karte
## geschätzt bliebe rechts Platz für einen Standstreifen, den es dort nicht gibt
static func mittig(streifen: int, w: float) -> Vector3:
	var rand := maxf((w - streifen * 3.75) * 0.5, 0.2)
	return Vector3(rand, (w - 2.0 * rand) / streifen, rand)


## Versatz der Autobahndecken an den Portalen (tools/tunnel_anschluss.py)
static func _nachbarn(kachel: String) -> Array:
	_anschluesse()
	return _rand.get(kachel, [])


static func _anschluesse() -> Array:
	_sperre.lock()
	if _portale.is_empty():
		var js = JSON.parse_string(FileAccess.get_file_as_string("res://assets/strasse/tunnel_anschluss.json"))
		_portale = js["portale"] if js is Dictionary else [[0.0, 0.0, 0.0, 0.0]]
		_rand = js.get("nachbar", {}) if js is Dictionary else {}
	var res := _portale
	_sperre.unlock()
	return res


func _kette(tn: Dictionary, nr: int) -> Kette:
	var k := Kette.new()
	var pts: Array = tn["pts"]
	var n := pts.size()
	k.nr = nr
	k.stil = _stil(String(tn.get("name", "")), pts[0])
	k.bau = BAU[k.stil]
	k.w = float(tn["w"])
	k.p0 = bool(tn.get("p0", false))
	k.p1 = bool(tn.get("p1", false))
	k.bis = n - 1
	for q: Array in pts:
		k.p.append(Vector3(float(q[0]), float(q[2]), float(q[1])))
	for v in tn["box"]:
		k.box.append(int(v))
	for i in n:
		var tg := k.p[mini(i + 1, n - 1)] - k.p[maxi(i - 1, 0)]
		tg.y = 0.0
		tg = tg.normalized()
		k.r.append(Vector3(-tg.z, 0, tg.x))
	# Strecke ab der Kachelgrenze
	var cum := PackedFloat32Array([0.0])
	var null_bei := 0
	for i in n - 1:
		cum.append(cum[i] + Vector2(k.p[i].x, k.p[i].z).distance_to(Vector2(k.p[i + 1].x, k.p[i + 1].z)))
		if null_bei == 0 and _drin(k.p[i]) != _drin(k.p[i + 1]):
			null_bei = i + 1
	for i in n:
		k.s.append(cum[i] - cum[null_bei])
	# Ein Ende ohne Portal ist entweder am Kachelrand (+ 30 m) abgeschnitten oder das Portal liegt knapp in der Nachbarkachel
	var a0 := 0.0 if k.p0 or _ueber(k.p[0]) < 27.5 else 200.0
	var a1 := 0.0 if k.p1 or _ueber(k.p[n - 1]) < 27.5 else 200.0
	for i in n:
		k.t.append(minf(cum[i] + a0, cum[n - 1] - cum[i] + a1))
	# Fahrstreifen: aus derselben Quelle wie Markierung und Verkehr
	var name := String(tn.get("name", ""))
	k.autobahn = k.stil in ["berg", "land", "altf"]
	k.einbahn = not (k.stil == "stadt")
	var lanes := 2
	if k.stil == "stadt":
		lanes = 4 if k.w > 11.0 else 2
	elif k.autobahn and k.w > 12.0:
		lanes = 3
	elif k.stil == "wald" and (k.w < 6.5 or k.p[0].x > 3284.0 and name == ""):
		lanes = 1
	var e := {"cls": "motorway" if k.autobahn else "secondary", "oneway": 1 if k.einbahn else 0, "lanes": lanes, "width": k.w, "pl": 0.0, "pr": 0.0}
	var hw := k.w * 0.5
	if k.autobahn:
		e["ab"] = mittig(lanes, k.w)
		for ende in 2:
			var o := _xz(k.p[0 if ende == 0 else n - 1])
			for q: Array in _anschluesse():
				if o.distance_to(Vector2(q[0], q[1])) < 3.0:
					var re := k.r[0 if ende == 0 else n - 1]
					k.versatz[ende] = Vector2(q[2], q[3]).dot(Vector2(re.x, re.z))
	if k.einbahn:
		k.spuren = LaneLayout.borders(e, 1)
	else:
		var re := LaneLayout.borders(e, 1)
		for q in range(re.size() - 1, 0, -1):
			k.spuren.append(-re[q])
		k.spuren.append_array(re)
	if k.autobahn:
		# RQ 26t: Randstreifen, Hochbord, Notgehweg, kein Standstreifen
		k.cl = maxf(k.spuren[0] - 0.5, -hw)
		k.cr = minf(k.spuren[k.spuren.size() - 1] + 0.8, hw)
		k.ql = maxf(k.cl - 0.95, -hw - 0.95)
		k.qr = minf(k.cr + 1.0, hw + 0.95)
	else:
		k.cl = -hw + 0.12
		k.cr = hw - 0.12
		k.ql = -hw - 0.35
		k.qr = hw + 0.35
	k.h = float(k.bau["h"])
	if name.begins_with("Tschirnhaus"):
		k.h = 4.4                                     # über dieser Röhre liegen stellenweise nur 4,45 m bis zur Wiese
	if int(k.bau["form"]) == 1:
		var b := (k.qr - k.ql) * 0.5
		k.hc = clampf(7.6 - b, 0.4, 1.7)                    # dreistreifig flacher gewölbt
		k.rad = sqrt(b * b + (k.hc - BORD) * (k.hc - BORD))
		k.h = k.hc + k.rad
	return k


func _drin(q: Vector3) -> bool:
	return q.x >= _x0 and q.x < _x0 + 2000.0 and q.z >= _z0 and q.z < _z0 + 2000.0


## Wie weit liegt q außerhalb der Kachel?
func _ueber(q: Vector3) -> float:
	return maxf(maxf(_x0 - q.x, q.x - _x0 - 2000.0), maxf(_z0 - q.z, q.z - _z0 - 2000.0))


func _in_other(p: Vector3, own: int, margin := 0.3) -> bool:
	## Liegt p im Lichtraum einer anderen Tunnelkette dieser Kachel?
	for k: Kette in _ketten:
		if k.nr == own:
			continue
		var l := k.lage(Vector2(p.x, p.z))
		if l.y > k.ql + margin and l.y < k.qr - margin and l.x > 0.0 and l.x < k.p.size() - 1.001 and absf(k.hoehe(l.x) - p.y) < 5.0:
			return true
	return false


func build(t: Terrain, data: Array, ctr: Vector2) -> void:
	terrain = t
	if data.is_empty():
		return
	_x0 = ctr.x - 1000.0
	_z0 = ctr.y - 1000.0
	for i in data.size():
		_ketten.append(_kette(data[i], i))
	for tn: Dictionary in _nachbarn("%d_%d" % [roundi((ctr.x + 410000.0) / 1000.0), roundi((5655200.0 - ctr.y) / 1000.0)]):
		_fremd.append(_kette(tn, -1))
	_waldschloesschen()
	var kachel := "%d_%d" % [roundi((ctr.x + 410000.0) / 1000.0), roundi((5655200.0 - ctr.y) / 1000.0)]
	Bramsch.vorbereiten(self, kachel)
	for k: Kette in _ketten:
		_roehre(k)
		for ende in 2:
			if (k.p0 if ende == 0 else k.p1) and not k.has_meta("halle%d" % ende):
				if k.rad > 0.0:
					_portal_gewoelbe(k, ende)
				else:
					_portal_kasten(k, ende)
	Bramsch.bauen(self, kachel)
	for l: Array in ([] if OS.has_environment("DRESDEN_NOTUNLIGHT") else _lights):
		var ol := OmniLight3D.new()
		ol.position = l[0]
		ol.omni_range = 14.0
		ol.light_energy = 1.5
		ol.light_color = l[1]
		ol.shadow_enabled = false
		ol.light_cull_mask = 0xFFFFF & ~EBENE
		ol.distance_fade_enabled = true
		ol.distance_fade_begin = 55.0
		ol.distance_fade_length = 20.0
		add_child(ol)
	_koerper([_faces, _lid])
	_faces = PackedVector3Array()
	_lid = PackedVector3Array()
	for a: Array in _auflagen:
		_auflegen(a[0], a[1])
	_auflagen.clear()


## Das Höhenmodell fällt an vielen Überdeckungen bis auf die Fahrbahn der Röhre. Was danach gebaut wird (Haltestellen, Mauern, Masten),
## fragt Terrain.height_at und stünde sonst im Tunnel: Bei Altfranken reichte die Seitenwand eines Bahnsteigs quer über einen
## Fahrstreifen. Die Dächer kommen deshalb in dieselbe Liste wie die Decks der kurzen Brücken
func _auflegen(pg: PackedVector2Array, y: Callable) -> void:
	var box := Rect2(pg[0], Vector2.ZERO)
	for q in pg:
		box = box.expand(q)
	var w := terrain.grid_w
	var weiter: Array = Geometry2D.offset_polygon(pg, 1.5)
	if weiter.is_empty() or w != 2000:
		return
	var aussen: PackedVector2Array = weiter[0]
	for r in range(maxi(floori(box.position.y - _z0) - 2, 0), mini(ceili(box.end.y - _z0) + 2, w)):
		for c in range(maxi(floori(box.position.x - _x0) - 2, 0), mini(ceili(box.end.x - _x0) + 2, w)):
			var q := Vector2(_x0 + c + 0.5, _z0 + r + 0.5)
			var i := r * w + c
			if terrain.heights[i] < float(y.call(q)) - 0.3 and Geometry2D.is_point_in_polygon(q, aussen):
				terrain.over[i] = y.call(q)
	for r in range(maxi(floori((box.position.y - _z0) * 4.0), 0), mini(ceili((box.end.y - _z0) * 4.0), w * 4)):
		for c in range(maxi(floori((box.position.x - _x0) * 4.0), 0), mini(ceili((box.end.x - _x0) * 4.0), w * 4)):
			var q := Vector2(_x0 + (c + 0.5) * 0.25, _z0 + (r + 0.5) * 0.25)
			if Geometry2D.is_point_in_polygon(q, pg) and terrain.ground_at(q.x, q.y) < float(y.call(q)) - 0.3:
				terrain.on_deck[r * w * 4 + c] = true


func _koerper(flaechen: Array) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = 1
	for fc: PackedVector3Array in flaechen:
		if fc.is_empty():
			continue
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(fc)
		cs.shape = sh
		body.add_child(cs)
	add_child(body)


## Netze eines Abschnitts: name -> Netz. weit = Sichtweite
func _ablegen(teile: Dictionary, k: Kette, weit: float) -> void:
	var fest := ArrayMesh.new()
	var klein := ArrayMesh.new()
	for name: String in teile:
		var nz: Netz = teile[name]
		if nz.leer():
			continue
		var ziel := klein if name in ["einbau", "zeichen", "hallenlinie"] else fest
		nz.in_netz(ziel, _mat(name, k if name in ["wand", "fahrbahn", "kappe", "einbau", "hallenwand", "hallenboden", "hallenkappe", "hallenlinie"] else null))
	for m: ArrayMesh in [fest, klein]:
		if m.get_surface_count() == 0:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.layers = EBENE
		mi.visibility_range_end = weit if m == fest else minf(weit, 420.0)
		# Decke und Wände sind einseitig: beidseitig Schatten werfen, sonst scheint die Sonne durch den Hang in die Röhre
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if m == fest else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(mi)


func _neu() -> Dictionary:
	var d := {}
	for n in ["fahrbahn", "wand", "kappe", "einbau", "zeichen", "beton", "platten", "stirn", "wien", "pflaster", "gras", "hallenwand", "hallenboden", "hallenkappe", "hallenlinie"]:
		d[n] = Netz.new()
	return d


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	_faces.append_array(PackedVector3Array([a, b, c, a, c, d]))


# ---------------------------------------------------------------------------------------------------------------- Röhre

## Querschnitt als Strecken: [Netz, q0, h0, q1, h1, Normale 0, Normale 1, Abwicklung 0, Abwicklung 1]
func _querschnitt(k: Kette) -> Array:
	var res := []
	var lo := 0.02
	res.append(["fahrbahn", k.cl, lo, k.cr, lo, Vector2.UP * -1.0, Vector2.UP * -1.0, k.cl, k.cr])
	res.append(["kappe", k.cl, lo, k.cl, BORD, Vector2(1, 0), Vector2(1, 0), 0.0, BORD])
	res.append(["kappe", k.ql, BORD, k.cl, BORD, Vector2(0, 1), Vector2(0, 1), BORD, BORD + k.cl - k.ql])
	res.append(["kappe", k.cr, lo, k.cr, BORD, Vector2(-1, 0), Vector2(-1, 0), 0.0, BORD])
	res.append(["kappe", k.cr, BORD, k.qr, BORD, Vector2(0, 1), Vector2(0, 1), BORD, BORD + k.qr - k.cr])
	if k.rad <= 0.0:
		var v := 0.35                              # Voute zwischen Wand und Decke
		var w := Vector2(0.7071, -0.7071)
		res.append(["wand", k.ql, BORD, k.ql, k.h - v, Vector2(1, 0), Vector2(1, 0), BORD, k.h - v])
		res.append(["wand", k.ql, k.h - v, k.ql + v, k.h, w, w, k.h - v, k.h + 0.14])
		res.append(["wand", k.ql + v, k.h, k.qr - v, k.h, Vector2(0, -1), Vector2(0, -1), k.h + 0.14, k.h + 0.14 + k.qr - k.ql - 2.0 * v])
		res.append(["wand", k.qr - v, k.h, k.qr, k.h - v, Vector2(-w.x, w.y), Vector2(-w.x, w.y), k.h + 0.14, k.h - v])
		res.append(["wand", k.qr, k.h - v, k.qr, BORD, Vector2(-1, 0), Vector2(-1, 0), k.h - v, BORD])
		return res
	var a0 := asin((BORD - k.hc) / k.rad)
	var a1 := PI - a0
	var zahl := 18
	for j in zahl:
		var u := lerpf(a1, a0, float(j) / zahl)
		var v := lerpf(a1, a0, float(j + 1) / zahl)
		var m := k.mitte()
		res.append(["wand", m + cos(u) * k.rad, k.hc + sin(u) * k.rad, m + cos(v) * k.rad, k.hc + sin(v) * k.rad,
			-Vector2(cos(u), sin(u)), -Vector2(cos(v), sin(v)), k.rad * (a1 - u), k.rad * (a1 - v)])
	return res


static func _farbe(nq: float, nh: float, tief: float, e := 0.0) -> Color:
	return Color(nq * 0.5 + 0.5, nh * 0.5 + 0.5, e, clampf(tief / 64.0, 0.0, 1.0))


func _roehre(k: Kette) -> void:
	var n := k.p.size()
	if n < 2:
		return
	var profil := _querschnitt(k)
	var teile := _neu()
	var schritt := 2 if k.rad > 0.0 and n > 100 else 1        # die langen Röhren der A 17 sind fast gerade
	var anfang := k.von
	var i := k.von
	while i < k.bis:
		var j := mini(i + schritt, k.bis)
		if not _drin((k.p[i] + k.p[j]) * 0.5):
			if schritt == 2 and j == i + 2 and (_drin((k.p[i] + k.p[i + 1]) * 0.5) or _drin((k.p[i + 1] + k.p[j]) * 0.5)):
				j = i + 1                                      # an der Kachelgrenze genau absetzen
			if not _drin((k.p[i] + k.p[j]) * 0.5):
				if k.s[i] > k.s[anfang]:                       # hier verlässt die Kette die Kachel
					_einbauten(k, k.s[anfang], k.s[i], teile)
					_ablegen(teile, k, 1100.0)
					teile = _neu()
				i = j
				anfang = i
				continue
		if schritt == 2 and j == i + 2 and not (_drin((k.p[i] + k.p[i + 1]) * 0.5) and _drin((k.p[i + 1] + k.p[j]) * 0.5)):
			j = i + 1
		if k.s[i] - k.s[anfang] >= ABSCHNITT:
			_einbauten(k, k.s[anfang], k.s[i], teile)
			_ablegen(teile, k, 1100.0)
			teile = _neu()
			anfang = i
		for st: Array in profil:
			var nz: Netz = teile[st[0]]
			var i0 := nz.v.size()
			for e: Array in [[i, 1, 2, 5, 7], [j, 1, 2, 5, 7], [j, 3, 4, 6, 8], [i, 3, 4, 6, 8]]:
				var m: int = e[0]
				var q: float = st[e[1]]
				var h: float = st[e[2]]
				var no: Vector2 = st[e[3]]
				nz.punkt(k.ort(m, q, h), k.r[m] * no.x + Vector3(0, no.y, 0), Vector2(k.s[m], st[e[4]]), Vector2(q, h), _farbe(no.x, no.y, k.t[m]))
			nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
		_koll(k, i, j)
		_dach(k, i, j, teile)
		i = j
	if k.s[i] > k.s[anfang]:
		_einbauten(k, k.s[anfang], k.s[i], teile)
		_ablegen(teile, k, 1100.0)
	for a in k.p.size() - 1:
		# vor einer gebogenen Wand liegt die verlängerte Achse im Freien
		if not (k.schnitt[0] as PackedFloat32Array).is_empty() and k.s[a] < k.beginn(0, 0.0) or not (k.schnitt[1] as PackedFloat32Array).is_empty() and k.s[a + 1] > k.beginn(1, 0.0):
			continue
		if _drin((k.p[a] + k.p[a + 1]) * 0.5):
			_cor.append([Vector2(k.p[a].x, k.p[a].z), Vector2(k.p[a + 1].x, k.p[a + 1].z), maxf(k.w * 0.5, maxf(-k.ql, k.qr)) + WALL + 0.5, k.p[a].y, k.p[a + 1].y, k.h])


func _koll(k: Kette, i: int, j: int) -> void:
	_quad(k.ort(i, k.ql, 0.02), k.ort(j, k.ql, 0.02), k.ort(j, k.qr, 0.02), k.ort(i, k.qr, 0.02))
	for sd: Array in [[k.ql, k.cl], [k.cr, k.qr]]:                       # Kappen mit flacher Bordkante
		var a: float = sd[0]
		var b: float = sd[1]
		var a1 := a if a == k.ql else a + 0.08
		var b1 := b - 0.08 if a == k.ql else b
		_quad(k.ort(i, a1, BORD), k.ort(j, a1, BORD), k.ort(j, b1, BORD), k.ort(i, b1, BORD))
		if a == k.ql:
			_quad(k.ort(i, b1, BORD), k.ort(j, b1, BORD), k.ort(j, b, 0.02), k.ort(i, b, 0.02))
		else:
			_quad(k.ort(i, a, 0.02), k.ort(j, a, 0.02), k.ort(j, a1, BORD), k.ort(i, a1, BORD))
	for q: float in [k.ql, k.qr]:
		_quad(k.ort(i, q, -0.2), k.ort(j, q, -0.2), k.ort(j, q, k.decke(q) if k.rad <= 0.0 else 3.4), k.ort(i, q, k.decke(q) if k.rad <= 0.0 else 3.4))
	var o := k.h if k.rad <= 0.0 else k.h - 0.6
	_quad(k.ort(i, k.ql, o), k.ort(j, k.ql, o), k.ort(j, k.qr, o), k.ort(i, k.qr, o))


## Kasten über flach überdeckten Abschnitten und Kollisionsdeckel in Geländehöhe (das Kollisionsraster ist im Band abgesenkt)
func _dach(k: Kette, i: int, j: int, teile: Dictionary) -> void:
	var ow := k.w * 0.5 + WALL + 1.0
	var links := minf(k.ql - 0.5, -ow)
	var rechts := maxf(k.qr + 0.5, ow)
	var a := k.ql - 0.5
	var b := k.qr + 0.5
	# Quer dicht abgetastet: Der Deckel trägt Wagen und Fußgänger auf der Straße darüber
	var felder := 4 if k.rad > 0.0 else 14
	var frei := false
	var zeilen := []
	var oben := []
	for m: int in [i, j]:
		var z := PackedVector3Array()
		var g := PackedFloat32Array()
		var hoechst := -99.0
		var zu := true
		for u in felder + 1:
			var q := lerpf(links, rechts, float(u) / felder)
			var o := k.ort(m, q, 0.0)
			o.y = terrain.height_at(o.x, o.z)
			z.append(o)
			g.append(o.y - k.p[m].y)
			if q >= a and q <= b:
				hoechst = maxf(hoechst, g[u])
				if g[u] < k.decke(clampf(q, k.ql, k.qr)) + DUENN:
					zu = false
		# Oberkante über der Fahrbahn. Wo der Boden daneben oder darüber höher liegt als die Innenseite, bleibt sie darunter: Mit
		# festen 0,6 m lagen auf der Waldschlößchenstraße (Überdeckung 5,0 m) die Deckenplatten frei auf der Fahrbahn
		var dach := k.h + ROOF
		if hoechst > k.h:
			dach = clampf(hoechst - 0.06, k.h + DUENN, k.h + ROOF)
		oben.append(dach)
		if not zu:
			frei = true
			for u in felder + 1:
				var q := lerpf(links, rechts, float(u) / felder)
				if q >= a and q <= b or k.rad <= 0.0 and g[u] < k.h - 1.0:
					z[u].y = k.p[m].y + maxf(g[u], dach if k.rad <= 0.0 else k.decke(clampf(q, k.ql, k.qr)) + 0.5)
		zeilen.append(z)
	for u in felder:
		_lid.append_array(PackedVector3Array([zeilen[0][u], zeilen[1][u], zeilen[1][u + 1], zeilen[0][u], zeilen[1][u + 1], zeilen[0][u + 1]]))
	if not frei:
		# Das abgesenkte Kollisionsraster reicht bis zu einen Meter weiter als die Wand, dort blieb ein Spalt offen
		for sd: float in [-1.0, 1.0]:
			var e := []
			for v: Vector2i in [Vector2i(i, 0), Vector2i(j, 0), Vector2i(j, 1), Vector2i(i, 1)]:
				var o := k.ort(v.x, (links if sd < 0.0 else rechts) + sd * v.y, 0.0)
				o.y = terrain.height_at(o.x, o.z)
				e.append(o)
			_lid.append_array(PackedVector3Array([e[0], e[1], e[2], e[0], e[2], e[3]]))
		return
	var u0 := _xz(k.ort(i, links, 0.0))
	var u1 := _xz(k.ort(j, links, 0.0))
	var hoch0: float = k.p[i].y + (float(oben[0]) if k.rad <= 0.0 else k.h + 0.5)
	var hoch1: float = k.p[j].y + (float(oben[1]) if k.rad <= 0.0 else k.h + 0.5)
	var laengs := _xz(k.p[j] - k.p[i])
	var fuss := _xz(k.p[i])
	_auflagen.append([PackedVector2Array([u0, u1, _xz(k.ort(j, rechts, 0.0)), _xz(k.ort(i, rechts, 0.0))]),
		func(q: Vector2) -> float: return lerpf(hoch0, hoch1, clampf((q - fuss).dot(laengs) / maxf(laengs.length_squared(), 0.01), 0.0, 1.0))])
	# sichtbarer Kasten: Außenwände bis unter das Gelände, Decke oben
	var nz: Netz = teile["beton"]
	var auf := Vector3.UP
	if k.rad <= 0.0:
		var o0: float = oben[0]
		var o1: float = oben[1]
		_wandstueck(nz, k.ort(i, a, o0), k.ort(j, a, o1), k.ort(i, a, -1.1), k.ort(j, a, -1.1), -k.r[i], k.s[i], k.s[j])
		_wandstueck(nz, k.ort(i, b, o0), k.ort(j, b, o1), k.ort(i, b, -1.1), k.ort(j, b, -1.1), k.r[i], k.s[i], k.s[j])
		_deckel(nz, k.ort(i, a, o0), k.ort(j, a, o1), k.ort(j, b, o1), k.ort(i, b, o0), auf, k.s[i])
		return
	var ra := k.rad + 0.5
	for u in 10:
		var w0 := PI * u / 10.0
		var w1 := PI * (u + 1) / 10.0
		var na := k.r[i] * cos((w0 + w1) * 0.5) + auf * sin((w0 + w1) * 0.5)
		_deckel(nz, k.ort(i, k.mitte() + cos(w0) * ra, k.hc + sin(w0) * ra), k.ort(j, k.mitte() + cos(w0) * ra, k.hc + sin(w0) * ra),
			k.ort(j, k.mitte() + cos(w1) * ra, k.hc + sin(w1) * ra), k.ort(i, k.mitte() + cos(w1) * ra, k.hc + sin(w1) * ra), na, k.s[i])


## Wandstück mit den Koordinaten von bridge_concrete (wall_uv) und tunnel.gdshader (Platten): UV.x bzw. UV.y = Abstand zur Oberkante
func _wandstueck(nz: Netz, oa: Vector3, ob: Vector3, ua: Vector3, ub: Vector3, no: Vector3, s0: float, s1: float, platten := false) -> void:
	var i0 := nz.v.size()
	for e: Array in [[oa, s0, 0.0], [ob, s1, 0.0], [ub, s1, ob.y - ub.y], [ua, s0, oa.y - ua.y]]:
		nz.punkt(e[0], no, Vector2(e[1], e[2]) if platten else Vector2(e[2], 0.0), Vector2(0, 1.5) if platten else Vector2(e[1], 1.0), Color(0.5, 0.5, 0, 0))
	nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)


## Waagerechte Betonfläche (Abdeckung, Dach)
func _deckel(nz: Netz, a: Vector3, b: Vector3, c: Vector3, d: Vector3, no: Vector3, s0: float) -> void:
	var i0 := nz.v.size()
	var l := a.distance_to(b)
	var br := a.distance_to(d)
	for e: Array in [[a, 0.0, 0.0], [b, l, 0.0], [c, l, br], [d, 0.0, br]]:
		nz.punkt(e[0], no, Vector2(e[2] * 0.1, 1.0), Vector2(s0 + float(e[1]), 1.0), Color(0.5, 1.0, 0, 0))
	nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)


# ------------------------------------------------------------------------------------------------------------ Einbauten

func _ab(x: float, abstand: float) -> float:
	return ceilf(x / abstand) * abstand


func _linie(k: Kette, teile: Dictionary, q: float, breit: float, a: float, b: float, name := "einbau", farbe := Color(0.62, 0.62, 0.60, 0.1)) -> void:
	## Markierung längs der Achse, alle höchstens 4 m gestützt
	var nz: Netz = teile[name]
	var g := k.innen(a, b, q, true)
	b = g.y
	var x := g.x
	while x < b - 0.05:
		var y := minf(x + 4.0, b)
		var o0 := k.bei(x)
		var o1 := k.bei(y)
		var i0 := nz.v.size()
		for e: Array in [[o0, x, -0.5], [o1, y, -0.5], [o1, y, 0.5], [o0, x, 0.5]]:
			var o: Array = e[0]
			var lq := q + breit * float(e[2]) + k.dq(e[1])
			var ort: Vector3 = o[0] + o[1] * lq + Vector3(0, 0.034, 0)
			if name == "hallenlinie":
				ort.y = _hoehe_halle(_xz(ort), k.get_meta("halle")) + 0.036
			nz.punkt(ort, Vector3.UP, Vector2(e[1], lq), Vector2(lq, 0.03), _farbe(0, 1, o[2], _e_halle(ort, Vector3.UP) if name == "hallenlinie" else 0.0))
		nz.faerbe(farbe, 4)
		nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
		x = y


func _strichlinie(k: Kette, teile: Dictionary, q: float, breit: float, strich: float, luecke: float, a: float, b: float, name := "einbau") -> void:
	var x := floorf(a / (strich + luecke)) * (strich + luecke)
	while x < b:
		if x + strich > a:
			_linie(k, teile, q, breit, maxf(x, a), minf(x + strich, b), name)
		x += strich + luecke


## Was an der Strecke von a bis b in der Röhre hängt und liegt
func _einbauten(k: Kette, a: float, b: float, teile: Dictionary) -> void:
	var bau := k.bau
	var nz: Netz = teile["einbau"]
	var ze: Netz = teile["zeichen"]
	var sp := k.spuren
	var m := sp.size() - 1
	# Markierung: Randlinien 0,30 m (Autobahn) bzw. 0,12 m, Leitlinien 6/12 bzw. 3/6
	if k.autobahn:
		_linie(k, teile, sp[0] - 0.15, 0.30, a, b)
		_linie(k, teile, sp[m] + 0.15, 0.30, a, b)
	else:
		_linie(k, teile, k.cl + 0.22, 0.12, a, b)
		_linie(k, teile, k.cr - 0.22, 0.12, a, b)
	for j in range(1, m):
		if not k.einbahn and absf(sp[j]) < 0.3:
			_linie(k, teile, sp[j], 0.12, a, b)                    # Gegenverkehr: im Tunnel nie überholen
		elif k.autobahn:
			_strichlinie(k, teile, sp[j], 0.15, 6.0, 12.0, a, b)
		else:
			_strichlinie(k, teile, sp[j], 0.12, 3.0, 6.0, a, b)
	# Leuchten
	var ab := float(bau["abstand"])
	var rq := _reihe(k)
	var licht: Color = bau["licht"]
	var ton := licht.lerp(Color.WHITE, 0.45)
	var x := _ab(a, ab)
	while x < b:
		var o := k.bei(x)
		var re: Vector3 = o[1]
		var la := Vector3.UP.cross(re)
		for q: float in ([k.mitte() - rq, k.mitte() + rq] if rq > 0.0 else [k.mitte()]):
			var hoch := k.decke(q) - 0.10
			var ort: Vector3 = o[0] + re * q + Vector3(0, hoch, 0)
			if not k.ueberdeckt(x, q, 0.9):
				continue
			nz.quader(ort, re, Vector3.UP, la, Vector3(0.30, 0.13, 1.35), Color(0.42, 0.43, 0.43, 0.6), [x, q, hoch, o[2], re])
			ze.zeichen(ort + Vector3(0, -0.075, 0), Vector3.DOWN, re, 0.22, 1.22, Netz.LEUCHTE, 5.0, ton)
			if float(o[2]) < 45.0 and k.ueberdeckt(x + ab * 0.5, q, 0.9):      # Einsichtstrecke: dazwischen eine zweite Leuchte
				var o2 := k.bei(x + ab * 0.5)
				var ort2: Vector3 = o2[0] + o2[1] * q + Vector3(0, hoch, 0)
				nz.quader(ort2, re, Vector3.UP, la, Vector3(0.36, 0.14, 1.35), Color(0.42, 0.43, 0.43, 0.6), [x, q, hoch, o[2], re])
				ze.zeichen(ort2 + Vector3(0, -0.08, 0), Vector3.DOWN, re, 0.28, 1.22, Netz.LEUCHTE, 7.0, ton)
		x += ab
	x = _ab(a, 20.0)
	while x < b:
		var o := k.bei(x)
		_lights.append([o[0] + o[1] * k.mitte() + Vector3(0, minf(k.h, 5.2) - 0.5, 0), licht])
		x += 20.0
	# Selbstleuchtende Markierungselemente auf den Borden, Fluchtwegzeichen an beiden Wänden
	x = _ab(a, 25.0)
	while x < b:
		var o := k.bei(x)
		var re: Vector3 = o[1]
		var la := Vector3.UP.cross(re)
		for sd: float in [-1.0, 1.0]:
			var q := (k.cl if sd < 0.0 else k.cr) + sd * 0.09
			if not k.ueberdeckt(x, q, 0.4):
				continue
			var ort: Vector3 = o[0] + re * q + Vector3(0, BORD + 0.03, 0)
			nz.quader(ort, re, Vector3.UP, la, Vector3(0.12, 0.06, 0.16), Color(0.30, 0.30, 0.30, 0.5), [x, q, 0.18, o[2], re])
			for blick: float in [-1.0, 1.0]:
				ze.zeichen(ort + la * 0.082 * blick, la * blick, re * -blick, 0.09, 0.045, Netz.LEUCHTE, 6.0, Color(1.0, 0.86, 0.45))
			if k.stil != "stadt":
				var wq := _wand_q(k, sd, 1.25) - sd * 0.035
				var wo: Vector3 = o[0] + re * wq + Vector3(0, 1.25, 0)
				nz.quader(wo + re * sd * 0.02, re, Vector3.UP, la, Vector3(0.06, 0.36, 0.68), Color(0.3, 0.3, 0.3, 0.3), [x, wq, 1.25, o[2], re])
				# Pfeil zum näheren Ausgang: Die Tiefe nimmt in Laufrichtung zu, wenn das Portal hinter uns liegt
				var hinten := float(k.bei(x + 3.0)[2]) > float(k.bei(x - 3.0)[2])
				var nach_rechts := (sd > 0.0) == hinten
				ze.zeichen(wo - re * sd * 0.015, -re * sd, la * -sd, 0.62, 0.31, Netz.FLUCHT_R if nach_rechts else Netz.FLUCHT_L, 1.1, Color.WHITE, true)
		x += 25.0
	_in_abstand(k, a, b, float(bau["not"]), 0.5, func(y: float) -> void: _notruf(k, y, nz, ze))
	_in_abstand(k, a, b, float(bau["tuer"]), 0.0, func(y: float) -> void: _fluchttuer(k, y, nz, ze))
	_in_abstand(k, a, b, float(bau["luefter"]), 0.25, func(y: float) -> void: _luefter(k, y, nz, ze))
	if bool(bau["signal"]):
		_in_abstand(k, a, b, 300.0, 0.7, func(y: float) -> void: _signale(k, y, nz, ze, true))


func _in_abstand(k: Kette, a: float, b: float, abstand: float, versatz: float, tu: Callable) -> void:
	if abstand <= 0.0:
		return
	var x := (floorf(a / abstand) + versatz) * abstand
	while x < b:
		if x >= a and float(k.bei(x)[2]) > 14.0:
			tu.call(x)
		x += abstand


## Innenkante der Wand auf der Höhe y
func _wand_q(k: Kette, sd: float, y: float) -> float:
	if k.rad <= 0.0:
		return k.ql if sd < 0.0 else k.qr
	return k.mitte() + sd * sqrt(maxf(k.rad * k.rad - (y - k.hc) * (y - k.hc), 0.0))


## Rote Notrufkabine mit SOS-Leuchte darüber, daneben Hydrant (rechte Wand)
func _notruf(k: Kette, x: float, nz: Netz, ze: Netz) -> void:
	var o := k.bei(x)
	var re: Vector3 = o[1]
	var la := Vector3.UP.cross(re)
	var q := minf(_wand_q(k, 1.0, 0.2), _wand_q(k, 1.0, 2.6))
	var fuss: Vector3 = o[0] + re * q
	nz.quader(fuss + re * 0.35 + Vector3(0, BORD + 1.17, 0), re, Vector3.UP, la, Vector3(0.90, 2.34, 1.76), Color(0.20, 0.195, 0.18, 0.1), [x, q, 1.2, o[2], re])
	ze.zeichen(fuss - re * 0.105 + Vector3(0, BORD + 1.07, 0), -re, -la, 1.50, 2.10, Netz.KABINE, 0.7)
	nz.quader(fuss + re * 0.0 + Vector3(0, 2.86, 0), re, Vector3.UP, la, Vector3(0.36, 0.72, 0.42), Color(0.25, 0.25, 0.24, 0.5), [x, q, 2.8, o[2], re])
	ze.zeichen(fuss - re * 0.185 + Vector3(0, 2.86, 0), -re, -la, 0.38, 0.66, Netz.NOTRUF, 2.6)
	for blick: float in [-1.0, 1.0]:
		ze.zeichen(fuss + la * 0.215 * blick + Vector3(0, 2.86, 0), la * blick, re * -blick, 0.30, 0.66, Netz.NOTRUF, 2.6)
	ze.zeichen(fuss + la * 1.75 - re * 0.03 + Vector3(0, 1.0, 0), -re, -la, 0.80, 0.80, Netz.SCHRANK, 0.12, Color(1.0, 0.35, 0.3))
	ze.zeichen(fuss + la * 1.75 - re * 0.03 + Vector3(0, 1.75, 0), -re, -la, 0.36, 0.36, Netz.SCHLAUCH, 1.6)


## Fluchttür zur Nachbarröhre (linke Wand)
func _fluchttuer(k: Kette, x: float, nz: Netz, ze: Netz) -> void:
	var o := k.bei(x)
	var re: Vector3 = o[1]
	var la := Vector3.UP.cross(re)
	var q := maxf(_wand_q(k, -1.0, 0.2), _wand_q(k, -1.0, 2.6))
	var fuss: Vector3 = o[0] + re * q
	nz.quader(fuss - re * 0.35 + Vector3(0, BORD + 1.2, 0), re, Vector3.UP, la, Vector3(0.86, 2.4, 2.5), Color(0.20, 0.195, 0.18, 0.1), [x, q, 1.2, o[2], re])
	ze.zeichen(fuss + re * 0.085 + Vector3(0, BORD + 1.1, 0), re, la, 2.1, 2.14, Netz.TUER, 0.8)
	nz.quader(fuss + re * 0.12 + Vector3(0, 2.98, 0), re, Vector3.UP, la, Vector3(0.62, 0.52, 1.0), Color(0.2, 0.2, 0.2, 0.4), [x, q, 3.0, o[2], re])
	for blick: float in [-1.0, 1.0]:
		ze.zeichen(fuss + re * 0.12 + la * 0.505 * blick + Vector3(0, 2.98, 0), la * blick, re * -blick, 0.58, 0.29, Netz.FLUCHT_L if blick < 0.0 else Netz.FLUCHT_R, 3.0, Color.WHITE, true)
	ze.zeichen(fuss + re * 0.435 + Vector3(0, 2.98, 0), re, la, 0.94, 0.47, Netz.FLUCHT_R, 3.0, Color.WHITE, true)


## Paar Strahlventilatoren im Scheitel
func _luefter(k: Kette, x: float, nz: Netz, ze: Netz) -> void:
	var o := k.bei(x)
	var re: Vector3 = o[1]
	var la := Vector3.UP.cross(re)
	for sd: float in [-1.0, 1.0]:
		var q := k.mitte() + sd * 0.95
		var y := k.decke(q) - 0.95
		var m: Vector3 = o[0] + re * q + Vector3(0, y, 0)
		var lage := [x, q, y, o[2], re]
		for g in 14:
			var w0 := TAU * g / 14.0
			var w1 := TAU * (g + 1) / 14.0
			var n0 := re * cos(w0) + Vector3.UP * sin(w0)
			var n1 := re * cos(w1) + Vector3.UP * sin(w1)
			var i0 := nz.v.size()
			for e: Array in [[n0, w0, -2.0], [n1, w1, -2.0], [n1, w1, 2.0], [n0, w0, 2.0]]:
				var nr: Vector3 = e[0]
				nz.punkt(m + nr * 0.60 + la * float(e[2]), nr, Vector2(x + float(e[2]), float(e[1])), Vector2(q, y), _farbe(nr.dot(re), nr.y, o[2]))
			nz.faerbe(Color(0.36, 0.37, 0.38, 0.75), 4)
			nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
		for blick: float in [-1.0, 1.0]:
			ze.zeichen(m + la * 1.97 * blick, la * blick, re * -blick, 1.18, 1.18, Netz.LUEFTER, 0.15)
			nz.quader(m + la * 1.2 * blick + Vector3(0, 0.75, 0), re, Vector3.UP, la, Vector3(0.10, 0.5, 0.10), Color(0.35, 0.35, 0.36, 0.8), lage)


## Fahrstreifensignale quer über der Fahrbahn. ein = in Fahrtrichtung freigegeben
func _signale(k: Kette, x: float, nz: Netz, ze: Netz, ein: bool, hoch := 0.0) -> void:
	var o := k.bei(x)
	var re: Vector3 = o[1]
	var la := Vector3.UP.cross(re)              # zeigt in Laufrichtung
	var y := hoch if hoch > 0.0 else minf(k.h - 0.42, 5.6)
	var g := 0.62 if k.rad <= 0.0 else 0.85
	for j in k.spuren.size() - 1:
		var q := (k.spuren[j] + k.spuren[j + 1]) * 0.5
		var m: Vector3 = o[0] + re * q + Vector3(0, y, 0)
		nz.quader(m, re, Vector3.UP, la, Vector3(g, g, 0.22), Color(0.03, 0.03, 0.032, 0.3), [x, q, y, o[2], re])
		if k.rad > 0.0:
			nz.quader(m + Vector3(0, (k.decke(q) - y) * 0.5 + g * 0.25, 0), re, Vector3.UP, la, Vector3(0.09, k.decke(q) - y, 0.09), Color(0.35, 0.35, 0.36, 0.8), [x, q, y + 0.6, o[2], re])
		ze.zeichen(m - la * 0.115, -la, re, g * 0.96, g * 0.96, Netz.PFEIL if ein else Netz.KREUZ, 5.0)
		ze.zeichen(m + la * 0.115, la, -re, g * 0.96, g * 0.96, Netz.KREUZ, 5.0)


# ------------------------------------------------------------------------------------------------------------- Portale

## Höchstes Gelände hinter dem Portal über der Fahrbahn: So hoch muss die Stirnwand mindestens reichen
func _hang(k: Kette, ende: int) -> float:
	var n := k.p.size()
	var res := -99.0
	var fuss := k.p[0 if ende == 0 else n - 1].y
	for d in range(1, 4):
		var i := d if ende == 0 else n - 1 - d
		for u in 5:
			var o := k.ort(i, lerpf(k.ql, k.qr, u / 4.0), 0.0)
			res = maxf(res, terrain.height_at(o.x, o.z) - fuss)
	return res


func _portal_kasten(k: Kette, ende: int) -> void:
	var teile := _neu()
	var i := 0 if ende == 0 else k.p.size() - 1
	var re := k.r[i]
	var vor := Vector3.UP.cross(re) * (-1.0 if ende == 0 else 1.0)         # aus der Röhre heraus
	var o: Vector3 = k.p[i]
	var nz: Netz = teile["platten" if k.stil == "wald" else "beton"]
	var platten := k.stil == "wald"
	var oben := clampf(_hang(k, ende) + 0.10, k.h + 0.75, k.h + 5.0)
	if k.has_meta("oben"):
		oben = k.get_meta("oben")
	var aussen := 1.45
	# Pfeiler, Sturz, Leibung
	for sd: float in [-1.0, 1.0]:
		var a := k.ql if sd < 0.0 else k.qr
		var b := a + sd * aussen
		if _in_other(o + re * (a + sd * 0.5) + Vector3(0, 1, 0), k.nr) or _in_other(o + re * (a + sd * 1.2) + Vector3(0, 1, 0), k.nr):
			b = a + sd * 0.15
		_wandstueck(nz, o + re * a + Vector3(0, oben, 0), o + re * b + Vector3(0, oben, 0), o + re * a + Vector3(0, -1.1, 0), o + re * b + Vector3(0, -1.1, 0), vor, a, b, platten)
		_wandstueck(nz, o + re * b + Vector3(0, oben, 0), o + re * b - vor * 0.6 + Vector3(0, oben, 0), o + re * b + Vector3(0, -1.1, 0), o + re * b - vor * 0.6 + Vector3(0, -1.1, 0), re * sd, 0.0, 0.6, platten)
		_quad(o + re * a + Vector3(0, -1.1, 0), o + re * b + Vector3(0, -1.1, 0), o + re * b + Vector3(0, oben, 0), o + re * a + Vector3(0, oben, 0))
	_wandstueck(nz, o + re * k.ql + Vector3(0, oben, 0), o + re * k.qr + Vector3(0, oben, 0), o + re * k.ql + Vector3(0, k.h, 0), o + re * k.qr + Vector3(0, k.h, 0), vor, k.ql, k.qr, platten)
	for sd: float in [-1.0, 1.0]:                                             # Vouten in der Stirnfläche
		var a := k.ql if sd < 0.0 else k.qr
		var i0 := nz.v.size()
		for e: Vector2 in [Vector2(a, k.h), Vector2(a - sd * 0.35, k.h), Vector2(a, k.h - 0.35)]:
			nz.punkt(o + re * e.x + Vector3(0, e.y, 0), vor, Vector2(e.x, oben - e.y) if platten else Vector2(oben - e.y, 0), Vector2(0, 1.5) if platten else Vector2(e.x, 1.0), Color(0.5, 0.5, 0, 0))
		nz.dreieck(i0, i0 + 1, i0 + 2)
	_quad(o + re * k.ql + Vector3(0, k.h, 0), o + re * k.qr + Vector3(0, k.h, 0), o + re * k.qr + Vector3(0, oben, 0), o + re * k.ql + Vector3(0, oben, 0))
	_krone(teile, PackedVector3Array([o + re * (k.ql - aussen) + Vector3(0, oben, 0), o + re * (k.qr + aussen) + Vector3(0, oben, 0)]), -vor, 0.6, 0.0, true)
	_portal_zeichen(k, ende, o, re, vor, oben, teile)
	_vorfeld(k, o, re, vor, teile["fahrbahn"])
	_ablegen(teile, k, 900.0)


## Fahrbahn auf den ersten Metern vor dem Portal: Das Kollisionsraster ist dort noch abgesenkt, und der Geländeausschnitt endet unscharf
func _vorfeld(k: Kette, o: Vector3, re: Vector3, vor: Vector3, nz: Netz) -> void:
	var a := o + re * k.ql
	var b := o + re * k.qr
	var m := o + vor * 3.2
	var g := terrain.height_at(m.x, m.z)
	var y := g - o.y if absf(g - o.y) < 0.35 else 0.0
	var c := b + vor * 3.2 + Vector3(0, y, 0)
	var d := a + vor * 3.2 + Vector3(0, y, 0)
	_quad(a, b, c, d)
	if nz == null:
		return
	var i0 := nz.v.size()
	var am_ende := o.is_equal_approx(k.p[k.p.size() - 1])
	for e: Array in [[a, k.ql, 0.0], [b, k.qr, 0.0], [c, k.qr, 3.2], [d, k.ql, 3.2]]:
		var st := k.s[k.s.size() - 1] + float(e[2]) if am_ende else k.s[0] - float(e[2])
		nz.punkt((e[0] as Vector3) + Vector3(0, 0.02 if float(e[2]) < 0.1 else -0.05, 0), Vector3.UP, Vector2(st, e[1]), Vector2(e[1], 0.0), _farbe(0, 1, 0))
	nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)


## Abdeckplatte über einer Wandoberkante, auf Wunsch mit Geländer. innen = Richtung hinter die Wand
func _krone(teile: Dictionary, l: PackedVector3Array, innen: Vector3, tief: float, s0: float, gelaender: bool, richtungen := PackedVector3Array()) -> void:
	var nz: Netz = teile["beton"]
	var ei: Netz = teile["einbau"]
	var s := s0
	for i in l.size() - 1:
		var a := l[i]
		var b := l[i + 1]
		var ia := richtungen[i] if richtungen.size() == l.size() else innen
		var ib := richtungen[i + 1] if richtungen.size() == l.size() else innen
		var len_ := a.distance_to(b)
		if len_ < 0.02:
			continue
		var h := Vector3(0, 0.16, 0)
		var va := a - ia * 0.07
		var vb := b - ib * 0.07
		_deckel(nz, va + h, vb + h, b + ib * tief + h, a + ia * tief + h, Vector3.UP, s)
		_wandstueck(nz, va + h, vb + h, va, vb, -(ia + ib).normalized(), s, s + len_)
		_wandstueck(nz, a + ia * tief + h, b + ib * tief + h, a + ia * tief - h * 2.0, b + ib * tief - h * 2.0, (ia + ib).normalized(), s, s + len_)
		var i0 := nz.v.size()
		for e: Vector3 in [va, vb, b, a]:
			nz.punkt(e, Vector3.DOWN, Vector2(0.1, 1.0), Vector2(s, 1.0), Color(0.5, 0.5, 0, 0))
		nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
		if gelaender:
			_gelaender(ei, a + ia * 0.18 + h, b + ib * 0.18 + h, s)
		s += len_


## Stahlgeländer mit Knieholmen, Pfosten alle rund 2 m
func _gelaender(ei: Netz, a: Vector3, b: Vector3, s: float) -> void:
	var l := a.distance_to(b)
	if l < 0.3:
		return
	var d := (b - a) / l
	var q := d.cross(Vector3.UP).normalized()
	var stahl := Color(0.40, 0.41, 0.41, 0.85)
	var lage := [s, 0.0, 9.0, 0.0, q]
	for h: float in [0.22, 0.40, 0.58, 0.76]:
		ei.quader((a + b) * 0.5 + Vector3(0, h, 0), q, Vector3.UP, d, Vector3(0.022, 0.03, l), stahl, lage)
	ei.quader((a + b) * 0.5 + Vector3(0, 1.0, 0), q, Vector3.UP, d, Vector3(0.06, 0.05, l), stahl, lage)
	var n := maxi(1, roundi(l / 2.0))
	for i in n:
		ei.quader(a.lerp(b, (i + 0.5) / n) + Vector3(0, 0.5, 0), q, Vector3.UP, d.slide(Vector3.UP).normalized(), Vector3(0.05, 1.0, 0.02), stahl, lage)


## Fahrstreifensignale am Sturz, Lichtzeichen und Tunnelschild neben der Öffnung
func _portal_zeichen(k: Kette, ende: int, o: Vector3, re: Vector3, vor: Vector3, oben: float, teile: Dictionary) -> void:
	var nz: Netz = teile["einbau"]
	var ze: Netz = teile["zeichen"]
	var lage := [0.0, 0.0, 9.0, 0.0, re]
	var sicht := re * (-1.0 if ende == 1 else 1.0)             # rechts vom Betrachter vor dem Portal
	if bool(k.bau["signal"]):
		var y := k.h + clampf((oben - k.h) * 0.5, 0.42, 0.9)
		for j in k.spuren.size() - 1:
			var m := o + re * (k.spuren[j] + k.spuren[j + 1]) * 0.5 + vor * 0.20 + Vector3(0, y, 0)
			nz.quader(m, re, Vector3.UP, vor, Vector3(0.80, 0.80, 0.36), Color(0.03, 0.03, 0.032, 0.3), lage)
			ze.zeichen(m + vor * 0.185, vor, sicht, 0.76, 0.76, Netz.PFEIL if ende == 0 else Netz.KREUZ, 6.0)
	if not k.einbahn and k.s[k.s.size() - 1] - k.s[0] < 80.0:
		return
	var rechts := k.qr if ende == 0 else -k.ql                 # rechte Seite des Betrachters
	if ende == 0 or not k.einbahn:
		for q: float in ([rechts + 0.62, -((-k.ql if ende == 0 else k.qr) + 0.62)] if bool(k.bau["signal"]) else []):
			var m := o + sicht * q + vor * 0.12 + Vector3(0, 2.55, 0)
			nz.quader(m, re, Vector3.UP, vor, Vector3(0.34, 1.0, 0.22), Color(0.025, 0.03, 0.028, 0.3), lage)
			for z in 3:
				ze.zeichen(m + vor * 0.115 + Vector3(0, 0.31 - 0.31 * z, 0), vor, sicht, 0.24, 0.24, [Netz.ROT, Netz.GELB, Netz.GRUEN][z], 6.0 if z == 2 else 0.0, Color.WHITE if z == 2 else Color(0.12, 0.12, 0.12))
		if not k.autobahn:
			var m := o + sicht * (rechts + 0.78) + vor * 0.05 + Vector3(0, 3.55, 0)
			nz.quader(m - vor * 0.02, re, Vector3.UP, vor, Vector3(0.80, 0.80, 0.03), Color(0.4, 0.4, 0.4, 0.6), lage)
			ze.zeichen(m + vor * 0.005, vor, sicht, 0.80, 0.80, Netz.Z327, 0.05)


## Gewölberöhre: schräg angeschnittener Betonkragen, der aus dem Hang tritt (Dölzschen, Coschütz)
func _portal_gewoelbe(k: Kette, ende: int) -> void:
	var teile := _neu()
	var i := 0 if ende == 0 else k.p.size() - 1
	var re := k.r[i]
	var vor := Vector3.UP.cross(re) * (-1.0 if ende == 0 else 1.0)
	var o: Vector3 = k.p[i]
	var nz: Netz = teile["stirn"]
	var dick := 0.85
	var n := 28
	var m := k.mitte()
	var a0 := asin((-0.9 - k.hc) / k.rad)
	var alt := []
	for j in n + 1:
		var w := lerpf(PI - a0, a0, float(j) / n)
		var ri := re * cos(w) + Vector3.UP * sin(w)
		var innen := o + re * m + Vector3(0, k.hc, 0) + ri * k.rad
		var ausl := lerpf(3.4, 0.7, clampf((k.hc + sin(w) * k.rad) / k.h, 0.0, 1.0))      # unten weit vor, am Scheitel knapp
		var jetzt := [innen, innen + vor * ausl, innen + ri * dick + vor * (ausl - 0.12), innen + ri * dick - vor * 2.5, ri, w * k.rad]
		if j > 0:
			var bog := float(alt[5])
			var mi := ((alt[4] as Vector3) + ri).normalized()
			_ring(nz, alt[0], alt[1], jetzt[1], jetzt[0], -mi, bog, jetzt[5])
			_ring(nz, alt[1], alt[2], jetzt[2], jetzt[1], (vor + mi * 0.1 + Vector3(0, 0.25, 0)).normalized(), bog, jetzt[5])
			_ring(nz, alt[2], alt[3], jetzt[3], jetzt[2], mi, bog, jetzt[5])
			if k.hc + sin(w) * k.rad < 4.0:
				_quad(alt[0], alt[1], jetzt[1], jetzt[0])
				_quad(alt[1], alt[2], jetzt[2], jetzt[1])
				_quad(alt[2], alt[3], jetzt[3], jetzt[2])
		alt = jetzt
	# Kappen laufen im Kragen aus
	for sd: Array in [[k.ql, k.cl], [k.cr, k.qr]]:
		var ka: Netz = teile["kappe"]
		var q0: float = sd[0]
		var q1: float = sd[1]
		var i0 := ka.v.size()
		for e: Vector2 in [Vector2(q0, 0), Vector2(q1, 0), Vector2(q1, 3.0), Vector2(q0, 3.0)]:
			ka.punkt(o + re * e.x + vor * e.y + Vector3(0, BORD, 0), Vector3.UP, Vector2(e.y, e.x), Vector2(e.x, BORD), _farbe(0, 1, 0, 1.0))
		ka.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
		var qb := q1 if q0 == k.ql else q0
		var no := re * (1.0 if q0 == k.ql else -1.0)
		i0 = ka.v.size()
		for e: Vector2 in [Vector2(0, BORD), Vector2(3.0, BORD), Vector2(3.0, -0.1), Vector2(0, -0.1)]:
			ka.punkt(o + re * qb + vor * e.x + Vector3(0, e.y, 0), no, Vector2(e.x, e.y), Vector2(qb, e.y), _farbe(no.dot(re), 0, 0, 1.0))
		ka.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
	_vorfeld(k, o, re, vor, null)
	if bool(k.bau["signal"]):
		var tief := 5.0
		_signale(k, k.s[0] + tief if ende == 0 else k.s[k.s.size() - 1] - tief, teile["einbau"], teile["zeichen"], ende == 0)
		if ende == 0:                                       # Lichtzeichen auf Masten vor dem Kragen
			var ei: Netz = teile["einbau"]
			var ze: Netz = teile["zeichen"]
			for q: float in [k.ql - 0.35, k.qr + 0.35]:
				var f := o + re * q + vor * 4.6
				f.y = maxf(terrain.height_at(f.x, f.z), o.y - 0.3)
				ei.quader(f + Vector3(0, 1.6, 0), re, Vector3.UP, vor, Vector3(0.11, 3.6, 0.11), Color(0.40, 0.41, 0.41, 0.85), [0.0, 0.0, 9.0, 0.0, re])
				var me := f + Vector3(0, 2.85, 0) + vor * 0.16
				ei.quader(me, re, Vector3.UP, vor, Vector3(0.34, 1.0, 0.22), Color(0.025, 0.03, 0.028, 0.3), [0.0, 0.0, 9.0, 0.0, re])
				for z in 3:
					ze.zeichen(me + vor * 0.115 + Vector3(0, 0.31 - 0.31 * z, 0), vor, re, 0.24, 0.24, [Netz.ROT, Netz.GELB, Netz.GRUEN][z], 6.0 if z == 2 else 0.0, Color.WHITE if z == 2 else Color(0.12, 0.12, 0.12))
	_ablegen(teile, k, 1100.0)


func _ring(nz: Netz, a: Vector3, b: Vector3, c: Vector3, d: Vector3, no: Vector3, s0: float, s1: float) -> void:
	var i0 := nz.v.size()
	var l := a.distance_to(b)
	for e: Array in [[a, s0, 0.0], [b, s0, l], [c, s1, l], [d, s1, 0.0]]:
		nz.punkt(e[0], no, Vector2(e[1], 0.6 + float(e[2])), Vector2(0, 1.5), Color(0.5, 0.5, 0, 0))
	nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)


# --------------------------------------------------------------------------------------------------------------- Rampen

func build_troughs(data: Array) -> void:
	## Offene Rampen vor den Portalen (tools/tunnels.py "troughs"): Stützwände neben der Fahrbahn, [x, z, y, wand_links, wand_rechts] je
	## Stützpunkt. Die Wandhöhen folgen dem Gelände in 2-m-Schritten, hier werden daraus gerade Felder von rund 8 m.
	_faces = PackedVector3Array()
	for tr: Dictionary in data:
		var pts: Array = tr["pts"]
		var n := pts.size()
		if n < 3:
			continue
		var mitte: Array = pts[n / 2]
		var stil := _stil("", mitte)
		var naechste: Kette = null
		var po := Vector3.ZERO
		var vor := Vector3.ZERO
		var best := 30.0
		for k: Kette in _ketten:
			for ende in 2:
				var ei := 0 if ende == 0 else k.p.size() - 1
				var e: Vector3 = k.p[ei]
				var d := Vector2(e.x - float(pts[0][0]), e.z - float(pts[0][1])).length()
				if d < best:
					best = d
					naechste = k
					po = e
					vor = Vector3.UP.cross(k.r[ei]) * (-1.0 if ende == 0 else 1.0)
		if naechste != null:
			stil = naechste.stil
		var art: String = BAU[stil]["rampe"]
		var kopf := Vector2(float(pts[0][0]) - 3274.0, float(pts[0][1]) + 1781.0).length() < 20.0
		if art == "" or kopf:                             # Autobahn: Böschung statt Wand. Brückenkopf Waldschlößchen: baut _waldschloesschen
			continue
		if naechste != null and naechste.stil == "bram" and naechste.has_meta("halle0" if naechste.p0 else "halle1"):
			continue                                      # Wände, Boden und Ausschnitt der ganzen Grube baut tunnel_bramsch.gd
		var e := float(tr["w"]) * 0.5 + 0.35
		var p := PackedVector3Array()
		var r := PackedVector3Array()
		var s := PackedFloat32Array([0.0])
		for q: Array in pts:
			p.append(Vector3(float(q[0]), float(q[2]), float(q[1])))
		for i in n:
			var tg := p[mini(i + 1, n - 1)] - p[maxi(i - 1, 0)]
			tg.y = 0.0
			tg = tg.normalized()
			r.append(Vector3(-tg.z, 0, tg.x))
			if i > 0:
				s.append(s[i - 1] + p[i].distance_to(p[i - 1]))
		var seiten := [PackedFloat32Array(), PackedFloat32Array()]
		var teile := _neu()
		for sd in 2:
			var h := PackedFloat32Array()
			for i in n:
				h.append(float(pts[i][3 + sd]))
			var gl := _felder(h)
			seiten[sd] = gl
			_rampenwand(teile, p, r, s, gl, e, -1.0 if sd == 0 else 1.0, art, stil)
			_rampenrand(teile, p, r, s, gl, e, -1.0 if sd == 0 else 1.0, stil == "wald")
		_troege.append([p, r, e, seiten[0], seiten[1], po, vor])
		if stil == "wald":
			_glatt.append([p, e, seiten[0], seiten[1]])
		_ablegen(teile, null, 700.0)
	_belag_ablegen()
	if not _faces.is_empty():
		_koerper([_faces])
		_faces = PackedVector3Array()
	_kollision_frei()


## Kollisionsraster des Geländes aus dem Lichtraum nehmen. Die Kartendaten senken es im Tunnelband schon ab (tools/tunnels.py _terrain), an
## der Autobahn schreibt autobahn.gd _hoehen es aber aus den Geländehöhen neu und hob es an den Portalen wieder in die Fahrbahn. Rückt eine
## Röhre zur Laufzeit (Vorplatz.vor) oder kommt sie aus der Nachbarkachel, stimmt das Band der Daten ebenfalls nicht
func _kollision_frei() -> void:
	var koerper := {}
	for n in terrain.get_children():
		var nm := String(n.name)
		if nm.begins_with("TerrainBody_"):
			var sh := (n.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
			if sh != null and sh.map_width == 501:
				koerper[Vector2i(int(nm.get_slice("_", 1)), int(nm.get_slice("_", 2)))] = sh
	if koerper.is_empty():
		return
	var tief := {}                                   # Feld -> {Index: höchstens so hoch}
	for k: Kette in _ketten + _fremd:
		if not k.autobahn and k.stil != "wald":
			continue
		var hw := k.w * 0.5 + 1.2
		for i in k.p.size() - 1:
			if k.stil == "wald" or mini(i, k.p.size() - 2 - i) < 40:
				_senken(tief, k.p[i], k.p[i + 1], -hw, hw, -1.2)
	for g: Array in _glatt:
		var p: PackedVector3Array = g[0]
		var e: float = g[1]
		for i in p.size() - 1:
			if g[2][i] > 0.0 and g[2][i + 1] > 0.0:
				_senken(tief, p[i], p[i + 1], -(e + 1.0), -(e - 1.2), -0.02)
			if g[3][i] > 0.0 and g[3][i + 1] > 0.0:
				_senken(tief, p[i], p[i + 1], e - 1.2, e + 1.0, -0.02)
	for f: Vector2i in tief:
		if not koerper.has(f):
			continue
		var sh: HeightMapShape3D = koerper[f]
		var d := sh.map_data
		var neu := false
		for ix: int in tief[f]:
			if d[ix] > tief[f][ix] + 0.005:
				d[ix] = tief[f][ix]
				neu = true
		if neu:
			sh.map_data = d


func _senken(tief: Dictionary, a3: Vector3, b3: Vector3, links: float, rechts: float, um: float) -> void:
	var a := _xz(a3)
	var ab := _xz(b3) - a
	var l := ab.length()
	if l < 0.01:
		return
	ab /= l
	var y := minf(a3.y, b3.y) + um
	var m := a + ab * l * 0.5 + Vector2(-ab.y, ab.x) * (links + rechts) * 0.5 - Vector2(_x0, _z0)
	var w := (rechts - links) * 0.5 + 1.6
	for r in range(maxi(int(m.y - w), 0), mini(int(m.y + w) + 2, 2001)):
		for c in range(maxi(int(m.x - w), 0), mini(int(m.x + w) + 2, 2001)):
			var q := Vector2(_x0 + c, _z0 + r) - a
			var u := q.dot(ab)
			var lat := q.dot(Vector2(-ab.y, ab.x))
			if u < -0.6 or u > l + 0.6 or lat < links or lat > rechts:
				continue
			# Ecken auf der Grenze zweier Felder gehören beiden
			for pi: int in ([c / 500 - 1, c / 500] if c % 500 == 0 else [c / 500]):
				for pj: int in ([r / 500 - 1, r / 500] if r % 500 == 0 else [r / 500]):
					if pi < 0 or pj < 0 or pi > 3 or pj > 3:
						continue
					var f := Vector2i(pi, pj)
					if not tief.has(f):
						tief[f] = {}
					var ix := (r - pj * 500) * 501 + c - pi * 500
					tief[f][ix] = minf(tief[f].get(ix, INF), y)


## Belag beiderseits der Rampenwand. Das gezeichnete Gelände steigt schon vor der Wand an, der Ausschnitt nimmt diese Dreiecke weg und ließ
## in der Fahrbahn ein gezacktes Loch: Dort liegt drei Zentimeter tiefer ein Streifen. Oben fällt das Raster dafür bis 2 m hinter der Wand
## in Sägezähnen ab. Läuft dort wie an der Stauffenbergallee eine Straße (oben), schließt ein Streifen mit Kollision bis an die Wand an
func _rampenrand(teile: Dictionary, p: PackedVector3Array, r: PackedVector3Array, s: PackedFloat32Array, h: PackedFloat32Array, e: float, sd: float, oben: bool) -> void:
	var nz: Netz = teile["fahrbahn"]
	var n := p.size()
	var aussen := PackedFloat32Array()
	for i in n:
		var o := p[i] + r[i] * sd * (e + 2.9)
		aussen.append(terrain.height_at(o.x, o.z))
	for i in n - 1:
		if h[i] <= 0.0 or h[i + 1] <= 0.0:
			continue
		var unten := []
		var hoch := []
		for j: int in [i, i + 1]:
			for q: float in [e, e - 1.2, e - 3.0]:
				var o := p[j] + r[j] * sd * q
				o.y = p[j].y - 0.03 if q == e else minf(terrain.height_at(o.x, o.z), p[j].y) - 0.03
				unten.append([o, q * sd, s[j]])
			var su := 0.0
			var za := 0
			for g in range(maxi(j - 2, 0), mini(j + 3, n)):
				su += aussen[g] - p[g].y
				za += 1
			var y := p[j].y + su / za
			for a: Array in [[0.44, 0.02], [2.45, 0.028], [2.65, -0.06]]:
				var o := p[j] + r[j] * sd * (e + float(a[0]))
				o.y = y + float(a[1])
				hoch.append([o, (e + float(a[0])) * sd, s[j]])
		var felder := [unten]
		if oben and minf((hoch[0][0] as Vector3).y - p[i].y, (hoch[3][0] as Vector3).y - p[i + 1].y) > 0.5:
			felder.append(hoch)
		for f: Array in felder:
			for g in 2:
				if f == hoch:
					var a: Vector3 = f[g][0]
					var b: Vector3 = f[g + 1][0]
					var c: Vector3 = f[g + 4][0]
					var d: Vector3 = f[g + 3][0]
					_quad(a, b, c, d)
					if (b - a).cross(c - a).y > 0.0:
						_belag.append_array(PackedVector3Array([a, d, c, a, c, b]))
					else:
						_belag.append_array(PackedVector3Array([a, b, c, a, c, d]))
					continue
				var i0 := nz.v.size()
				for k: int in [g, g + 1, g + 4, g + 3]:
					nz.punkt(f[k][0], Vector3.UP, Vector2(f[k][2], f[k][1]), Vector2(f[k][1], 0.02), _farbe(0, 1, 0, 1.0))
				var gedreht := (nz.v[i0 + 1] - nz.v[i0]).cross(nz.v[i0 + 2] - nz.v[i0]).y > 0.0
				if gedreht:
					nz.flaeche(i0, i0 + 3, i0 + 2, i0 + 1)
				else:
					nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)


## Streifen oben neben den Rampenwänden mit dem Material des Geländes: Mit eigenem Belag blieb die gezackte Grenze zur Straße sichtbar,
## bei Regen deutlich. Rot und Grün zugleich heißt im Shader eigene Höhe mit gewöhnlichem Belag, Alpha 1 nimmt das Netz vom Ausschnitt aus
func _belag_ablegen() -> void:
	if _belag.is_empty():
		return
	var n := PackedVector3Array()
	var c := PackedColorArray()
	n.resize(_belag.size())
	n.fill(Vector3.UP)
	c.resize(_belag.size())
	c.fill(Color(1, 1, 0, 1))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = _belag
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_COLOR] = c
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	Ladetakt.netz(arr)
	m.surface_set_material(0, terrain.material)
	var mi := MeshInstance3D.new()
	mi.name = "Rampenbelag"
	mi.mesh = m
	mi.visibility_range_end = 700.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(mi)
	_belag = PackedVector3Array()


## Wandhöhen auf Felder zu vier Stützpunkten vereinfachen: Höchstwert der Nachbarschaft, dazwischen gerade
func _felder(h: PackedFloat32Array) -> PackedFloat32Array:
	var n := h.size()
	var res := h.duplicate()
	var stufen := range(0, n, 4)
	if stufen[-1] != n - 1:
		stufen.append(n - 1)
	var werte := {}
	for i: int in stufen:
		var m := 0.0
		var alle := true
		for j in range(maxi(i - 2, 0), mini(i + 3, n)):
			m = maxf(m, h[j])
			alle = alle and h[j] > 0.0
		werte[i] = m if h[i] > 0.0 or alle else 0.0
	for a in stufen.size() - 1:
		var i0: int = stufen[a]
		var i1: int = stufen[a + 1]
		for i in range(i0, i1 + 1):
			var offen := h[i] <= 0.0
			res[i] = 0.0 if offen else maxf(lerpf(werte[i0], werte[i1], float(i - i0) / maxf(i1 - i0, 1)), 0.5)
	return res


func _rampenwand(teile: Dictionary, p: PackedVector3Array, r: PackedVector3Array, s: PackedFloat32Array, h: PackedFloat32Array, e: float, sd: float, art: String, stil: String) -> void:
	var platten := art == "platten"
	var nz: Netz = teile["platten" if platten else ("wien" if art == "wien" else "beton")]
	var ka: Netz = teile["kappe"]
	var lauf := PackedVector3Array()
	var ri := PackedVector3Array()
	var ab := 0
	for i in p.size():
		var da := h[i] > 0.0
		if da:
			if lauf.is_empty():
				ab = i
			lauf.append(p[i] + r[i] * e * sd + Vector3(0, h[i], 0))
			ri.append(r[i] * sd)
		if lauf.size() > 0 and (not da or i == p.size() - 1):
			if lauf.size() > 2:
				_krone(teile, lauf, Vector3.ZERO, 0.45, s[ab], stil != "altf", ri)
				for g in lauf.size() - 1:
					var j := ab + g
					var ua := p[j] + r[j] * e * sd - Vector3(0, 0.6, 0)
					var ub := p[j + 1] + r[j + 1] * e * sd - Vector3(0, 0.6, 0)
					_wandstueck(nz, lauf[g], lauf[g + 1], ua, ub, -(ri[g] + ri[g + 1]).normalized(), s[j], s[j + 1], platten)
					_wandstueck(nz, lauf[g] + ri[g] * 0.45, lauf[g + 1] + ri[g + 1] * 0.45, ua + ri[g] * 0.45, ub + ri[g + 1] * 0.45, (ri[g] + ri[g + 1]).normalized(), s[j], s[j + 1], platten)
					_quad(ua, ub, lauf[g + 1], lauf[g])
					# Schrammbord am Wandfuß: deckt die Bordsteine und den Geländerand der Karte ab
					var br := 0.42
					var i0 := ka.v.size()
					for q: Array in [[lauf[g] - ri[g] * br, p[j].y, 0.0, g], [lauf[g + 1] - ri[g + 1] * br, p[j + 1].y, 0.0, g + 1], [lauf[g + 1], p[j + 1].y, br, g + 1], [lauf[g], p[j].y, br, g]]:
						var o: Vector3 = q[0]
						o.y = float(q[1]) + 0.19
						ka.punkt(o, Vector3.UP, Vector2(s[ab + int(q[3])], q[2]), Vector2(0, BORD), _farbe(0, 1, 0, 1.0))
					ka.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
					i0 = ka.v.size()
					for q: Array in [[lauf[g] - ri[g] * br, p[j].y + 0.19, g], [lauf[g + 1] - ri[g + 1] * br, p[j + 1].y + 0.19, g + 1], [lauf[g + 1] - ri[g + 1] * br, p[j + 1].y - 0.1, g + 1], [lauf[g] - ri[g] * br, p[j].y - 0.1, g]]:
						var o: Vector3 = q[0]
						o.y = q[1]
						ka.punkt(o, -ri[g], Vector2(s[ab + int(q[2])], o.y), Vector2(0, 0.1), _farbe(-sd, 0, 0, 1.0))
					ka.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
			lauf = PackedVector3Array()
			ri = PackedVector3Array()


# ------------------------------------------------------------------------------------------------------- Waldschlößchen

## Der Brückenkopf der Waldschlößchenbrücke und das Portal Stauffenbergallee nach Luftbild und Fotos von 2013 und 2022.
## In der Karte laufen dort vier Röhren in einem Punkt zusammen. Gebaut sind zwei Hallen: westlich die Ausfahrt zur Brücke mit der Rampe
## von der Bautzner Straße, östlich die Einfahrt mit der Rampe stadtauswärts, davor eine gemeinsame helle Stirnwand unter dem Vorplatz.
const FRONT := [Vector2(3256.9, -1782.2), Vector2(3262.0, -1783.1), Vector2(3268.0, -1783.6), Vector2(3276.0, -1783.9), Vector2(3284.0, -1783.8), Vector2(3290.0, -1783.6), Vector2(3296.6, -1783.5)]

var _hleuchten := PackedVector3Array()
var _naehte: Array = []              # [Kette, Stützpunkt], an dem die Röhre in die Halle übergeht


func _waldschloesschen() -> void:
	if absf(_x0 - 3000.0) > 1.0:
		return
	if absf(_z0 + 1800.0) < 1.0:
		_brueckenkopf()
	elif absf(_z0 + 3800.0) < 1.0:
		for k: Kette in _ketten:
			if k.stil == "wald" and k.p1 and k.p[k.p.size() - 1].distance_to(Vector3(3166.1, 12.9, -2138.7)) < 4.0:
				k.set_meta("oben", 6.75)
				_hochbeet(k)


func _front(x: float) -> float:
	for i in FRONT.size() - 1:
		var a: Vector2 = FRONT[i]
		var b: Vector2 = FRONT[i + 1]
		if x <= b.x or i == FRONT.size() - 2:
			return lerpf(a.y, b.y, clampf((x - a.x) / (b.x - a.x), 0.0, 1.0))
	return -1783.6


static func _platz(q: Vector2) -> float:
	return 9.02 + (q.x - 3257.0) * 0.0045 + (-1784.0 - q.y) * 0.010


static func _xz(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func _brueckenkopf() -> void:
	var sued: Kette
	var nord: Kette
	var west: Kette
	var ost: Kette
	for k: Kette in _ketten:
		var a := _xz(k.p[0])
		var b := _xz(k.p[k.p.size() - 1])
		if b.distance_to(Vector2(3271.4, -1781.4)) < 3.0:
			sued = k
		elif a.distance_to(Vector2(3281.4, -1782.0)) < 2.0:
			nord = k
		elif b.distance_to(Vector2(3263.1, -1781.4)) < 3.0:
			west = k
		elif a.distance_to(Vector2(3285.3, -1781.8)) < 2.0:
			ost = k
	if sued == null or nord == null or west == null or ost == null:
		return
	while sued.p[sued.bis - 1].z > -1797.2:
		sued.bis -= 1
	while nord.p[nord.von + 1].z > -1797.2:
		nord.von += 1
	while west.p[west.bis - 1].x > 3252.0:
		west.bis -= 1
	while ost.p[ost.von + 1].z > -1797.2:
		ost.von += 1
	for k: Kette in [sued, west]:
		k.set_meta("halle", [sued, west])
	for k: Kette in [nord, ost]:
		k.set_meta("halle", [nord, ost])
	sued.set_meta("halle1", true)
	west.set_meta("halle1", true)
	nord.set_meta("halle0", true)
	ost.set_meta("halle0", true)
	_naehte = [[sued, sued.bis], [nord, nord.von], [west, west.bis], [ost, ost.von]]
	# Leuchten der Hallen: je Fahrbahn zwei Reihen wie in der Röhre
	for r: Array in [[sued, sued.bis, sued.p.size() - 1], [nord, 0, nord.von], [west, west.bis, west.p.size() - 1], [ost, 0, ost.von]]:
		var k: Kette = r[0]
		var ab := float(k.bau["abstand"])
		var x := _ab(k.s[r[1]] - 6.0, ab)
		while x < k.s[r[2]] + 6.0:
			var o := k.bei(clampf(x, k.s[0], k.s[k.s.size() - 1]))
			for sd: float in [-1.0, 1.0]:
				var l: Vector3 = o[0] + o[1] * (k.mitte() + sd * _reihe(k)) + Vector3(0, k.h - 0.22, 0)
				var frei := true
				for v in _hleuchten:
					frei = frei and v.distance_to(l) > 1.9
				if frei:
					_hleuchten.append(l)
			x += ab
	var teile := _neu()
	# Ecken mit der Art der folgenden Kante: 0 Wand, 1 offen zur Röhre, 2 offen nach außen
	var ecke := func(q: Vector2, a: int, vieleck: Array) -> void: vieleck.append([q, a])
	var v1 := []
	for x: float in [3258.2, 3262.0, 3268.0]:
		ecke.call(Vector2(x, _front(x)), 2, v1)
	ecke.call(Vector2(3275.65, _front(3275.65)), 0, v1)
	ecke.call(_xz(sued.ort(sued.bis, sued.ql, 0)), 1, v1)
	ecke.call(_xz(sued.ort(sued.bis, sued.qr, 0)), 0, v1)
	ecke.call(Vector2(3266.75, -1791.2), 0, v1)
	var iw := west.bis
	while west.p[iw].x < 3256.6:
		iw += 1
	ecke.call(_xz(west.ort(iw, west.ql, 0)), 0, v1)
	ecke.call(_xz(west.ort(west.bis, west.ql, 0)), 1, v1)
	ecke.call(_xz(west.ort(west.bis, west.qr, 0)), 0, v1)
	ecke.call(_xz(west.ort(iw - 1, west.qr, 0)), 0, v1)
	_halle(v1, [sued, west], sued, teile)
	var v2 := []
	for x: float in [3276.55, 3284.0]:
		ecke.call(Vector2(x, _front(x)), 2, v2)
	ecke.call(Vector2(3290.0, _front(3290.0)), 0, v2)
	for i in range(3, ost.von, 2):
		ecke.call(_xz(ost.ort(i, ost.qr, 0)), 0, v2)
	ecke.call(_xz(ost.ort(ost.von, ost.qr, 0)), 1, v2)
	ecke.call(_xz(ost.ort(ost.von, ost.ql, 0)), 0, v2)
	ecke.call(Vector2(3284.4, -1791.6), 0, v2)
	ecke.call(_xz(nord.ort(nord.von, nord.qr, 0)), 1, v2)
	ecke.call(_xz(nord.ort(nord.von, nord.ql, 0)), 0, v2)
	_halle(v2, [nord, ost], nord, teile)
	for r: Array in [[sued, sued.bis, -1.0], [nord, nord.von, 1.0], [west, west.bis, -1.0], [ost, ost.von, 1.0]]:
		_vouten_zu(r[0], r[1], r[2], teile["hallenwand"])
	# Markierung in den Hallen: Leitlinie, Randlinien, Blockmarkierung zwischen Hauptfahrbahn und Rampe
	var hl := "hallenlinie"
	var s1 := sued.s[sued.s.size() - 1] - 2.4
	_strichlinie(sued, teile, 0.0, 0.12, 3.0, 6.0, sued.s[sued.bis], s1, hl)
	_linie(sued, teile, sued.cl + 0.22, 0.12, sued.s[sued.bis], s1, hl)
	_linie(sued, teile, sued.cr - 0.22, 0.25, sued.s[sued.bis], s1, hl)
	_linie(west, teile, west.cr - 0.22, 0.12, west.s[west.bis], west.s[west.s.size() - 1] - 4.0, hl)
	_linie(west, teile, west.cl + 0.22, 0.12, west.s[west.bis], west.s[west.bis] + 7.0, hl)
	var s0 := nord.s[0] + 1.9
	_strichlinie(nord, teile, 0.0, 0.12, 3.0, 6.0, s0, nord.s[nord.von], hl)
	_linie(nord, teile, nord.cl + 0.22, 0.12, s0, nord.s[nord.von], hl)
	_linie(nord, teile, nord.cr - 0.22, 0.25, s0, nord.s[nord.von] - 5.0, hl)
	_linie(nord, teile, nord.cr - 0.22, 0.12, nord.s[nord.von] - 5.0, nord.s[nord.von], hl)
	_linie(ost, teile, ost.cr - 0.22, 0.12, ost.s[0] + 2.0, ost.s[ost.von], hl)
	_linie(ost, teile, ost.cl + 0.22, 0.12, ost.s[ost.von] - 5.0, ost.s[ost.von], hl)
	for l in _hleuchten:
		var drin := false
		for v: Array in [v1, v2]:
			var pg := PackedVector2Array()
			for e: Array in v:
				pg.append(e[0])
			drin = drin or Geometry2D.is_point_in_polygon(_xz(l), pg)
		if drin:
			var ein: Netz = teile[hl]
			ein.quader(l + Vector3(0, 0.13, 0), Vector3(1, 0, 0), Vector3.UP, Vector3(0, 0, 1), Vector3(0.36, 0.14, 1.35), Color(0.42, 0.43, 0.43, 0.6), [0.0, 0.0, 4.6, 10.0, Vector3(1, 0, 0)])
			(teile["zeichen"] as Netz).zeichen(l + Vector3(0, 0.05, 0), Vector3.DOWN, Vector3(1, 0, 0), 0.28, 1.22, Netz.LEUCHTE, 6.0, Color(1.0, 0.97, 0.92))
	_lights.append([sued.p[sued.p.size() - 5] + Vector3(0, 4.2, 0), sued.bau["licht"]])
	_lights.append([nord.p[4] + Vector3(2, 4.2, 0), nord.bau["licht"]])
	_stirnwand(teile, [sued, nord, west, ost])
	# Vorplatz über den Hallen: Das Höhenmodell hat hier Löcher bis auf die Fahrbahn
	var platz := PackedVector2Array()
	for q: Vector2 in FRONT:
		platz.append(q)
	for q: Vector2 in [Vector2(3299.2, -1784.6), Vector2(3299.6, -1795.6), Vector2(3254.6, -1795.6), Vector2(3254.9, -1783.0)]:
		platz.append(q)
	_platte(teile["pflaster"], platz, func(q: Vector2) -> float: return _platz(q), FRONT.size() - 1)
	var loch := PackedVector2Array()
	for q: Vector2 in FRONT:
		loch.append(q + Vector2(0, 0.5))
	for q: Vector2 in [Vector2(3298.4, -1784.9), Vector2(3298.8, -1794.9), Vector2(3255.4, -1794.9), Vector2(3255.7, -1783.0)]:
		loch.append(q)
	# Unter dem Platz alles bis über die Platte weg, davor alles über der Fahrbahn. Gleiche Bezugshöhe, damit dazwischen nichts stehen bleibt
	var alle := [sued, nord, west, ost]
	var grund := func(q: Vector2) -> float: return _hoehe_halle(q, alle)
	_zonen.append([loch, grund, 9.0])
	# Bis an die Stirnwand steigt das gezeichnete Gelände schon zum Platz hinauf. Zwischen den Borden entfällt es auf 2,2 m ganz, dort
	# liegt der Boden der Hallen: eine gerade Fuge statt einer Kante, die mit dem Raster schwankt. Daneben nur, was über den Gehweg ragt
	var davor := func(q: Vector2) -> float: return Vorplatz.hoehe(q) + 0.05
	var fuge := func(x: float, z: float) -> Vector2: return Vector2(x, _front(x) + z)
	_zonen.append([PackedVector2Array([fuge.call(3260.4, 0.1), fuge.call(3268.0, 0.1), fuge.call(3276.0, 0.1), fuge.call(3284.0, 0.1), fuge.call(3288.9, 0.1),
		fuge.call(3288.7, 2.2), fuge.call(3284.0, 2.2), fuge.call(3276.0, 2.2), fuge.call(3268.0, 2.2), fuge.call(3262.0, 2.2)]), davor, 8.9])
	_zonen.append([PackedVector2Array([Vector2(3257.2, -1782.2), Vector2(3260.3, -1782.7), Vector2(3261.9, -1779.4), Vector2(3259.4, -1778.8)]), davor, 30.0])
	_zonen.append([PackedVector2Array([Vector2(3288.95, -1783.6), Vector2(3289.9, -1783.5), Vector2(3289.6, -1779.0), Vector2(3288.7, -1779.0)]), davor, 30.0])
	for r: Array in [[v1, [sued, west]], [v2, [nord, ost]]]:
		var pg := PackedVector2Array()
		for e: Array in r[0]:
			pg.append(e[0])
		var kn: Array = r[1]
		_zonen.append([Geometry2D.offset_polygon(pg, 0.35)[0], func(q: Vector2) -> float: return _hoehe_halle(q, kn), CLEAR + 0.3])
	# Fahrbahn vor der Stirnwand und Gehweg an der Haltestelle: Geländezacken über dem Belag weg
	var weg := PackedVector2Array([Vector2(3289.6, -1783.6), Vector2(3296.5, -1783.4), Vector2(3296.5, -1775.0), Vector2(3297.0, -1768.0), Vector2(3289.6, -1768.0)])
	var weg_y := func(q: Vector2) -> float: return lerpf(Vorplatz.hoehe(q) + 0.13, 2.46 + (q.y + 1783.5) * 0.039, clampf((q.x - 3289.6) / 3.4, 0.0, 1.0))
	_platte(teile["pflaster"], PackedVector2Array([weg[0], Vector2(3293.0, -1783.5), Vector2(3293.0, -1768.0), weg[4]]), weg_y, 0)
	_platte(teile["pflaster"], PackedVector2Array([Vector2(3293.0, -1783.5), weg[1], weg[2], weg[3], Vector2(3293.0, -1768.0)]), weg_y, 0)
	_zonen.append([weg, func(q: Vector2) -> float: return float(weg_y.call(q)) - 0.17, 30.0])
	# Fahrbahn vor der Stirnwand: Das Gelände bricht hier erst einen Meter dahinter ab, das Kollisionsraster ist bis 2 m davor abgesenkt
	var bo: Netz = teile["hallenboden"]
	var x := 3258.0
	while x < 3290.1:
		var x2 := minf(x + 1.5, 3290.2)
		var e := []
		for v: Array in [[x, 0.0], [x2, 0.0], [x2, 2.4], [x, 2.4], [x2, 3.2], [x, 3.2]]:
			var q := Vector2(v[0], _front(v[0]) + float(v[1]))
			e.append(Vector3(q.x, lerpf(_hoehe_halle(q, alle), Vorplatz.hoehe(q), minf(float(v[1]) / 1.6, 1.0)) + (0.012 if float(v[1]) < 3.0 else -0.10), q.y))
		var i0 := bo.v.size()
		for g in 4:
			bo.punkt(e[g], Vector3.UP, Vector2(e[g].z, e[g].x), Vector2(e[g].x - 3270.0, 0.02), _farbe(0, 1, 0, _e_halle(e[g], Vector3.UP)))
		bo.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
		# knapp unter der Straße noch 1,2 m weiter: Der Geländeausschnitt endet nicht genau an der Fuge, nachts stand dort ein schwarzer Keil
		i0 = bo.v.size()
		for v: Array in [[x, 2.4, -0.012], [x2, 2.4, -0.012], [x2, 3.6, -0.03], [x, 3.6, -0.03]]:
			var q := Vector2(v[0], _front(v[0]) + float(v[1]))
			bo.punkt(Vector3(q.x, Vorplatz.hoehe(q) + float(v[2]), q.y), Vector3.UP, Vector2(q.y, q.x), Vector2(q.x - 3270.0, 0.02), _farbe(0, 1, 0, 0.0))
		bo.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
		_quad(e[0], e[1], e[2], e[3])
		_quad(e[3], e[2], e[4], e[5])
		if x > 3260.0 and x2 < 3289.0:
			# vergossene Bauwerksfuge zwischen Tunnel und Straße
			var fu: Netz = teile["einbau"]
			var f0 := fu.v.size()
			for g: Vector2i in [Vector2i(3, -1), Vector2i(2, -1), Vector2i(2, 1), Vector2i(3, 1)]:
				fu.punkt((e[g.x] as Vector3) + Vector3(0, 0.012, 0.035 * g.y), Vector3.UP, Vector2(e[g.x].x, 0.0), Vector2.ZERO, _farbe(0, 1, 0.0, 1.0))
			fu.faerbe(Color(0.022, 0.022, 0.022, 0.35), 4)
			fu.flaeche(f0, f0 + 1, f0 + 2, f0 + 3)
		x = x2
	_vorplatz(teile, sued, nord, west, ost)
	_ablegen(teile, sued, 900.0)


## Markierung zwischen Brücke und Hallen, Mittelstreifen und Leitschwelle nach dem Luftbild von 2025. Die Linien setzen an den Enden der
## Hallenlinien an und treffen am anderen Ende die Leitlinien, die roads.gd auf der Brücke zieht
func _vorplatz(teile: Dictionary, sued: Kette, nord: Kette, west: Kette, ost: Kette) -> void:
	var li: Netz = teile["einbau"]
	var hs := sued.bei(sued.s[sued.s.size() - 1] - 2.4)
	var hn := nord.bei(nord.s[0] + 1.9)
	var hw := west.bei(west.s[west.s.size() - 1] - 4.0)
	var ho := ost.bei(ost.s[0] + 2.0)
	var an := func(o: Array, q: float) -> Vector2: return _xz(o[0] + o[1] * q)
	_zug(li, [an.call(hs, 0.0), Vector2(3271.75, -1779.0), Vector2(3272.9, -1773.5), Vector2(3273.65, -1769.4), Vector2(3274.12, -1762.4)], 0.12, 3.0, 6.0)
	_zug(li, [an.call(hs, sued.cr - 0.22), Vector2(3268.35, -1779.0), Vector2(3269.6, -1773.5), Vector2(3270.55, -1769.4), Vector2(3271.02, -1762.4)], 0.25)
	_zug(li, [an.call(hs, sued.cl + 0.22), Vector2(3275.15, -1779.0), Vector2(3276.0, -1773.0), Vector2(3276.45, -1768.0), Vector2(3276.75, -1764.0)], 0.12)
	_zug(li, [an.call(hn, 0.0), Vector2(3280.75, -1776.0), Vector2(3280.3, -1770.0), Vector2(3280.5, -1762.4)], 0.12, 3.0, 6.0)
	_zug(li, [an.call(hn, nord.cr - 0.22), Vector2(3284.05, -1777.0), Vector2(3283.4, -1771.0)], 0.25)
	_zug(li, [Vector2(3283.4, -1771.0), Vector2(3283.4, -1769.0), Vector2(3283.6, -1762.4)], 0.12, 3.0, 6.0, 3.0)
	_zug(li, [an.call(hn, nord.cl + 0.22), Vector2(3277.7, -1776.0), Vector2(3277.65, -1770.0), Vector2(3277.7, -1764.0)], 0.12)
	_zug(li, [an.call(hw, west.cr - 0.22), Vector2(3260.6, -1781.6), Vector2(3262.4, -1778.2), Vector2(3264.0, -1774.6), Vector2(3265.5, -1770.3), Vector2(3266.9, -1764.8), Vector2(3268.0, -1759.8), Vector2(3268.75, -1755.0)], 0.12)
	_zug(li, [an.call(ho, ost.cr - 0.22), Vector2(3288.35, -1778.0), Vector2(3288.15, -1771.0), Vector2(3287.9, -1766.0), Vector2(3287.45, -1761.0), Vector2(3287.0, -1756.0)], 0.12)
	# Mittelstreifen: Granitborde mit Pflaster, vom Mittelpfeiler zur Spitze schmaler. Seiten leicht geneigt, damit ein Rad darüberkommt
	var mi: Netz = teile["hallenkappe"]
	var st := [[-1783.95, 3275.66, 3276.54], [-1779.0, 3275.86, 3276.80], [-1774.0, 3276.28, 3277.10], [-1769.0, 3276.68, 3277.30], [-1765.0, 3276.98, 3277.42], [-1764.2, 3277.10, 3277.34]]
	for i in st.size() - 1:
		var q := []
		for a: Array in [st[i], st[i + 1]]:
			for x: Array in [[a[1], 0.0], [float(a[1]) + 0.03, 0.12], [float(a[2]) - 0.03, 0.12], [a[2], 0.0]]:
				var o := Vector2(x[0], a[0])
				q.append(Vector3(o.x, Vorplatz.hoehe(o) - (0.06 if float(x[1]) == 0.0 else 0.0) + float(x[1]), o.y))
		for k in 3:
			var no := [Vector3(-0.98, 0.2, 0), Vector3.UP, Vector3(0.98, 0.2, 0)][k] as Vector3
			mi.viereck([q[k], q[k + 1], q[k + 5], q[k + 4]], no, [Vector2(q[k].z, 0), Vector2(q[k].z, 0.5), Vector2(q[k + 4].z, 0.5), Vector2(q[k + 4].z, 0)], Vector2(0, 0.1), Color(0.5, 1.0, 0.0, 0.0))
			_quad(q[k], q[k + 1], q[k + 5], q[k + 4])
	var ein: Netz = teile["einbau"]
	var lage := [0.0, 0.0, 9.0, 0.0, Vector3(1, 0, 0)]
	var bz := Vector3(0, 0, 1)
	var bx := Vector3(1, 0, 0)
	# Kopf des Mittelstreifens, dahinter die Leitschwelle mit Sichtzeichen
	var kopf := Vector2(3277.22, -1764.2)
	ein.quader(Vector3(kopf.x, Vorplatz.hoehe(kopf) + 0.03, kopf.y + 0.05), bx, Vector3.UP, bz, Vector3(0.24, 0.18, 0.12), Color(0.30, 0.295, 0.28, 0.1), lage)
	for i in 7:
		var o := Vector2(lerpf(3277.25, 3277.56, i / 6.0), -1763.0 + 1.25 * i)
		var y := Vorplatz.hoehe(o)
		ein.quader(Vector3(o.x, y + 0.035, o.y), bx, Vector3.UP, bz, Vector3(0.20, 0.09, 1.0), Color(0.55, 0.55, 0.53, 0.2), lage)
		ein.quader(Vector3(o.x, y + 0.43, o.y), bx, Vector3.UP, bz, Vector3(0.12, 0.72, 0.03), Color(0.62, 0.62, 0.60, 0.3), lage)
		for h: float in [0.36, 0.62]:
			ein.quader(Vector3(o.x, y + h, o.y), bx, Vector3.UP, bz, Vector3(0.126, 0.11, 0.036), Color(0.55, 0.035, 0.025, 0.3), lage)
	# Mast mit den Lichtzeichen, die beide Richtungen bei gesperrtem Tunnel anhalten
	var fuss := Vector3(3277.6, Vorplatz.hoehe(Vector2(3277.6, -1752.9)), -1752.9)
	var stahl := Color(0.30, 0.31, 0.31, 0.6)
	ein.quader(fuss + Vector3(0, 3.0, 0), bx, Vector3.UP, bz, Vector3(0.18, 6.0, 0.18), stahl, lage)
	ein.quader(fuss + Vector3(0.6, 5.75, 0), bx, Vector3.UP, bz, Vector3(10.6, 0.12, 0.12), stahl, lage)
	var ze: Netz = teile["zeichen"]
	for a: Array in [[-3.4, -1.0], [2.6, 1.0], [5.6, 1.0]]:
		var vor := Vector3(0, 0, a[1])
		var m := fuss + Vector3(a[0], 5.75, 0) + vor * 0.16
		ein.quader(m, bx, Vector3.UP, bz, Vector3(0.34, 1.0, 0.20), Color(0.025, 0.03, 0.028, 0.3), lage)
		for z in 3:
			ze.zeichen(m + vor * 0.105 + Vector3(0, 0.31 - 0.31 * z, 0), vor, bx * a[1], 0.24, 0.24, [Netz.ROT, Netz.GELB, Netz.GRUEN][z], 0.0, Color(0.12, 0.12, 0.12))
	var hb := 0.09
	for a: Array in [[-hb, -hb, hb, -hb], [hb, -hb, hb, hb], [hb, hb, -hb, hb], [-hb, hb, -hb, -hb]]:
		var u := fuss + Vector3(a[0], 0, a[1])
		var w := fuss + Vector3(a[2], 0, a[3])
		_quad(u, w, w + Vector3(0, 3, 0), u + Vector3(0, 3, 0))


## Linie auf der Fahrbahn des Vorplatzes, alle höchstens 1,5 m auf dessen Höhe gestützt. ab = Beginn des ersten Strichs
func _zug(nz: Netz, pt: Array, breit: float, strich := 0.0, luecke := 0.0, ab := 0.0) -> void:
	var weg := 0.0
	for i in pt.size() - 1:
		var a: Vector2 = pt[i]
		var b: Vector2 = pt[i + 1]
		var l := a.distance_to(b)
		var t := (b - a) / l
		# Ecken auf der Winkelhalbierenden, sonst klaffen die Striche an den Stützpunkten
		var ta := t if i == 0 else (t + (a - (pt[i - 1] as Vector2)).normalized()).normalized()
		var tb := t if i == pt.size() - 2 else (t + ((pt[i + 2] as Vector2) - b).normalized()).normalized()
		var x := 0.0
		while x < l - 0.01:
			var y := minf(x + 1.5, l)
			var an := true
			if strich > 0.0:
				var ph := fposmod(weg + x - ab + 1e-4, strich + luecke)
				an = ph < strich
				y = minf(y, x + (strich - ph if an else strich + luecke - ph))
			if an:
				var i0 := nz.v.size()
				for e: Array in [[x, -0.5], [y, -0.5], [y, 0.5], [x, 0.5]]:
					var tt := ta.lerp(tb, float(e[0]) / l).normalized()
					var q := a + t * float(e[0]) + Vector2(-tt.y, tt.x) * breit * float(e[1])
					nz.punkt(Vector3(q.x, Vorplatz.hoehe(q) + 0.032, q.y), Vector3.UP, Vector2(weg + float(e[0]), float(e[1])), Vector2(0, 0.03), _farbe(0, 1, 0.0, 1.0))
				nz.faerbe(Color(0.62, 0.62, 0.60, 0.1), 4)
				nz.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
			x = y
		weg += l


func _hoehe_halle(q: Vector2, ks: Array) -> float:
	## Fahrbahnhöhe, wo mehrere Achsen zusammenlaufen: jede Achse zählt umso mehr, je näher sie liegt
	var su := 0.0
	var ge := 0.0
	for k: Kette in ks:
		var l := k.lage(q)
		var w := pow(maxf(1.0 - l.z / 6.0, 0.0), 2.0) / (l.y * l.y + 0.3)
		su += w * k.hoehe(l.x)
		ge += w
	if ge <= 1e-6:
		return (ks[0] as Kette).hoehe((ks[0] as Kette).lage(q).x)
	return su / ge


func _e_halle(o: Vector3, no: Vector3) -> float:
	var e := 0.0
	for l in _hleuchten:
		var d := l - o
		var d2 := d.length_squared() + 0.10
		if d2 > 400.0:
			continue
		var inv := 1.0 / sqrt(d2)
		e += maxf(d.dot(no) * inv, 0.0) * (0.22 + 0.78 * maxf(d.y * inv, 0.0)) / d2
	# An der Naht rechnet die Röhre ihr Licht selbst (leuchten() in tunnel.gdshader). In der Halle zählen beide Fahrbahnen, ohne Übergang
	# stünde dort ein Helligkeitssprung quer über der Fahrbahn
	for n: Array in _naehte:
		var k: Kette = n[0]
		var l := k.lage(_xz(o))
		var i := clampi(int(l.x), 0, k.s.size() - 2)
		var x := lerpf(k.s[i], k.s[i + 1], l.x - i)
		var g := (1.0 - smoothstep(0.0, 9.0, absf(x - k.s[int(n[1])]))) * (1.0 - smoothstep(0.1, 1.5, l.z))
		if g > 0.0:
			e = lerpf(e, _e_roehre(k, x, Vector2(l.y, o.y - k.hoehe(l.x)), Vector2(no.dot(k.r[i]), no.y)), g)
	return minf(e / 4.0, 1.0)


## Dieselbe Summe wie leuchten() in tunnel.gdshader
func _e_roehre(k: Kette, x: float, p: Vector2, no: Vector2) -> float:
	var ab := float(k.bau["abstand"])
	var rq := _reihe(k)
	var hoch := k.decke(k.mitte() + rq) - 0.22
	var k0 := floorf(x / ab + 0.5)
	var e := 0.0
	for i in range(-2, 3):
		var ds := (k0 + i) * ab - x
		for sd: float in ([-1.0, 1.0] if rq > 0.05 else [1.0]):
			var l := Vector2(k.mitte() + sd * rq, hoch) - p
			var d2 := ds * ds + l.length_squared() + 0.10
			var inv := 1.0 / sqrt(d2)
			e += maxf(l.dot(no) * inv, 0.0) * (0.22 + 0.78 * maxf(l.y * inv, 0.0)) / d2
	return e


func _halle(ecken: Array, ks: Array, haupt: Kette, teile: Dictionary) -> void:
	var pg := PackedVector2Array()
	for e: Array in ecken:
		pg.append(e[0])
	var hd := haupt.h
	var bo: Netz = teile["hallenboden"]
	var wa: Netz = teile["hallenwand"]
	var ka: Netz = teile["hallenkappe"]
	var tiefe := func(q: Vector2) -> float: return maxf(_front(q.x) - q.y, 0.0)
	# Belag in den Koordinaten der Hauptröhre, damit Körnung und Ölspuren an der Naht weiterlaufen
	var belag := func(q: Vector2) -> Vector2:
		var l := haupt.lage(q)
		var i := clampi(int(l.x), 0, haupt.s.size() - 2)
		return Vector2(lerpf(haupt.s[i], haupt.s[i + 1], l.x - i), l.y)
	# Boden und Decke im 1,5-m-Raster, am Rand auf den Umriss geschnitten
	var box := Rect2(pg[0], Vector2.ZERO)
	for q in pg:
		box = box.expand(q)
	var zelle := 1.5
	for cx in range(floori(box.position.x / zelle), ceili(box.end.x / zelle)):
		for cz in range(floori(box.position.y / zelle), ceili(box.end.y / zelle)):
			var qu := PackedVector2Array([Vector2(cx, cz) * zelle, Vector2(cx + 1, cz) * zelle, Vector2(cx + 1, cz + 1) * zelle, Vector2(cx, cz + 1) * zelle])
			for st: PackedVector2Array in Geometry2D.intersect_polygons(qu, pg):
				var tri := Geometry2D.triangulate_polygon(st)
				if tri.is_empty():                             # sehr schmale Reste: als Fächer, die Zellen sind fast immer konvex
					for f in range(1, st.size() - 1):
						tri.append_array([0, f, f + 1])
				var b0 := bo.v.size()
				var w0 := wa.v.size()
				for q in st:
					var y := _hoehe_halle(q, ks)
					var t: float = tiefe.call(q)
					var ob := Vector3(q.x, y + 0.02, q.y)
					var od := Vector3(q.x, y + hd, q.y)
					bo.punkt(ob, Vector3.UP, belag.call(q), Vector2(q.x - 3270.0, 0.02), _farbe(0, 1, t, _e_halle(ob, Vector3.UP)))
					wa.punkt(od, Vector3.DOWN, Vector2(q.y, q.x), Vector2(0, hd), _farbe(0, -1, t, _e_halle(od, Vector3.DOWN)))
				for i in range(0, tri.size(), 3):
					bo.dreieck(b0 + tri[i], b0 + tri[i + 1], b0 + tri[i + 2])
					wa.dreieck(w0 + tri[i], w0 + tri[i + 1], w0 + tri[i + 2])
					_faces.append_array(PackedVector3Array([bo.v[b0 + tri[i]], bo.v[b0 + tri[i + 1]], bo.v[b0 + tri[i + 2]]]))
	# Kollisionsdeckel, wo der Boden über der Halle liegt. Das Raster darunter ist abgesenkt, Fußgänger fielen sonst hindurch
	var rand: Array = Geometry2D.offset_polygon(pg, 2.0)
	var weit := Rect2i(Vector2i(box.position.floor()) - Vector2i(3, 3), Vector2i(box.size.ceil()) + Vector2i(6, 6))
	for cx in range(weit.position.x, weit.end.x):
		for cz in range(weit.position.y, weit.end.y):
			if not Geometry2D.is_point_in_polygon(Vector2(cx + 0.5, cz + 0.5), rand[0]):
				continue
			var e := PackedVector3Array()
			for d: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var q := Vector2(cx + d.x, cz + d.y)
				var y := terrain.height_at(q.x, q.y)
				if y > _hoehe_halle(q, ks) + hd + DUENN:
					e.append(Vector3(q.x, y, q.y))
			if e.size() == 4:
				_lid.append_array(PackedVector3Array([e[0], e[1], e[2], e[0], e[2], e[3]]))
	# Wände und Kappen am Umriss
	var n := pg.size()
	var fl := 0.0
	for i in n:
		fl += pg[i].cross(pg[(i + 1) % n])
	var dreh := 1.0 if fl > 0.0 else -1.0
	var nach_innen := func(a: Vector2, b: Vector2) -> Vector2: return (b - a).normalized().rotated(PI * 0.5 * dreh)
	var lauf := 0.0
	for i in n:
		var a := pg[i]
		var b := pg[(i + 1) % n]
		if int(ecken[i][1]) != 0:
			continue
		var vor_i := (i + n - 1) % n
		var nin: Vector2 = nach_innen.call(a, b)
		# Bordkante: an Wandecken auf Gehrung, an offenen Kanten bündig
		var br := haupt.qr - haupt.cr
		var ia := a + nin * br
		var ib := b + nin * br
		if int(ecken[vor_i][1]) == 0:
			var nv: Vector2 = nach_innen.call(pg[vor_i], a)
			ia = a + (nin + nv) * br / maxf(1.0 + nin.dot(nv), 0.4)
		if int(ecken[(i + 1) % n][1]) == 0:
			var nn: Vector2 = nach_innen.call(b, pg[(i + 2) % n])
			ib = b + (nin + nn) * br / maxf(1.0 + nin.dot(nn), 0.4)
		var l := a.distance_to(b)
		var teiler := maxi(1, ceili(l / 1.5))
		var n3 := Vector3(nin.x, 0, nin.y)
		var hoehen := [BORD, 0.8, 1.6, 2.4, 3.2, 4.0, hd]
		for j in teiler:
			var f0 := float(j) / teiler
			var f1 := float(j + 1) / teiler
			var sp := []
			for f: float in [f0, f1]:
				var q := a.lerp(b, f)
				sp.append([q, _hoehe_halle(q, ks), tiefe.call(q), lauf + l * f, ia.lerp(ib, f)])
			for h in hoehen.size() - 1:
				var i0 := wa.v.size()
				for e: Array in [[sp[0], hoehen[h]], [sp[1], hoehen[h]], [sp[1], hoehen[h + 1]], [sp[0], hoehen[h + 1]]]:
					var q: Vector2 = e[0][0]
					var o := Vector3(q.x, float(e[0][1]) + float(e[1]), q.y)
					wa.punkt(o, n3, Vector2(e[0][3], e[1]), Vector2(0, e[1]), _farbe(1, 0, e[0][2], _e_halle(o + n3 * 0.05, n3)))
				wa.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
			var qa: Vector2 = sp[0][0]
			var qb: Vector2 = sp[1][0]
			_quad(Vector3(qa.x, sp[0][1], qa.y), Vector3(qb.x, sp[1][1], qb.y), Vector3(qb.x, sp[1][1] + hd, qb.y), Vector3(qa.x, sp[0][1] + hd, qa.y))
			var k0: Vector2 = sp[0][4]
			var k1: Vector2 = sp[1][4]
			for e: Array in [[[qa, qb, k1, k0], [BORD, BORD, BORD, BORD], Vector3.UP], [[k0, k1, k1, k0], [BORD, BORD, 0.0, 0.0], n3]]:
				var i0 := ka.v.size()
				var orte := []
				for g in 4:
					var q: Vector2 = e[0][g]
					var s: Array = sp[0] if g == 0 or g == 3 else sp[1]
					var o := Vector3(q.x, float(s[1]) + float(e[1][g]), q.y)
					orte.append(o)
					ka.punkt(o, e[2], Vector2(s[3], br if g > 1 else 0.0), Vector2(0, BORD), _farbe(0, 1, s[2], _e_halle(o + Vector3(0, 0.05, 0), e[2])))
				ka.flaeche(i0, i0 + 1, i0 + 2, i0 + 3)
				_quad(orte[0], orte[1], orte[2], orte[3])
		lauf += l


## Dreiecke, wo die Vouten der Röhre an der kantigen Halle enden. zur = 1: Halle liegt vor dem Stützpunkt, -1: dahinter
func _vouten_zu(k: Kette, i: int, zur: float, nz: Netz) -> void:
	var no := Vector3.UP.cross(k.r[i]) * -zur
	for sd: float in [-1.0, 1.0]:
		var a := k.ql if sd < 0.0 else k.qr
		var i0 := nz.v.size()
		for e: Vector2 in [Vector2(a, k.h), Vector2(a - sd * 0.35, k.h), Vector2(a, k.h - 0.35)]:
			nz.punkt(k.ort(i, e.x, e.y), no, e, e, _farbe(0, 0, 14.0, 0.02))
		nz.dreieck(i0, i0 + 1, i0 + 2)


func _stirnwand(teile: Dictionary, ks: Array) -> void:
	var nz: Netz = teile["stirn"]
	var x := PackedFloat32Array([3256.9, 3258.2, 3262.0, 3265.0, 3268.0, 3272.0, 3275.65, 3276.55, 3280.0, 3284.0, 3287.0, 3290.0, 3293.3, 3296.6])
	var krone := PackedVector3Array()
	var s := 0.0
	for i in x.size():
		var q := Vector2(x[i], _front(x[i]))
		krone.append(Vector3(q.x, _platz(q) + 0.30, q.y))
	for i in x.size() - 1:
		var a := krone[i]
		var b := krone[i + 1]
		var no := Vector3(-(b.z - a.z), 0, b.x - a.x).normalized()           # nach Süden zur Brücke
		var offen := (x[i] > 3258.0 and x[i] < 3275.6) or (x[i] > 3276.5 and x[i] < 3289.9)
		var ua := a
		var ub := b
		ua.y = _hoehe_halle(_xz(a), ks) + (CLEAR if offen else -1.0)
		ub.y = _hoehe_halle(_xz(b), ks) + (CLEAR if offen else -1.0)
		var l := a.distance_to(b)
		_wandstueck(nz, a, b, ua, ub, no, s, s + l, true)
		_quad(a, b, ub, ua)
		s += l
	_krone(teile, krone, Vector3(0, 0, -1), 0.45, 0.0, true)
	# Rückseite der Brüstung zum Platz
	var ei: Netz = teile["einbau"]
	var ze: Netz = teile["zeichen"]
	var lage := [0.0, 0.0, 9.0, 0.0, Vector3(1, 0, 0)]
	var vor := Vector3(0, 0, 1)
	for e: Array in [[3265.2, Netz.KREUZ], [3269.4, Netz.KREUZ], [3273.1, Netz.KREUZ], [3279.5, Netz.PFEIL], [3282.9, Netz.PFEIL], [3287.2, Netz.PFEIL]]:
		var px: float = e[0]
		var q := Vector2(px, _front(px))
		var m := Vector3(px, _hoehe_halle(q, ks) + CLEAR + 0.62, q.y + 0.22)
		ei.quader(m, Vector3(1, 0, 0), Vector3.UP, vor, Vector3(0.80, 0.80, 0.36), Color(0.03, 0.03, 0.032, 0.3), lage)
		ze.zeichen(m + vor * 0.185, vor, Vector3(1, 0, 0), 0.76, 0.76, e[1], 6.0)
	for px: float in [3276.1, 3290.55]:
		var m := Vector3(px, 2.3 + 2.7, _front(px) + 0.13)
		ei.quader(m, Vector3(1, 0, 0), Vector3.UP, vor, Vector3(0.34, 1.0, 0.22), Color(0.025, 0.03, 0.028, 0.3), lage)
		for z in 3:
			ze.zeichen(m + vor * 0.115 + Vector3(0, 0.31 - 0.31 * z, 0), vor, Vector3(1, 0, 0), 0.24, 0.24, [Netz.ROT, Netz.GELB, Netz.GRUEN][z], 6.0 if z == 2 else 0.0, Color.WHITE if z == 2 else Color(0.12, 0.12, 0.12))
	var t := Vector3(3291.5, 2.3 + 3.6, _front(3291.5) + 0.06)
	ei.quader(t - vor * 0.02, Vector3(1, 0, 0), Vector3.UP, vor, Vector3(0.9, 0.9, 0.03), Color(0.4, 0.4, 0.4, 0.6), lage)
	ze.zeichen(t + vor * 0.005, vor, Vector3(1, 0, 0), 0.9, 0.9, Netz.Z327, 0.05)


## Platte in Geländehöhe mit Rand. vorn = Zahl der ersten Kanten ohne Rand
func _platte(nz: Netz, pg: PackedVector2Array, y: Callable, vorn: int) -> void:
	_auflagen.append([pg, y])
	var i0 := nz.v.size()
	for q in pg:
		nz.punkt(Vector3(q.x, y.call(q), q.y), Vector3.UP, q * 0.2, Vector2.ZERO, Color.WHITE)
	var tri := Geometry2D.triangulate_polygon(pg)
	for i in range(0, tri.size(), 3):
		nz.dreieck(i0 + tri[i], i0 + tri[i + 1], i0 + tri[i + 2])
		_faces.append_array(PackedVector3Array([nz.v[i0 + tri[i]], nz.v[i0 + tri[i + 1]], nz.v[i0 + tri[i + 2]]]))
	var n := pg.size()
	var fl := 0.0
	for i in n:
		fl += pg[i].cross(pg[(i + 1) % n])
	for i in range(vorn, n):
		var a := pg[i]
		var b := pg[(i + 1) % n]
		var no := (b - a).normalized().rotated(-PI * 0.5 if fl > 0.0 else PI * 0.5)
		var pa := Vector3(a.x, y.call(a), a.y)
		var pb := Vector3(b.x, y.call(b), b.y)
		nz.viereck([pa, pb, pb - Vector3(0, 0.6, 0), pa - Vector3(0, 0.6, 0)], Vector3(no.x, 0, no.y), [a * 0.2, b * 0.2, b * 0.2, a * 0.2], Vector2.ZERO, Color.WHITE)


## Bepflanzte Fläche zwischen den beiden Portalen an der Stauffenbergallee mit der Stützwand zur Fahrbahn stadteinwärts
func _hochbeet(nord: Kette) -> void:
	var teile := _neu()
	var e := nord.p.size() - 1
	var re := nord.r[e]
	var vor := Vector3.UP.cross(re)
	# Außenkante des Beets, vom Portal stadteinwärts an der Fahrbahn entlang (Luftbild 2025): dort liegt es auf Geländehöhe
	var sued: Kette = null
	for k: Kette in _ketten:
		if k.p0 and k.p[0].distance_to(Vector3(3135.9, 14.2, -2145.8)) < 4.0:
			sued = k
	var rand := PackedVector2Array([Vector2(3140.5, -2139.6), Vector2(3149.0, -2135.0), Vector2(3157.0, -2130.3), Vector2(3163.0, -2126.4), Vector2(3170.0, -2123.6), Vector2(3175.0, -2123.4), Vector2(3180.0, -2130.0)])
	# dicht abgetastet, sonst sticht das unebene Gelände zwischen zwei Punkten durch
	var dicht := PackedVector2Array()
	for i in rand.size() - 1:
		var n := ceili(rand[i].distance_to(rand[i + 1]) / 1.2)
		for k in n:
			dicht.append(rand[i].lerp(rand[i + 1], float(k) / n))
	dicht.append(rand[-1])
	rand = dicht
	var portal := PackedVector2Array()
	if sued != null:
		# oberer Rand des Portals, 0,5 m hinter dessen Stirn: Davor stand die Platte frei über der Einfahrt
		var hin := Vector3.UP.cross(sued.r[0])
		for q: float in [sued.ql - 1.5, sued.qr + 1.5]:
			portal.append(_xz(sued.p[0] + sued.r[0] * q + hin * 0.5))
		if portal[0].distance_to(Vector2(3139.7, -2148.4)) > portal[1].distance_to(Vector2(3139.7, -2148.4)):
			portal.reverse()
	var y := func(q: Vector2) -> float:
		for r in rand:
			if q.distance_squared_to(r) < 0.04:
				return terrain.ground_at(q.x, q.y) + 0.07
		return 20.02 - (q.x - 3137.0) * 0.0125
	# Wand links der Ausfahrt, parallel zur Rampe
	var w := PackedVector3Array()
	var ri := PackedVector3Array()
	var achse: Vector3 = nord.p[e]
	# bis zum Portal der Einfahrt, dort schließt eine Querwand das Beet ab. Weiter vorn trennt nur noch _trennwand die Rampen
	for i in 17:
		var q := _xz(achse + re * (nord.ql - 0.02) + vor * (2.0 * i))
		if not portal.is_empty():
			var ueber := (q - portal[0]).dot(_xz(vor))
			if ueber > 0.0:
				q -= _xz(vor) * ueber
		w.append(Vector3(q.x, float(y.call(q)) + 0.25, q.y))
		ri.append(-re)
		if w.size() > 1 and w[i].distance_to(w[i - 1]) < 1.99:
			break
	var nz: Netz = teile["platten"]
	var ka: Netz = teile["kappe"]
	for i in w.size() - 1:
		var ua := w[i]
		var ub := w[i + 1]
		ua.y = achse.y - 0.8
		ub.y = achse.y - 0.8
		_wandstueck(nz, w[i], w[i + 1], ua, ub, re, 2.0 * i, 2.0 * i + 2.0, true)
		_quad(w[i], w[i + 1], ub, ua)
	_krone(teile, w, -re, 0.45, 0.0, true, ri)
	if not portal.is_empty():
		var qa := w[w.size() - 1]
		var qb := Vector3(portal[0].x, qa.y, portal[0].y)
		var ua := Vector3(qa.x, achse.y - 0.2, qa.z)
		var ub := Vector3(qb.x, achse.y - 0.2, qb.z)
		_wandstueck(nz, qa, qb, ua, ub, vor, 0.0, qa.distance_to(qb), true)
		_quad(qa, qb, ub, ua)
		_krone(teile, PackedVector3Array([qa, qb]), -vor, 0.45, 0.0, true)
		_trennwand(teile)
	var pg := PackedVector2Array()
	for p in w:
		if portal.is_empty() or _xz(p).distance_to(portal[0]) > 0.3:
			pg.append(_xz(p))
	pg.append_array(portal)
	pg.append_array(rand)
	pg.append(_xz(achse + re * (nord.qr + 1.4)))
	_platte(teile["gras"], pg, y, 0)
	# Einfassung aus Betonborden
	for i in rand.size() - 1:
		var a := Vector3(rand[i].x, float(y.call(rand[i])), rand[i].y)
		var b := Vector3(rand[i + 1].x, float(y.call(rand[i + 1])), rand[i + 1].y)
		var d := (b - a).normalized()
		var q := d.cross(Vector3.UP).normalized()
		(teile["einbau"] as Netz).quader((a + b) * 0.5 + Vector3(0, -0.06, 0), q, q.cross(d).normalized(), d, Vector3(0.12, 0.26, a.distance_to(b) + 0.02), Color(0.36, 0.355, 0.34, 0.1), [float(i), 0.0, 9.0, 0.0, q])
	var loch := Geometry2D.offset_polygon(pg, -0.12)
	if not loch.is_empty():
		var fuss := achse.y
		_zonen.append([loch[0], func(_q: Vector2) -> float: return fuss, 9.0, true])
	_ablegen(teile, nord, 900.0)


## Trennwand zwischen den Rampen an der Stauffenbergallee: rund 2 m breit, vom Portal der Einfahrt weg auf einen Meter über der Fahrbahn
## fallend und zum Kopf hin flach auslaufend (Luftbild 2025). Die beiden Stützmauern der Karte dafür endeten als freie Scheibe auf der
## Straße, Vorplatz.mauern nimmt sie heraus
func _trennwand(teile: Dictionary) -> void:
	var nz: Netz = teile["platten"]
	var be: Netz = teile["beton"]
	var l := [Vector2(3139.0, -2150.4), Vector2(3118.5, -2161.5)]           # zur Ausfahrt
	var r := [Vector2(3138.0, -2149.2), Vector2(3119.3, -2159.2)]           # zur Einfahrt
	var n := 14
	var lo := []
	var ro := []
	for i in n + 1:
		var u := float(i) / n
		var a: Vector2 = (l[0] as Vector2).lerp(l[1], u)
		var b: Vector2 = (r[0] as Vector2).lerp(r[1], u)
		var oben := lerpf(14.35, 15.35, u) + lerpf(5.4, 1.0, smoothstep(0.0, 0.45, u)) - 0.65 * smoothstep(0.75, 1.0, u)
		lo.append(Vector3(a.x, oben, a.y))
		ro.append(Vector3(b.x, oben, b.y))
	var tief := Vector3(0, 13.4, 0)
	var s := 0.0
	for i in n:
		var a: Vector3 = lo[i]
		var b: Vector3 = lo[i + 1]
		var c: Vector3 = ro[i + 1]
		var d: Vector3 = ro[i]
		var t := b - a
		t.y = 0.0
		var no := t.normalized().cross(Vector3.UP)
		if no.dot(a - d) < 0.0:
			no = -no
		var len_ := t.length()
		_wandstueck(nz, a, b, a * Vector3(1, 0, 1) + tief, b * Vector3(1, 0, 1) + tief, no, s, s + len_, true)
		_wandstueck(nz, d, c, d * Vector3(1, 0, 1) + tief, c * Vector3(1, 0, 1) + tief, -no, s, s + len_, true)
		_deckel(be, a, b, c, d, Vector3.UP, s)
		_quad(a, b, b * Vector3(1, 0, 1) + tief, a * Vector3(1, 0, 1) + tief)
		_quad(d, c, c * Vector3(1, 0, 1) + tief, d * Vector3(1, 0, 1) + tief)
		_quad(a, b, c, d)
		s += len_
	var ka: Vector3 = lo[n]
	var kb: Vector3 = ro[n]
	var vor := ((ka + kb) - ((lo[0] as Vector3) + (ro[0] as Vector3))).slide(Vector3.UP).normalized()
	_wandstueck(nz, ka, kb, ka * Vector3(1, 0, 1) + tief, kb * Vector3(1, 0, 1) + tief, vor, 0.0, ka.distance_to(kb), true)
	_quad(ka, kb, kb * Vector3(1, 0, 1) + tief, ka * Vector3(1, 0, 1) + tief)
	# Leitbaken (Zeichen 605) vor dem Kopf, die Streifen fallen zur jeweiligen Fahrbahn hin
	var ein: Netz = teile["einbau"]
	var re := vor.cross(Vector3.UP)
	var lage := [0.0, 0.0, 9.0, 0.0, re]
	for sd: float in [-1.0, 1.0]:
		var o := (ka + kb) * 0.5 + vor * 0.7 + re * 0.62 * sd
		o.y = terrain.height_at(o.x, o.z)
		ein.quader(o + Vector3(0, 0.05, 0), re, Vector3.UP, vor, Vector3(0.42, 0.10, 0.80), Color(0.05, 0.05, 0.05, 0.2), lage)
		ein.quader(o + Vector3(0, 0.62, 0), re, Vector3.UP, vor, Vector3(0.25, 1.0, 0.04), Color(0.64, 0.64, 0.62, 0.3), lage)
		var quer := (re * sd - Vector3.UP * 0.55).normalized()
		for z in 4:
			ein.quader(o + Vector3(0, 0.27 + 0.24 * z, 0), quer, vor.cross(quer), vor, Vector3(0.27, 0.10, 0.046), Color(0.55, 0.035, 0.025, 0.3), lage)


# ------------------------------------------------------------------------------------------------------- Geländeausschnitt

const SCHNITT := """	if (has_tunnel) {
		// Gelände in der Röhre ausblenden, neben den Rampen nur die Zacken über der Fahrbahn (scripts/tunnels.gd mask_image)
		vec4 tunnelwert = texture(tunnel_tex, huv);
		float tunnelhoch = tunnelwert.a > 1.5 ? tunnelwert.a : 4.9;
		float tunneltief = mix(-3.0, 0.15, smoothstep(9.0, 20.0, tunnelhoch));
		float tunnelweg = tunnelwert.r + tunnelwert.b;
		// Die Schürzen der Geländefelder hängen 4 m unter der Oberfläche, wpos nennt aber deren Höhe
		float bodenhoch = wpos.y - (COLOR.g < 0.5 ? COLOR.r * 4.0 : 0.0);
		bool eigen = COLOR.r * COLOR.g * COLOR.a > 0.5;      // Rampenbelag (_belag_ablegen)
		if (!eigen && tunnelwert.g > 0.5 && bodenhoch < tunnelweg + tunnelhoch && bodenhoch > tunnelweg + tunneltief) {
			discard;
		}
	}
"""


func mask_image() -> Image:
	## Maske für den Gelände-Shader (1000 × 1000, 2 m/px): R + B = Fahrbahnhöhe (grob und Rest, halbe Genauigkeit reicht sonst nicht),
	## G = 0,5 + Abstand zum Rand / 4 (innen größer): Der Shader schneidet damit gerade Kanten statt 2-m-Stufen,
	## A = Höhe des Ausschnitts über der Fahrbahn, ab 20 nur das Gelände über der Fahrbahn
	if _cor.is_empty() and _troege.is_empty() and _zonen.is_empty():
		return null
	if Terrain._tun_shader == null:
		Terrain._tun_shader = WERKSTOFF_VORRAT.eigener(terrain.material.shader.code.replace("\t//@TUNNEL_CUT\n", SCHNITT))
	_bild = PackedFloat32Array()
	_bild.resize(4000000)
	_bild.fill(-1.0)
	for k: Kette in _ketten + _fremd:
		var n := k.p.size()
		var schritt := 3 if k.rad > 0.0 and n > 100 else 1
		var i := k.von if not (k.schnitt[0] as PackedFloat32Array).is_empty() else 0
		n = k.bis + 1 if not (k.schnitt[1] as PackedFloat32Array).is_empty() else n
		while i < n - 1:
			var j := mini(i + schritt, n - 1)
			_streifen(k.p[i], k.p[j], k.r[i], k.ql - 0.30, k.qr + 0.30, i == 0 and k.p0, j == k.p.size() - 1 and k.p1, k, Vector3.ZERO, Vector3.ZERO)
			i = j
	for tr: Array in _troege:
		var p: PackedVector3Array = tr[0]
		var r: PackedVector3Array = tr[1]
		var e: float = tr[2]
		var hl: PackedFloat32Array = tr[3]
		var hr: PackedFloat32Array = tr[4]
		for i in p.size() - 1:
			var li := maxf(hl[i], hl[i + 1])
			var re := maxf(hr[i], hr[i + 1])
			if li > 0.0 or re > 0.0:
				_streifen(p[i], p[i + 1], r[i], -(e + 0.40) if li > 0.0 else -e + 0.6, e + 0.40 if re > 0.0 else e - 0.6, false, i == p.size() - 2, null, tr[5], tr[6])
	for z: Array in _zonen:
		_vieleck(z[0], z[1], z[2], z.size() > 3)
	# Gras und Gebüsch stehen auf den Geländehöhen. Wo der Ausschnitt das Gelände wegnimmt, hingen sie sonst in der Röhre
	if terrain.cover != null and terrain.cover.get_width() == 1000 and terrain.grid_w == 2000:
		for ix in _kahl:
			var i := ix / 4
			var px := i % 1000
			var py := i / 1000
			var h := terrain.heights[(py * 2 + 1) * 2000 + px * 2 + 1] - _bild[ix] - _bild[ix + 2]
			if h > -3.5 and h < _bild[ix + 3] + 0.6:
				terrain.cover.set_pixel(px, py, Color(0, 0, 0))
	_kahl = PackedInt32Array()
	var img := Image.create_from_data(1000, 1000, false, Image.FORMAT_RGBAF, _bild.to_byte_array())
	_bild = PackedFloat32Array()
	img.convert(Image.FORMAT_RGBAH)
	return img


var _bild := PackedFloat32Array()
var _kahl := PackedInt32Array()


func _setze(ix: int, d: float, y: float, hoch: float) -> void:
	var g := clampf(0.5 + d * 0.25, -0.9, 3.0)
	if g <= _bild[ix + 1]:
		return
	var grob := roundf(y / 8.0) * 8.0
	if d > -0.6:
		_kahl.append(ix)
	_bild[ix] = grob
	_bild[ix + 1] = g
	_bild[ix + 2] = y - grob
	_bild[ix + 3] = hoch


## Band zwischen zwei Stützpunkten. Rampen (k leer) beginnen erst vor der Portalebene (po, vor)
func _streifen(a3: Vector3, b3: Vector3, r3: Vector3, ql: float, qr: float, ende0: bool, ende1: bool, k: Kette, po: Vector3, vor: Vector3) -> void:
	var a := _xz(a3)
	var b := _xz(b3)
	var ab := b - a
	var l := ab.length()
	if l < 0.01:
		return
	ab /= l
	var r := Vector2(-ab.y, ab.x)
	var rand := maxf(-ql, qr) + 5.0
	var lo := Vector2(minf(a.x, b.x) - rand - _x0, minf(a.y, b.y) - rand - _z0) * 0.5
	var hi := Vector2(maxf(a.x, b.x) + rand - _x0, maxf(a.y, b.y) + rand - _z0) * 0.5
	for py in range(maxi(int(lo.y), 0), mini(int(hi.y) + 1, 1000)):
		for px in range(maxi(int(lo.x), 0), mini(int(hi.x) + 1, 1000)):
			var q := Vector2(_x0 + px * 2.0 + 1.0, _z0 + py * 2.0 + 1.0) - a
			var u := q.dot(ab)
			if (u < -1.2 and not ende0) or (u > l + 1.2 and not ende1) or u < -5.0 or u > l + 5.0:
				continue
			var lat := q.dot(r)
			var d := minf(lat - ql, qr - lat)
			if d < -5.0:
				continue
			# Röhre und Rampe überlappen sich an der Portalebene, sonst bliebe zwischen beiden ein Grat stehen (_vorfeld deckt den Boden)
			if ende0:
				d = minf(d, u + 0.9)
			if ende1:
				d = minf(d, l - u + 0.9)
			var hoch := 30.0
			if k == null:
				d -= 0.02
				if vor != Vector3.ZERO:
					d = minf(d, (q + a - _xz(po)).dot(_xz(vor)) + 0.8)
			else:
				# nicht höher als DUENN: Bei flacher Überdeckung fehlte sonst der Straße darüber der Boden
				hoch = k.h + 0.03 if k.rad <= 0.0 else k.decke(clampf(lat, k.ql, k.qr)) + 0.38
				# Auf dem letzten Meter bis zum Kachelrand gilt der Wert des Randtexels. Verläuft die Röhre schräg dazu, blieb dort ein
				# Streifen der Geländeschürze stehen: ein heller Strich an Wand und Decke
				if px == 0 or py == 0 or px == 999 or py == 999:
					d += 0.5
					hoch += 0.12
					if k.rad > 0.0:                                     # im Gewölbe fällt die Decke zur Seite hin, dort zählt der höhere Wert
						hoch = k.decke(signf(lat) * maxf(absf(clampf(lat, k.ql, k.qr)) - 1.2, 0.0)) + 0.5
			_setze((py * 1000 + px) * 4, d, lerpf(a3.y, b3.y, clampf(u / l, 0.0, 1.0)), hoch)


## vorrang: ersetzt den Ausschnitt einer Röhre, wo das Gelände ohnehin über ihr liegt. Sonst gewann über der Röhre deren kleinere Höhe,
## und das Gelände stach fleckenweise durch das Beet
## hoch: Zahl oder Callable je Ort
func _vieleck(pg: PackedVector2Array, y: Callable, hoch: Variant, vorrang := false) -> void:
	var box := Rect2(pg[0], Vector2.ZERO)
	for q in pg:
		box = box.expand(q)
	box = box.grow(5.0)
	var n := pg.size()
	for py in range(maxi(int((box.position.y - _z0) * 0.5), 0), mini(int((box.end.y - _z0) * 0.5) + 1, 1000)):
		for px in range(maxi(int((box.position.x - _x0) * 0.5), 0), mini(int((box.end.x - _x0) * 0.5) + 1, 1000)):
			var q := Vector2(_x0 + px * 2.0 + 1.0, _z0 + py * 2.0 + 1.0)
			var d := INF
			for i in n:
				d = minf(d, q.distance_to(Geometry2D.get_closest_point_to_segment(q, pg[i], pg[(i + 1) % n])))
			if not Geometry2D.is_point_in_polygon(q, pg):
				d = -d
			if d > -5.0:
				var ix := (py * 1000 + px) * 4
				if vorrang and _bild[ix + 1] > -1.0 and _bild[ix + 3] < 5.0 and terrain.height_at(q.x, q.y) > _bild[ix] + _bild[ix + 2] + _bild[ix + 3] + 0.3:
					_bild[ix + 1] = -1.0
				_setze(ix, d, y.call(q), hoch.call(q) if hoch is Callable else hoch)
