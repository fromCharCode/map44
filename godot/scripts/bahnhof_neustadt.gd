extends "res://scripts/bahnhof.gd"
## Bahnhof Dresden-Neustadt am Schlesischen Platz: Einbau der beiden Modelle (tools/blender/bahn/neu_*.py), Gelände, Karte und das Leben
## darin. Koordinaten: s längs der Gleise nach Nordosten, v quer nach Südosten zum Platz, wie a und q im Modell.

const GID := "DESNATP19o0005Zc"
const ORT := Vector2(753.82, -1692.06)
const RICHTUNG := Vector2(0.713250, -0.700909)
const TIEF := -1.05                 # Gelände unter den Gebäuden, tiefer als jeder Fußboden
const STEIG := 6.22

const BAUTEN := [
	{"file": "../bahn/neu_empfang.glb", "x": 753.82, "y": 0.0, "z": -1692.06, "yaw": 44.5, "name": "BahnhofNeustadtEmpfang", "gruppe": "BahnhofNeustadt", "gids": [GID], "fern": {},
		"gegen": [Vector4(85.0, 90.0, 60.0, 80.0), Vector4(18.0, 14.0, 10.0, 14.0)]},
	{"file": "../bahn/neu_halle.glb", "x": 753.82, "y": 0.0, "z": -1692.06, "yaw": 44.5, "name": "BahnhofNeustadtHalle", "gruppe": "BahnhofNeustadt", "gids": [], "fern": {},
		"gegen": [Vector4(85.0, 90.0, 60.0, 80.0), Vector4(18.0, 14.0, 10.0, 14.0)]},
]

# Lage der Räume im Hallenlicht von moderne_halle.gdshader: Bahnsteighalle in der Zone der Mittelhalle, Empfangshalle in der des Saals
const LH := {"halle": Vector4(788.73, -1737.86, 0.713250, -0.700909)}
const LS := {"halle": Vector4(808.30, -1683.91, 0.713250, -0.700909)}
const N_HALLE := {
	"NStahl": [Color(0.120, 0.125, 0.122), 0.55, 0.0, 0.5, 0, LH],
	"NMast": [Color(0.230, 0.240, 0.240), 0.45, 0.0, 0.3, 0, LH],
	"NStein": [Color(0.360, 0.300, 0.215), 0.88, 0.0, 1.0, 5, {"platte": Vector2(1.15, 0.46), "halle": Vector4(788.73, -1737.86, 0.713250, -0.700909)}],
	"NDecke": [Color(0.170, 0.160, 0.135), 0.80, 0.0, 0.5, 1, {"platte": Vector2(12.0, 0.16), "fuge": 0.010, "wechsel": 0.12, "halle": Vector4(788.73, -1737.86, 0.713250, -0.700909)}],
	"NBelag": [Color(0.235, 0.225, 0.208), 0.65, 0.0, 0.6, 1, {"platte": Vector2(0.60, 0.40), "halle": Vector4(788.73, -1737.86, 0.713250, -0.700909)}],
	"NKante": [Color(0.290, 0.280, 0.260), 0.75, 0.0, 0.5, 1, {"platte": Vector2(1.20, 0.90), "halle": Vector4(788.73, -1737.86, 0.713250, -0.700909)}],
	"NLeit": [Color(0.060, 0.060, 0.060), 0.7, 0.0, 0.3, 3, LH],
	"NBeton": [Color(0.260, 0.252, 0.235), 0.85, 0.0, 1.0, 0, LH],
	"NSchotter": [Color(0.195, 0.165, 0.142), 0.95, 0.0, 0.5, 2, LH],
	"NRotSitz": [Color(0.300, 0.026, 0.022), 0.4, 0.0, 0.2, 0, LH],
	"NTafel": [Color(0.030, 0.032, 0.040), 0.5, 0.0, 0.2, 0, LH],
	"NHolz": [Color(0.560, 0.500, 0.370), 0.60, 0.0, 0.4, 0, LH],
	"NHolzDunkel": [Color(0.085, 0.052, 0.034), 0.60, 0.0, 0.3, 0, LH],
	"NBoden": [Color(0.240, 0.225, 0.200), 0.35, 0.0, 0.4, 1, {"platte": Vector2(0.60, 0.60), "halle": Vector4(788.73, -1737.86, 0.713250, -0.700909)}],
	"NDecke2": [Color(0.560, 0.550, 0.520), 0.80, 0.0, 0.3, 0, LH],
	"NFliese": [Color(0.560, 0.530, 0.430), 0.22, 0.0, 0.2, 1, {"platte": Vector2(0.15, 0.15), "fuge": 0.004, "versatz": 0.0, "wechsel": 0.05, "halle": Vector4(788.73, -1737.86, 0.713250, -0.700909)}],
	"NIWand": [Color(0.600, 0.530, 0.385), 0.85, 0.0, 0.2, 0, LS],
	"NIDecke": [Color(0.640, 0.590, 0.470), 0.85, 0.0, 0.15, 0, LS],
	"NIGold": [Color(0.300, 0.225, 0.080), 0.70, 0.0, 0.1, 0, LS],
	"NILaub": [Color(0.240, 0.250, 0.110), 0.80, 0.0, 0.1, 0, LS],
	"NIBoden": [Color(0.120, 0.112, 0.102), 0.34, 0.0, 0.45, 1, {"platte": Vector2(0.80, 0.40), "wechsel": 0.16, "halle": Vector4(808.30, -1683.91, 0.713250, -0.700909)}],
	"NISockel": [Color(0.075, 0.072, 0.068), 0.35, 0.0, 0.2, 0, LS],
}
# Tageslicht gegenüber dem Membrandach des Hauptbahnhofs, Lampenlicht bei Tag und bei Nacht. Der Tunnel ist immer gleich hell
const LICHT := {"NBoden": [0.16, 0.34, 0.34], "NDecke2": [0.16, 0.34, 0.34], "NFliese": [0.16, 0.34, 0.34], "NIWand": [0.372, 0.10, 0.30], "NIDecke": [0.396, 0.10, 0.30], "NIGold": [0.372, 0.10, 0.30],
	"NILaub": [0.372, 0.10, 0.30], "NIBoden": [0.36, 0.10, 0.30], "NISockel": [0.36, 0.10, 0.30]}
const HALLENTAG := 0.40

const EINFACH := {
	"NPappe": [Color(0.052, 0.050, 0.048), 0.90, 0.0],
	"NGlasDach": [Color(0.260, 0.310, 0.310), 0.08, 0.0, {"deckt": 0.46}],
	"NGlasStirn": [Color(0.400, 0.450, 0.430), 0.25, 0.0, {"deckt": 0.62}],
	"NGlasKlar": [Color(0.060, 0.070, 0.070), 0.04, 0.0, {"deckt": 0.20}],
	"NFenster": [Color(0.016, 0.019, 0.021), 0.06, 0.0],
	"NSchild": [Color(0.018, 0.018, 0.020), 0.50, 0.0],
	"NPlatten": [Color(0.300, 0.290, 0.265), 0.85, 0.0],
	"NBlatt": [Color(0.060, 0.115, 0.030), 0.60, 0.0, {"laub": true}],
}
const FLAECHEN := {
	"NPutzAussen": [[0.590, 0.560, 0.490], [0.500, 0.470, 0.400], [0.270, 0.250, 0.215], {}],
}
const N_LEUCHTEN := {
	"NGlasMatt": [Color(0.560, 0.580, 0.580), Color(0.86, 0.94, 1.0), 0.80, 0.02],
	"NILampe": [Color(0.780, 0.760, 0.700), Color(1.0, 0.86, 0.62), 0.50, 4.0],
}
const DURCHSICHTIG := ["NGlasDach", "NGlasStirn", "NGlasKlar", "NGlasMatt"]

# Gleise vom Empfangsgebäude aus gezählt
const GLEISE_N := {1: 20.9, 2: 8.8, 3: 3.7, 4: -9.0, 5: -13.3, 6: -25.85, 7: -31.55, 8: -43.4}
const ZUEGE_N := [
	[2, 62.0, ["steuer", "wagen", "wagen", "lok-"]],
	[7, 40.0, ["lok", "wagen", "wagen", "steuer-"]],
]
# Linien der Strecken nach Leipzig, Görlitz und zum Hauptbahnhof; Gleise und Minuten sind gesetzt
const PLAN_N := [
	[1, "S 1", "Meißen Triebischtal", "Radebeul, Coswig", 20, 30, 4, 23], [1, "S 2", "Flughafen", "Klotzsche", 35, 30, 5, 21], [2, "RE 50", "Leipzig Hbf", "Riesa, Wurzen", 8, 60, 4, 22],
	[3, "ICE", "Frankfurt (Main)", "Leipzig, Erfurt", 26, 120, 6, 20], [3, "IC", "Köln Hbf", "Leipzig, Hannover", 86, 120, 5, 19], [4, "RE 1", "Görlitz", "Bischofswerda, Bautzen", 16, 120, 6, 20],
	[4, "RB 60", "Görlitz", "Bischofswerda, Bautzen", 46, 60, 5, 22], [4, "RB 61", "Zittau", "Bischofswerda, Ebersbach", 106, 120, 6, 20], [2, "S 8", "Kamenz", "Radeberg", 44, 60, 5, 23],
	[5, "RE 1", "Dresden Hbf", "Dresden Mitte", 40, 120, 6, 21], [5, "RB 60", "Dresden Hbf", "Dresden Mitte", 12, 60, 5, 23], [6, "ICE", "Dresden Hbf", "", 33, 120, 7, 22],
	[7, "RE 50", "Dresden Hbf", "Dresden Mitte", 50, 60, 5, 23], [8, "S 1", "Schöna", "Hauptbahnhof, Pirna", 23, 30, 4, 23], [8, "S 2", "Pirna", "Hauptbahnhof, Heidenau", 8, 30, 5, 22],
]


static func _welt(s: float, v: float) -> Vector2:
	return ORT + RICHTUNG * s + Vector2(-RICHTUNG.y, RICHTUNG.x) * v


static func _hier(x: float, z: float) -> Vector2:
	var d := Vector2(x, z) - ORT
	return Vector2(d.dot(RICHTUNG), d.dot(Vector2(-RICHTUNG.y, RICHTUNG.x)))


static func umriss() -> Array:
	var r := []
	for p: Vector2 in [Vector2(-73.9, 24.0), Vector2(-63.6, -55.6), Vector2(80.0, -55.6), Vector2(80.0, 30.0), Vector2(103.9, 30.0), Vector2(103.9, 57.5), Vector2(-73.6, 57.5)]:
		r.append(_welt(p.x, p.y))
	return r


static func bereich() -> Rect2:
	var r := Rect2(ORT, Vector2.ZERO)
	for p: Vector2 in umriss():
		r = r.expand(p)
	return r.grow(14.0)


static func karte(city: Dictionary) -> void:
	Moderne.Altmarkt.karte(city, {"gid": GID, "gids": [GID], "umriss": umriss()})
	for r: Dictionary in city.get("rails", []):
		if String(r["kind"]) == "tram":
			continue
		for p: Array in r["pts"]:
			var q := _hier(p[0], p[1])
			if q.x > FELD_OST and q.x < 130.0 and q.y > -46.5 and q.y < 23.0:
				p[2] = 5.50                 # eben wie die Hochlage im Modell, die Karte schwankt um 15 cm
	_gleisfeld(city)


# --- Gleise vor der Halle -----------------------------------------------------------------------------------------
# Zwischen Bahndamm und Halle liegen die Brücke über die Hansastraße und ein Streifen auf der Stützmauer. Die Karte führt die Gleise dort
# als Damm: Die Schienen verschwanden unter der Brückenplatte. Jetzt liegen sie auf einem eigenen Bett, das beides in einem Zug überdeckt

const WEST := [Vector2(-58.9, -96.3), Vector2(-46.0, -97.6), Vector2(-28.3, -99.1), Vector2(-4.4, -101.5), Vector2(14.9, -104.7), Vector2(24.5, -106.2)]       # Westkante der Brücke: v, s
const PLATTE := [Vector2(-58.5, 5.53), Vector2(-46.0, 5.545), Vector2(-28.3, 5.555), Vector2(-13.3, 5.53), Vector2(-4.4, 5.515), Vector2(8.8, 5.47), Vector2(14.9, 5.46), Vector2(24.5, 5.42)]      # Höhe ihrer Platte
const FELD_OST := -59.0


static func _stufen(t: Array, v: float) -> float:
	for i in range(1, t.size()):
		if v < t[i].x or i == t.size() - 1:
			return lerpf(t[i - 1].y, t[i].y, clampf((v - t[i - 1].x) / (t[i].x - t[i - 1].x), 0.0, 1.0))
	return 0.0


## Höhe im Gleisfeld: vom Damm auf die Platte, vor der Halle auf deren Schotter; ueber = Maß über der Platte, ende = Höhe an der Halle
static func _feldhoehe(s: float, v: float, ueber: float, ende: float) -> float:
	var w := _stufen(WEST, v)
	return lerpf(_stufen(PLATTE, v) + ueber * smoothstep(w - 1.0, w + 2.0, s), ende, smoothstep(-72.0, -61.0, s))


static func _gleisfeld(city: Dictionary) -> void:
	var alle := []
	for r: Dictionary in city.get("rails", []):
		var nah := false
		if String(r["kind"]) != "tram":
			for p: Array in r["pts"]:
				var q := _hier(p[0], p[1])
				nah = nah or (q.x > -112.0 and q.x < -56.0 and q.y > -58.0 and q.y < 24.5)
		if not nah:
			alle.append(r)
			continue
		# Punkte alle zwei Meter, an den beiden Grenzen des Feldes genau einer; danach in Stücke drinnen und draußen teilen
		var pts: Array = r["pts"]
		var fein := [pts[0]]
		for i in pts.size() - 1:
			var a := Vector3(pts[i][0], pts[i][1], pts[i][2])
			var b := Vector3(pts[i + 1][0], pts[i + 1][1], pts[i + 1][2])
			var qa := _hier(a.x, a.y)
			var qb := _hier(b.x, b.y)
			var t := [1.0]
			if maxf(qa.x, qb.x) > -112.0 and minf(qa.x, qb.x) < -56.0:
				var n := ceili(a.distance_to(b) / 2.0)
				for j in range(1, n):
					t.append(float(j) / n)
			for g: Array in [[qa.x - _stufen(WEST, qa.y) + 1.0, qb.x - _stufen(WEST, qb.y) + 1.0], [qa.x - FELD_OST, qb.x - FELD_OST]]:
				if g[0] * g[1] < 0.0:
					t.append(g[0] / (g[0] - g[1]))
			t.sort()
			for f: float in t:
				var p := a.lerp(b, f)
				fein.append([p.x, p.y, p.z])
		var stueck := [fein[0]]
		var innen := false
		for i in fein.size() - 1:
			var m := _hier((fein[i][0] + fein[i + 1][0]) * 0.5, (fein[i][1] + fein[i + 1][1]) * 0.5)
			var drin := m.x > _stufen(WEST, m.y) - 1.0 and m.x < FELD_OST
			if i > 0 and drin != innen:
				alle.append(_stueck(r, stueck, innen))
				stueck = [fein[i]]
			innen = drin
			stueck.append(fein[i + 1])
		alle.append(_stueck(r, stueck, innen))
	city["rails"] = alle


static func _stueck(r: Dictionary, pts: Array, innen: bool) -> Dictionary:
	var k := r.duplicate()
	k["pts"] = pts.map(func(p: Array) -> Array:
		if not innen:
			return p.duplicate()
		var q := _hier(p[0], p[1])
		return [p[0], p[1], _feldhoehe(q.x, q.y, 0.05, 5.50 if q.y > -46.5 else float(p[2]))])
	k["bridge"] = innen or bool(r["bridge"])       # auf Brücken folgt die Schiene der Höhe im Gleis statt dem Gelände darunter
	return k


func _gleisbett() -> void:
	# Steine wie im Gelände: gleiche Textur, der Ton ist im Bild am Bahndamm daneben abgenommen
	var werkstoff := TexLib.tri_material("gravel", 0.7).duplicate() as StandardMaterial3D
	werkstoff.albedo_color = Color(0.67, 0.615, 0.565)
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var u := PackedVector2Array()
	var ix := PackedInt32Array()
	var quer := 41
	var laengs := 25
	for i in laengs + 1:
		for j in quer + 1:
			var q := lerpf(-57.6, 23.4, float(j) / quer)
			var w := _stufen(WEST, q) - 1.3
			var s := lerpf(w, FELD_OST, float(i) / laengs)
			if s > -66.0:
				q = maxf(q, -55.2)              # hier beginnt die Brüstung zur Hansastraße
			var y := _feldhoehe(s, q, 0.06, 5.49) - (0.05 if i == 0 else 0.0)
			v.append(ort(s, q, y))
			n.append(Vector3.UP)
			u.append(Vector2(s, q))
	for i in laengs:
		for j in quer:
			var a := i * (quer + 1) + j
			ix.append_array([a, a + quer + 1, a + 1, a + 1, a + quer + 1, a + quer + 2])
	var felder := []
	felder.resize(Mesh.ARRAY_MAX)
	felder[Mesh.ARRAY_VERTEX] = v
	felder[Mesh.ARRAY_NORMAL] = n
	felder[Mesh.ARRAY_TEX_UV] = u
	felder[Mesh.ARRAY_INDEX] = ix
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, felder)
	netz.surface_set_material(0, werkstoff)
	var mi := MeshInstance3D.new()
	mi.name = "Gleisbett"
	mi.mesh = netz
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = 900.0
	add_child(mi)


static func ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	## Das Höhenmodell läuft als Böschung durch Halle und Empfangsgebäude. Unter beiden liegt das Gelände jetzt tief, die Hochlage trägt
	## das Modell; vor der Stützmauer an der Hansastraße endet die Böschung
	var bb := bereich()
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var q := _hier(ox + x, oz + z)
			var i := z * w + x
			if q.x > -59.0 and q.x < 76.4 and q.y > -45.8 and q.y < 25.0:
				h[i] = TIEF
			elif q.x >= 76.4 and q.x < 92.0 and q.y > -45.8 and q.y < 23.3:
				# Ostkante: Zwischen den Bahnsteigen läuft das Gelände auf den Schotter der Halle zu, es lag bis 50 cm höher
				var steig := false
				for b: Vector2 in [Vector2(10.6, 19.1), Vector2(-7.3, 1.9), Vector2(-24.1, -15.0), Vector2(-41.7, -33.2)]:
					steig = steig or (q.y > b.x and q.y < b.y)
				if steig:
					h[i] = minf(h[i], 6.15) if q.x < 78.2 else h[i]
				else:
					h[i] = 5.40 if q.x < 78.2 else lerpf(5.47, h[i], smoothstep(80.0, 92.0, q.x))
			elif q.x > -72.4 and q.x < 79.0 and q.y >= 25.0 and q.y < 54.6:
				h[i] = TIEF
			elif q.x >= 79.0 and q.x < 102.8 and q.y > 31.2 and q.y < 54.6:
				h[i] = TIEF
			elif q.x > -76.0 and q.x < 106.0 and q.y >= 54.6 and q.y < 60.0:
				h[i] = minf(h[i], lerpf(-0.80, -0.30, smoothstep(30.0, 90.0, q.x)))
			elif q.y > -70.0 and q.y < -54.8 and q.x > -69.0 and q.x < -36.0:
				h[i] = minf(h[i], -0.72)    # an der Unterführung steht die Böschung vier Meter weiter in der Straße als sonst
			elif q.y > -64.0 and q.y < -54.8 and q.x > -66.0 and q.x < 80.0:
				h[i] = lerpf(minf(h[i], -0.72), h[i], smoothstep(72.0, 80.0, q.x))
			elif q.y >= -54.8 and q.y < 25.0 and q.x <= -59.0:
				var wand := -63.6 - (q.y + 55.6) * 10.6 / 79.6
				if q.x > wand + 1.2:
					h[i] = 5.15
				elif q.x > wand - 7.0:
					h[i] = minf(h[i], -0.80)
	return h


static func beleben(moderne: Node3D) -> void:
	var b := (load("res://scripts/bahnhof_neustadt.gd") as GDScript).new() as Node3D
	b.name = "BahnhofNeustadtLeben"
	b.call("_einrichten")
	moderne.add_child(b)


func _einrichten() -> void:
	mitte = ORT
	achse = RICHTUNG
	grad = 44.5
	plan = PLAN_N
	_zuege(ZUEGE_N)
	_gleisbett()
	for i in 4:
		var m: float = [14.85, -2.7, -19.55, -37.45][i]
		var gl := [i * 2 + 2, i * 2 + 1]                       # links und rechts, nach Nordosten gesehen von hinten gelesen
		for s: float in [-38.0, 21.6, 58.0]:
			_tafel(s, m, STEIG, 2.4, 0.62, [gl[1], gl[0]], 1.0)
			_tafel(s, m, STEIG, 2.4, 0.62, [gl[0], gl[1]], -1.0)
	_abfahrtstafel(ort(3.15, 26.75, 6.35), 0.0, 0.62, 0.3)
	var vorn := Basis(Vector3.UP, deg_to_rad(grad))
	var name_ := _text(ort(3.15, 55.95, 16.08), vorn, 0.84, 420.0, Color(0.95, 0.66, 0.05))
	name_.text = "BAHNHOF DRESDEN-NEUSTADT"
	var nach_hinten := Basis(Vector3.UP, deg_to_rad(grad + 180.0))
	for t: Array in [["Reisezentrum", -11.0, 30.45, true], ["Drogerie", 18.2, 30.45, true], ["Backwaren", -4.7, 51.25, false], ["Zeitungen", 3.15, 51.25, false], ["Blumen", 11.0, 51.25, false]]:
		var l := _text(ort(t[1], t[2], YI_BODEN + (3.72 if t[3] else 2.57)), vorn if t[3] else nach_hinten, 0.26, 60.0, Color(0.96, 0.94, 0.88))
		l.text = t[0]
	_reisende_neustadt()
	for a: float in [-14.0, -3.0, 9.0, 20.0]:
		_lampe(ort(a, 40.5, YI_BODEN + 6.0), 15.0)
	for a: float in [-40.0, -12.0, 16.0, 44.0]:
		for q: float in [14.85, -2.7, -19.55, -37.45]:
			_lampe(ort(a, q, STEIG + 4.4), 13.0)
	for q: float in [22.0, 8.0, -6.0, -20.0, -34.0]:
		_lampe(ort(3.15, q, 4.1), 9.0, 0.6)
	_trocken(ort(3.0, -15.6, 9.5), Vector3(154.0, 22.0, 80.0))          # Bahnsteighalle samt Tunnel
	_trocken(ort(3.15, 40.0, 8.0), Vector3(52.0, 18.4, 31.6))           # Eingangshalle


const YI_BODEN := -0.70


func lage(gleis: int) -> Array:
	return [GLEISE_N[gleis], 0]


func hoehe_schiene(_s: float, _halle: int) -> float:
	return 5.50 + SCHIENE


func _reisende_neustadt() -> void:
	var z := RandomNumberGenerator.new()
	z.seed = 1901                       # Eröffnungsjahr
	var wer := {}
	var stellen := _steller(wer, z)
	for b: Array in [[10.6, 19.1], [-7.3, 1.9], [-24.1, -15.0], [-41.7, -33.2]]:
		for _i in 7:
			var s := z.randf_range(-48.0, 70.0)
			if s > 3.0 and s < 18.0:
				s += 18.0                # nicht auf den Treppen
			var rechts := z.randf() < 0.5
			var v: float = b[1] - z.randf_range(1.6, 2.1) if rechts else b[0] + z.randf_range(1.6, 2.1)
			stellen.call("steht%d" % z.randi_range(0, 1), s, v, STEIG, Vector2(z.randf_range(-0.6, 0.6), 1.0 if rechts else -1.0))
	for q: Array in [[-3.0, 36.0], [8.5, 38.0], [-15.0, 34.5], [21.5, 35.5], [3.0, 47.0], [-9.5, 47.5]]:
		for i in z.randi_range(1, 3):
			var w := TAU * i / 3.0 + z.randf()
			stellen.call("steht%d" % z.randi_range(0, 1), q[0] + cos(w) * 0.6, q[1] + sin(w) * 0.6, YI_BODEN, Vector2(-cos(w), -sin(w)))
	for x: float in [-12.5, -6.0, 12.0, 18.5]:
		for i in 4:
			for d: float in [-1.0, 1.0]:
				if z.randf() < 0.35:
					stellen.call("sitzt%d" % z.randi_range(0, 3), x + d * 0.30, 40.3 + i * 0.62, YI_BODEN + 0.47, Vector2(d, 0.0))
	_figuren(wer, z)
