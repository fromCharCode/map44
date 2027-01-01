class_name PostplatzFreiberger
extends RefCounted
## Freiberger Straße zwischen Postmeilensäule und Ammonstraße: Rasengleis, Baumreihe auf der Nordseite, Hochhaus an der Ecke.
##
## Das Orthophoto 2025/26 zeigt hier Rasen zwischen und neben den Schienen. Den Boden stellen die Datendateien der Kachel um
## (tools/blender/postplatz/boden.py: kein Gleisbett, Klasse Rasen), damit dort dieselbe Wiese mit denselben Halmen wächst wie daneben.
## Dazu kommen ein gerader Bord zwischen Rasen und Fahrbahn, und die Betonschwellen, die roads.gd auf jedem eigenen Bahnkörper setzt,
## verschwinden: Im Rasengleis sieht man sie nicht.

const VON := -282.5                            # Überweg an der Zufahrt
const BIS := -103.0                            # Überweg an der Hertha-Lindner-Straße
const NORD := -56.0
const SUED := -8.0
## Ränder der Fahrbahnen zum Rasengleis: Mitte der gestuften Kante in der Bodenmaske, geglättet, von West nach Ost. Die
## Bodenmaske hat ein Raster von einem halben Meter, am schrägen Rand lief der Rasen deshalb in Wellen in die Fahrbahn. Im Orthophoto ist er gerade
const RAND_NORD := [
	Vector2(-281.28, -21.56), Vector2(-261.90, -26.41), Vector2(-247.84, -29.79), Vector2(-193.90, -41.67), Vector2(-191.26, -42.19),
	Vector2(-187.79, -42.72), Vector2(-118.90, -52.09), Vector2(-104.28, -54.00),
]
const RAND_SUED := [
	Vector2(-281.09, -8.64), Vector2(-271.57, -11.72), Vector2(-265.65, -13.03), Vector2(-256.84, -15.66), Vector2(-249.53, -18.08),
	Vector2(-243.71, -19.53), Vector2(-219.34, -25.05), Vector2(-199.20, -28.79), Vector2(-175.76, -32.96), Vector2(-174.99, -33.25),
	Vector2(-174.28, -33.66), Vector2(-171.83, -35.65), Vector2(-171.03, -36.19), Vector2(-170.19, -36.56), Vector2(-169.14, -36.84),
	Vector2(-123.86, -41.64), Vector2(-122.12, -41.71), Vector2(-118.41, -41.38), Vector2(-117.09, -41.41), Vector2(-109.44, -42.27),
	Vector2(-104.48, -42.98),
]
## Querschnitte von der Fahrbahn zum Gleis: Abstand vom Rand und Höhe über der Fahrbahn. Rinne und Bord decken zusammen die Stufen der Maske
const RINNE := [Vector2(-0.27, -0.05), Vector2(-0.27, 0.018), Vector2(0.05, 0.012)]
const BORD := [Vector2(0.05, -0.02), Vector2(0.05, 0.085), Vector2(0.07, 0.105), Vector2(0.22, 0.105), Vector2(0.22, -0.06)]
## Bäume, die der Karte fehlen: x, z, Höhe. Aus DOM1 und Orthophoto, die Kronen der Reihe gehen dort ineinander über
const BAEUME := [
	[-254.0, -41.5, 13.5], [-247.0, -42.3, 13.0], [-222.0, -48.6, 13.0], [-214.0, -50.2, 12.5], [-199.5, -53.0, 13.5], [-189.5, -54.8, 14.8],
	[-182.5, -56.4, 14.0], [-161.5, -59.4, 13.7], [-153.5, -60.8, 14.6], [-130.5, -63.4, 12.0], [-114.5, -65.0, 14.2],
]

## Hochhaus Ecke Ammonstraße gegenüber der Postmeilensäule, Aufbau wie FacadeTowers.TOWERS. Foto von der Säule aus: weißer Putz, graubraune
## Felder zwischen den Fenstern, zwei Balkonstränge in der 0,8 m vorstehenden Scheibe der Ostseite, Südgiebel bis auf die Balkone an der Westecke
## geschlossen. West- und Nordseite sind nicht belegt: Die Vermessung zeigt im Westen dieselbe Scheibe, darum gespiegelt.
const FENSTER := [[".", 0.15], ["W", 1.5], ["F", 1.6], ["W", 1.5], ["F", 1.6], [".", 2.15], [".", 13.3], [".", 2.15], ["F", 1.6], ["W", 1.5], ["F", 1.6], ["W", 1.5], [".", 0.15]]
const STRANG := [[".", 0.9], ["L", 4.8], [".", 1.8], ["L", 4.8], [".", 0.9]]
const BALKON := [Color(0.74, 0.79, 0.76)]
const TUERME := {
	"DESNATPU1000GkD2": {"fh": 2.85, "y0": 1.45, "rows": 10, "frame": Color(0.84, 0.83, 0.80), "panel": [Color(0.58, 0.525, 0.46)], "entry": [-1, -1],
		"sides": [
			{"a": Vector2(-102.9, -119.1), "b": Vector2(-99.2, -88.8), "axes": FENSTER},
			{"a": Vector2(-101.1, -110.6), "b": Vector2(-99.5, -97.4), "axes": STRANG, "panel": BALKON},
			{"a": Vector2(-113.5, -87.1), "b": Vector2(-117.2, -117.4), "axes": FENSTER},
			{"a": Vector2(-115.3, -95.6), "b": Vector2(-116.9, -108.7), "axes": STRANG, "panel": BALKON},
			{"a": Vector2(-99.2, -88.8), "b": Vector2(-113.5, -87.1), "axes": [[".", 11.0], ["L", 2.6], [".", 0.7]], "panel": BALKON}]},
}
## Wandfarben nach demselben Foto. Art 3 statt Plattenbau: Gedämmter Putz hat weder Plattenfugen noch die ausgewürfelten Farbachsen
const AUSSEHEN := {
	"DESNATPU1000GkD2": {"style": 3, "era": 11, "wall": "e6e3db", "fh": 2.85, "y0": 1.45, "trim": "e6e3db", "plain": true, "sauber": 1.0},
	"DESNATPU1000CLC1": {"style": 4, "era": 12, "wall": "cbc4b4"},
}


static func einbauen(tile: Tile) -> void:
	## Vor dem Straßenbau: fehlende Bäume in die Kartendaten, den Rest macht dressing.gd wie bei allen anderen
	var liste: Array = tile.city.get("trees", [])
	for b: Array in BAEUME:
		var h: float = b[2]
		liste.append([b[0], b[1], tile.terrain.height_at(b[0], b[1]), h, 0, h * 0.32 + 0.6])
	for b: Dictionary in tile.city.get("buildings", []):
		if AUSSEHEN.has(b.get("gid", "")):
			b["look"] = AUSSEHEN[b["gid"]]


static func borde(boden: Terrain, ziel: Node3D, granit: Material) -> void:
	## Pflasterrinne und Bordstein entlang beider Ränder. Die Höhe folgt der Fahrbahn
	for seite: Array in [[RAND_NORD, 1.0], [RAND_SUED, -1.0]]:
		var ort := PackedVector2Array()             # alle höchstens 1 m ein Querschnitt, das Gelände hat ein Raster von 1 m
		var linie: Array = seite[0]
		for i in linie.size() - 1:
			var a: Vector2 = linie[i]
			var b: Vector2 = linie[i + 1]
			var n := ceili(a.distance_to(b))
			for j in n:
				ort.append(a.lerp(b, float(j) / n))
		ort.append(linie[-1])
		var quer: Array[Vector3] = []
		var hoehe := PackedFloat32Array()
		var lauf := PackedFloat32Array()
		var s := 0.0
		for i in ort.size():
			var t := (ort[mini(i + 1, ort.size() - 1)] - ort[maxi(i - 1, 0)]).normalized()
			quer.append(Vector3(-t.y, 0.0, t.x) * float(seite[1]))
			s += ort[i].distance_to(ort[maxi(i - 1, 0)])
			lauf.append(s)
			var p := ort[i] - Vector2(quer[i].x, quer[i].z) * 0.3
			hoehe.append(boden.height_at(p.x, p.y))
		var netz := ArrayMesh.new()
		for profil: Array in [RINNE, BORD]:
			var v := PackedVector3Array()
			var nn := PackedVector3Array()
			var uv := PackedVector2Array()
			var farbe := PackedColorArray()
			var ix := PackedInt32Array()
			var hoch := 1.0                         # Texturhöhe, ab 1 m, damit keine Lagerfuge auf der Kante liegt
			for k in profil.size() - 1:
				var u: Vector2 = profil[k]
				var w: Vector2 = profil[k + 1]
				var r := (w - u).normalized()
				for i in ort.size():
					# an den Überwegen läuft der Bord auf 2 cm aus
					var flach := lerpf(0.2, 1.0, clampf(minf(lauf[i], s - lauf[i]), 0.0, 1.0)) if profil == BORD else 1.0
					for q: Vector2 in [u, w]:
						v.append(Vector3(ort[i].x, hoehe[i] + q.y * flach, ort[i].y) + quer[i] * q.x)
						nn.append((quer[i] * -r.y + Vector3.UP * r.x).normalized())
						farbe.append(Color(0.95, 1.0, 0.35, 0.0))
					uv.append(Vector2(lauf[i], hoch))
					uv.append(Vector2(lauf[i], hoch + u.distance_to(w)))
				hoch += u.distance_to(w)
				var c := v.size() - 2 * ort.size()
				for i in ort.size() - 1:
					var d := c + 2 * i
					if (v[d + 1] - v[d]).cross(v[d + 2] - v[d]).dot(nn[d]) < 0.0:
						ix.append_array([d, d + 1, d + 2, d + 1, d + 3, d + 2])
					else:
						ix.append_array([d, d + 2, d + 1, d + 1, d + 2, d + 3])
			var teil := []
			teil.resize(Mesh.ARRAY_MAX)
			teil[Mesh.ARRAY_VERTEX] = v
			teil[Mesh.ARRAY_NORMAL] = nn
			teil[Mesh.ARRAY_TEX_UV] = uv
			teil[Mesh.ARRAY_COLOR] = farbe
			teil[Mesh.ARRAY_INDEX] = ix
			netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, teil)
			if profil == BORD:
				var flaechen := PackedVector3Array()
				for i in ix:
					flaechen.append(v[i])
				var form := ConcavePolygonShape3D.new()
				form.backface_collision = true
				form.set_faces(flaechen)
				var cs := CollisionShape3D.new()
				cs.shape = form
				var koerper := StaticBody3D.new()
				koerper.name = "Bord_koerper"
				koerper.collision_layer = 1
				koerper.add_child(cs)
				ziel.add_child(koerper, true)
		netz.surface_set_material(0, TexLib.tri_material("cobble", 0.80))
		netz.surface_set_material(1, granit)
		var mi := MeshInstance3D.new()
		mi.name = "Bord"
		mi.mesh = netz
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 330.0             # ab der Mitte der 180 m langen Linie gemessen
		ziel.add_child(mi, true)


static func schwellen(strassen: Node) -> void:
	## Schwellen im Abschnitt auf null verkleinern
	if strassen == null:
		return
	var feld := AABB(Vector3(VON, -50.0, NORD), Vector3(BIS - VON, 100.0, SUED - NORD))
	for n in strassen.get_children():
		var mi := n as MultiMeshInstance3D
		if mi == null or mi.multimesh == null or mi.multimesh.mesh != Roads._sleeper_mesh or not mi.multimesh.get_aabb().intersects(feld):
			continue
		var puffer := mi.multimesh.buffer
		var neu := false
		for i in range(0, puffer.size() - 11, 12):     # je Exemplar drei Zeilen zu vier Werten, die Lage steht in der vierten Spalte
			var x := puffer[i + 3]
			var z := puffer[i + 11]
			if x > VON and x < BIS and z > NORD and z < SUED:
				for k: int in [0, 1, 2, 4, 5, 6, 8, 9, 10]:
					puffer[i + k] = 0.0
				neu = true
		if neu:
			mi.multimesh.buffer = puffer
