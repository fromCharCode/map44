extends Node3D
## Haltestelle Trachenberger Platz nach Fotos von 2023: Wartehalle in Richtung Coschütz, Granitstreifen zwischen Gleis und Fahrspur an beiden
## Haltestellen, Litfaßsäule und Normaluhr. Masten, Anzeiger und die übrigen Wartehallen stellt stops.gd aus der Karte auf.

const PLATZ := Vector2(-91.5, -3820.3)                  # Normaluhr neben dem Lichtmast
const PLATZ_SUED := Vector2(-80.2, -3787.2)
# Gleis neben dem Mast: Ort des Masts, Anfang und Ende des Streifens (nur zur Auswahl der Strecke)
# Wartehallen der Haltestelle: x, z, Drehung, Höhe, Länge (die erste ergänzt karte, die übrigen stehen in der Karte)
const WARTEHALLEN := [[-156.0, -3870.5, -1.02, -2.49, 4.06], [-158.73, -3875.93, -1.02, -2.44, 6.06], [-165.95, -3890.42, -1.02, -2.37, 6.06],
	[-79.34, -3843.03, 1.161, -2.42, 4.06], [-51.09, -3740.17, 2.138, -1.84, 4.06], [-59.74, -3753.65, 2.138, -1.96, 4.06], [-125.63, -3778.25, -1.969, -2.12, 4.06]]
const STREIFEN := [[Vector2(-150.81, -3864.36), Vector2(-157.0, -3888.0), Vector2(-132.5, -3847.5)], [Vector2(-67.32, -3765.42), Vector2(-80.5, -3772.5), Vector2(-50.5, -3725.2)]]


## Ergänzungen zur Karte der Kachel, in der die Uhr steht
static func karte(city: Dictionary) -> void:
	var halt: Dictionary = city.get("stops", {})
	if halt.has("shelters"):
		(halt["shelters"] as Array).append(["wall_shelter", -156.0, -3870.5, -1.02, -2.49, "Trachenberger Platz"])


static func karte_sued(city: Dictionary) -> void:
	var leben: Dictionary = city.get("life", {})
	if leben.has("furniture"):
		(leben["furniture"] as Array).append(["litfass", PLATZ_SUED.x, PLATZ_SUED.y, 2.1, -2.3, 3])


## Unter den Dächern der Wartehallen regnet es nicht (Gruppe wertet env_manager.gd aus)
static func daecher(moderne: Node3D) -> void:
	for h: Array in WARTEHALLEN:
		var t := Node3D.new()
		t.add_to_group("trocken")
		var dreh := Basis(Vector3.UP, h[2])
		t.transform = Transform3D(dreh * Basis.from_scale(Vector3(h[4], 2.6, 1.58)), Vector3(h[0], float(h[3]) + 1.3, h[1]) + dreh * Vector3(0.0, 0.0, 0.03))
		moderne.add_child(t)


## Je Kachel ein Streifen entlang des haltenahen Gleises. Die Höhe kommt aus der Gleislage
static func streifen(moderne: Node3D, city: Dictionary, nr: int) -> void:
	var s: Array = STREIFEN[nr]
	var mast: Vector2 = s[0]
	var best: Array = []
	var nah := INF
	for r: Dictionary in city.get("rails", []):
		if String(r["kind"]) != "tram":
			continue
		var pts: Array = r["pts"]
		for i in pts.size() - 1:
			var q := Geometry2D.get_closest_point_to_segment(mast, Vector2(pts[i][0], pts[i][1]), Vector2(pts[i + 1][0], pts[i + 1][1]))
			if q.distance_to(mast) < nah:
				nah = q.distance_to(mast)
				best = pts
	if best.is_empty() or nah > 20.0:
		return
	var linie := PackedVector3Array()
	for i in best.size() - 1:                            # alle zwei Meter ein Querschnitt, nur zwischen Anfang und Ende
		var a := Vector3(best[i][0], best[i][2], best[i][1])
		var b := Vector3(best[i + 1][0], best[i + 1][2], best[i + 1][1])
		var n := maxi(1, ceili(a.distance_to(b) / 2.0))
		for k in n:
			linie.append(a.lerp(b, float(k) / n))
	var achse: Vector2 = ((s[2] as Vector2) - (s[1] as Vector2)).normalized()
	var lang: float = (s[2] as Vector2).distance_to(s[1])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Querschnitt: [Abstand vom Gleis, Höhe über dem Belag]; zum Gleis hin eine flache Mulde
	var profil := [Vector2(1.38, -0.04), Vector2(1.38, 0.035), Vector2(1.52, 0.05), Vector2(1.60, 0.105), Vector2(1.93, 0.115), Vector2(1.96, 0.095), Vector2(1.96, -0.04)]
	var vorher: Array = []
	var weg := 0.0
	for i in linie.size() - 1:
		var p := Vector2(linie[i].x, linie[i].z)
		var t := (p - (s[1] as Vector2)).dot(achse)
		if t < 0.0 or t > lang:
			continue
		var d := (Vector2(linie[i + 1].x, linie[i + 1].z) - p).normalized()
		var quer := Vector2(-d.y, d.x)
		if quer.dot(mast - p) < 0.0:
			quer = -quer
		var reihe: Array = []
		for e: Vector2 in profil:
			reihe.append(Vector3(p.x + quer.x * e.x, linie[i].y + e.y, p.y + quer.y * e.x))
		if not vorher.is_empty():
			var l: float = (reihe[0] as Vector3).distance_to(vorher[0])
			for k in profil.size() - 1:
				var breite := (profil[k] as Vector2).distance_to(profil[k + 1])
				var v0: float = (profil[k] as Vector2).x
				var nach_oben := (profil[k + 1] as Vector2) - (profil[k] as Vector2)
				var normale := Vector3(-nach_oben.y * quer.x, nach_oben.x, -nach_oben.y * quer.y).normalized()
				var ecken := [[vorher[k], Vector2(weg, v0)], [vorher[k + 1], Vector2(weg, v0 + breite)], [reihe[k + 1], Vector2(weg + l, v0 + breite)], [reihe[k], Vector2(weg + l, v0)]]
				var flaeche: Vector3 = ((ecken[1][0] as Vector3) - (ecken[0][0] as Vector3)).cross((ecken[2][0] as Vector3) - (ecken[0][0] as Vector3))
				var folge := [0, 1, 2, 0, 2, 3] if flaeche.dot(normale) < 0.0 else [0, 2, 1, 0, 3, 2]
				for f: int in folge:
					st.set_normal(normale)
					st.set_uv(ecken[f][1])
					st.set_color(Color(1.0, 1.0, 1.0, 0.0))
					st.add_vertex(ecken[f][0])
			weg += l
		vorher = reihe
	var mi := MeshInstance3D.new()
	mi.name = "Granitstreifen%d" % nr
	mi.mesh = st.commit()
	mi.material_override = Moderne._mats.get("BhGranit")
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = 220.0
	moderne.add_child(mi)


# --- Uhren ------------------------------------------------------------------------------------------------------------

var _zeiger: Array = []                                  # [Knoten, Gradzahl je Minute]
var _minute := -1


static func uhren(moderne: Node3D, flaechen: Array) -> void:
	## flaechen: [Mitte, Richtung des Blatts (x, z), Halbmesser], an der Normaluhr dazu der Ort des Schildes darunter
	var n := (load("res://scripts/strassenbahnmuseum_halt.gd") as GDScript).new() as Node3D
	n.name = "Uhren"
	n.call("_einrichten", flaechen)
	moderne.add_child(n)


func _einrichten(flaechen: Array) -> void:
	for f: Array in flaechen:
		var r: Vector2 = f[1]
		var g: float = f[2]
		if f.size() > 3:
			_schild(f[3], r)
		for z: Array in [[0.55, 0.075, 0.5, 0.004], [0.82, 0.050, 6.0, 0.008]]:
			var halter := Node3D.new()
			halter.transform = Transform3D(Basis(Vector3.UP, atan2(r.x, r.y)), f[0])
			var dreh := Node3D.new()
			var k := BoxMesh.new()
			k.size = Vector3(g * float(z[1]), g * float(z[0]) * 1.18, 0.004)
			k.material = Moderne._mats.get("TmSchwarz")
			var mi := MeshInstance3D.new()
			mi.mesh = k
			mi.position = Vector3(0.0, g * float(z[0]) * 0.41, z[3])
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = 110.0
			dreh.add_child(mi)
			halter.add_child(dreh)
			add_child(halter)
			_zeiger.append([dreh, z[2]])


func _schild(ort: Vector3, r: Vector2) -> void:
	var l := Label3D.new()
	l.font = load("res://assets/fonts/NotoSans-CondensedSemiBold.ttf")
	l.font_size = 56
	l.outline_size = 5                                   # kräftiger Schnitt, dünn verblasst die Schrift auf Weiß schon nach wenigen Metern
	l.outline_modulate = Color(0.05, 0.06, 0.08)
	l.pixel_size = 0.0031
	l.line_spacing = -6.0
	l.modulate = Color(0.05, 0.06, 0.08)
	l.double_sided = false
	l.shaded = true
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	l.visibility_range_end = 90.0
	l.text = "Trachenberger\nPlatz"
	l.transform = Transform3D(Basis(Vector3.UP, atan2(r.x, r.y)), ort)
	add_child(l)


func _ready() -> void:
	var t := Timer.new()
	t.wait_time = 2.0
	t.autostart = true
	t.timeout.connect(_stellen)
	add_child(t)
	_stellen()


func _stellen() -> void:
	var m := int(Timetable.now() / 60.0) % 720
	if m == _minute:
		return
	_minute = m
	for z: Array in _zeiger:
		(z[0] as Node3D).rotation.z = -deg_to_rad(float(m) * float(z[1]))
