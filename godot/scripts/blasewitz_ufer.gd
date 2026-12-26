extends RefCounted
## Blasewitz, Elbufer: Villen am Käthe-Kollwitz-Ufer, an Goetheallee, Vogesenweg, Waldparkstraße, Regerstraße, Hans-Böhm-Straße und Gautschweg. Aufgerufen von blasewitz.gd.
## Modelle und Vorgaben: tools/blasewitz/ufer/haeuser.py
## Vorland zwischen Straße und Elbe: Aussichtsbrüstung, Gartenmauer an der Villa Marie, Bänke, Poller, Laternen und Säulenbäume: tools/blasewitz/ufer/vorland.py

const VILLEN := preload("res://scripts/blasewitz_villen.gd")
const WEG := "res://assets/models/blasewitz/uferweg/"


static func _stuecke(tile: Tile) -> Dictionary:
	if not VILLEN.enabled or not FileAccess.file_exists(WEG + "stuecke.json"):
		return {}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(WEG + "stuecke.json"))
	return (d as Dictionary).get(tile.key, {}) if d is Dictionary else {}


static func daten(tile: Tile) -> void:
	var d := _stuecke(tile)
	if d.is_empty():
		return
	var city := tile.city
	# Bänke: Die Karte kennt nur den Ort. Am Elberadweg liegt keine Straße in der Nähe, nach der dressing.gd sie drehen könnte
	var alt: Array = d.get("baenke", [])
	city["props"] = (city.get("props", []) as Array).filter(func(p: Array) -> bool: return String(p[3]) != "bench" or not _dabei(p[0], p[1], alt))
	var leben: Dictionary = city.get("life", {})
	leben["furniture"] = (leben.get("furniture", []) as Array).filter(func(f: Array) -> bool: return String(f[0]) != "bench" or not _dabei(f[1], f[2], alt))
	if d.has("mauer_weg"):                    # an ihrer Stelle steht das Modell bruestung
		var m: Array = d["mauer_weg"]
		city["barriers"] = (city["barriers"] as Array).filter(func(b: Dictionary) -> bool:
			return absf(float(b["pts"][0][0]) - float(m[0])) > 0.05 or absf(float(b["pts"][0][1]) - float(m[1])) > 0.05)
	if d.has("laternen"):
		# Die Karte setzt die Leuchten des Käthe-Kollwitz-Ufers auf die Wiesenseite. Im Luftbild stehen die Maste auf der Häuserseite
		var von := float(d["laternen_weg"][0])
		var bis := float(d["laternen_weg"][1])
		var achsen := (city["roads"] as Array).filter(func(r: Dictionary) -> bool: return String(r.get("name", "")) == "Käthe-Kollwitz-Ufer")
		city["lamps"] = (city["lamps"] as Array).filter(func(l: Array) -> bool:
			return float(l[0]) < von or float(l[0]) > bis or not _nah(Vector2(l[0], l[1]), achsen, 8.0))
		for l: Array in d["laternen"]:
			(city["lamps"] as Array).append([l[0], l[1], -100.0, 0])      # dressing.gd nimmt die größere Höhe, also das Gelände
	var s: Array = d.get("saeulen", [])
	if not s.is_empty():                      # stehen in nach() als eigene schmale Bäume
		city["trees"] = (city["trees"] as Array).filter(func(b: Array) -> bool:
			return not s.any(func(q: Array) -> bool: return absf(float(b[0]) - float(q[0])) < 0.3 and absf(float(b[1]) - float(q[1])) < 0.3))


static func _dabei(x: float, z: float, baenke: Array) -> bool:
	return baenke.any(func(b: Array) -> bool: return absf(float(b[3]) - x) < 0.6 and absf(float(b[4]) - z) < 0.6)


static func _nah(p: Vector2, achsen: Array, weit: float) -> bool:
	for r: Dictionary in achsen:
		var q: Array = r["pts"]
		for i in q.size() - 1:
			if Geometry2D.get_closest_point_to_segment(p, Vector2(q[i][0], q[i][1]), Vector2(q[i + 1][0], q[i + 1][1])).distance_squared_to(p) < weit * weit:
				return true
	return false


static func vor(tile: Tile, noise: Texture2D) -> void:
	VILLEN.vor(tile, noise, "res://assets/models/blasewitz/ufer/")
	VILLEN.vor(tile, noise, WEG)


static func nach(tile: Tile, noise: Texture2D) -> void:
	var d := _stuecke(tile)
	_saeulen(tile, d.get("saeulen", []))
	var baenke: Array = d.get("baenke", [])
	if baenke.is_empty() or World.quitting or not ResourceLoader.exists(WEG + "bank.glb"):
		return
	var root := (load(WEG + "bank.glb") as PackedScene).instantiate()
	# Einmal setzen, dann vervielfältigen: Die Dreiecke der Kollision aus dem Netz zu lesen kostet den Kachelfaden jedes Mal ein Bild
	var muster := VILLEN.setzen({"datei": "bank", "ort": [0.0, 0.0, 0.0]}, root, noise)
	for b: Array in baenke:
		var bank: Node3D = muster.duplicate()
		var dreh := Basis(Vector3.UP, float(b[2]))
		var hoch := -INF                      # Pflaster über der höchsten Stelle darunter
		for q: Vector2 in [Vector2(0, 0), Vector2(-1.1, 0.1), Vector2(1.1, 0.1), Vector2(-1.1, 1.4), Vector2(1.1, 1.4), Vector2(0, 0.7)]:
			var w := dreh * Vector3(q.x, 0.0, q.y)
			hoch = maxf(hoch, tile.terrain.height_at(float(b[0]) + w.x, float(b[1]) + w.z))
		bank.transform = Transform3D(dreh, Vector3(b[0], hoch - 0.02, b[1]))
		tile._mods.append(bank)
	muster.free()
	root.free()


static func _saeulen(tile: Tile, liste: Array) -> void:
	## Säulenform gibt es unter den Baummodellen nicht: Parklinde, deren Krone bis unten reicht, stark verschmälert
	var netze := TreeModels.raw_lods("linde_park") if not liste.is_empty() else []
	for e: Array in liste:
		var art := TreeModels.TREES.find("linde_park")
		var knoten := Node3D.new()
		knoten.name = "Saeulenbaum"
		var breit := float(e[3]) / float(TreeModels.RADIUS[art])
		var p := Vector3(e[0], tile.terrain.height_at(e[0], e[1]) - 0.06, e[1])
		for l in netze.size():
			var mi := MeshInstance3D.new()
			mi.mesh = netze[l]
			mi.material_override = TreeModels.einzel_material(l)
			mi.transform = Transform3D(Basis(Vector3.UP, float(e[0])).scaled(Vector3(breit, float(e[2]) / float(TreeModels.HEIGHT[art]), breit)), p)
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l == 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = [40.0, 85.0, 2500.0][l]      # dazwischen blendet der Shader über (TreeModels.EINZEL)
			knoten.add_child(mi)
		var stamm := StaticBody3D.new()
		var form := CollisionShape3D.new()
		var zyl := CylinderShape3D.new()
		zyl.radius = 0.18
		zyl.height = 3.0
		form.shape = zyl
		form.position = p + Vector3.UP * 1.5
		stamm.add_child(form)
		knoten.add_child(stamm)
		tile._mods.append(knoten)
