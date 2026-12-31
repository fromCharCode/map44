extends RefCounted
## Sammelnetze der Blasewitzer Häuser für die mittlere und die ferne Stufe. Jede Fläche ist ein Zeichenaufruf, dazu kommen Tiefe und Schatten, und ein
## Haus hat je Stufe rund zehn Flächen. In der Ferne bleiben eine für alle deckenden Werkstoffe, eine für das Glas und, wo es eines gibt, eine für das
## durchscheinende Balkongitter. In der mittleren Stufe ist Stein eine eigene Fläche: Er zeigt beide Seiten, die glatten Werkstoffe nur die vordere.
## In der Ferne liegt die Rückseite des Steins stattdessen als eigene Dreiecke im Netz, dafür wären es in der Mitte zu viele.
##
## tools/blasewitz/raum/sammelnetze.gd rechnet die Netze vorab und legt sie als <Haus>.sammel.res neben das Modell. Im Spiel ginge das nicht: Netzdaten
## liest nur der Renderer aus, und der Kachelfaden wartet dabei je Fläche ein Bild lang auf den Hauptfaden.
## Die Datei nennt nur die Namen der Werkstoffe. Ihre Farben und Werte kommen beim Setzen aus StadtteilBauten._mats in eine Tabelle, jede Ecke trägt
## in CUSTOM0 die Zeile ihres Werkstoffs. Der Shader entsteht aus dem Quelltext von landmark_stone.gdshader und rechnet damit dasselbe Bild.
## Passt eine Datei nicht zum Modell, bleibt das Haus, wie es ist.
## Dazu stehen die Dreiecke der Kollision in der Datei: Auch sie aus dem Netz zu lesen kostet den Kachelfaden je Haus ein Bild des Hauptfadens.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const ENDUNG := ".sammel.res"
const FASSUNG := 4                                      # erhöhen, wenn sich der Aufbau der Datei ändert
const STUFEN := ["mittel", "fern"]
const FLAECHEN := ["Stein", "Sammel"]                   # zusammengelegte Flächen. Alle anderen tragen den Namen ihres Werkstoffs (Glas, Gitter, Bildwerke)
const STEIN := "res://shaders/landmark_stone.gdshader"
# Aufbau einer Tabellenzeile, je Eintrag ein Bildpunkt mit vier Zahlen. Alle Werte des Steinshaders außer den festen unten
const FELDER := [["c_hell", "schwarz"], ["c_mittel", "fuge"], ["c_dunkel", "bosse"], ["c_schwarz", "neu"], ["fugen_farbe", "fugen_hell"], ["band_farbe", "rau"],
	["quader", "band"], ["alt", "jung", "ton", "streu"], ["unruhe", "wolken", "fahnen", "kipp"], ["ruhe", "schar", "ziegel", "falz"], ["metall", "korn", "glatt"]]
const FEST := {"figur": "false", "flut": "0.0", "flut_farbe": "vec3(1.0)", "flut_kraft": "0.0"}      # Bildwerke und Anstrahlung bleiben eigene Flächen

static var enabled := not OS.has_environment("MAP44_OHNE_SAMMEL")      # aus nur für Vergleichsbilder
static var _shader := {}                                # Fläche ("Sammel" zeigt Vorderseiten, "Stein" beide) -> Shader
static var _vorgaben := {}                              # Wert des Steinshaders -> Vorgabe
static var _versucht := false
static var _schloss := Mutex.new()


## Vor StadtteilBauten.setzen(): Nimmt das Kollisionsnetz aus dem Modell, wenn die Datei dazu passt. Dann gehört nach dem Setzen kollision() dazu
static func vorbereiten(datei: Resource, root: Node, glb: String) -> bool:
	if datei == null or not passt(datei, root, glb):
		return false
	_stufe(root, "kollision").mesh = ArrayMesh.new()
	return true


static func kollision(datei: Resource, modul: Node) -> void:
	for k in modul.get_children():
		if k is StaticBody3D:
			((k.get_child(0) as CollisionShape3D).shape as ConcavePolygonShape3D).set_faces(datei.get_meta("kollision"))


## Tauscht die Stufen der gesetzten Häuser aus. paare: [[StadtteilBauten, mit vorbereiten() geprüfte Sammeldatei oder null]], alle Häuser eines Aufrufs
## teilen Tabelle und Werkstoff. Läuft im Kachelfaden, bevor die Häuser in den Baum kommen
static func ersetzen(paare: Array) -> int:
	var shader := _bauen()
	if shader.is_empty():
		return 0
	var mats := StadtteilBauten._mats
	var zeilen := PackedFloat32Array()
	var fertig: Array = []                              # [Instanz, Netz, erste Zeile]
	var zahl := 0
	for nr in paare.size():
		var datei: Resource = paare[nr][1]
		var modul: Node = paare[nr][0]
		if datei == null:
			continue
		var erste := zeilen.size() / (FELDER.size() * 4)
		var neu := PackedFloat32Array()
		var ganz := true
		var geruest := _stufe(modul, STUFEN[0]).mesh is Netzplatz      # dann gibt es keine eigenen Flächen, auf die das Haus zurückfallen könnte
		for nm: String in datei.get_meta("stoffe"):
			var z := _zeile(mats.get(nm))
			ganz = ganz and not z.is_empty()
			neu.append_array(z)
		for st: String in STUFEN:
			var netz: ArrayMesh = datei.get_meta(st)
			for i in netz.get_surface_count():
				ganz = ganz and (netz.surface_get_name(i) in FLAECHEN or mats.has(netz.surface_get_name(i)))
		if not ganz:
			push_warning("Sammelnetz: Werkstoff fehlt oder ohne Tabellenform an %s, das Haus %s" % [modul.name, "zeigt dort Putz" if geruest else "behält seine Flächen"])
			if not geruest:
				continue
			neu.clear()
			for nm: String in datei.get_meta("stoffe"):
				var z := _zeile(mats.get(nm))
				neu.append_array(z if not z.is_empty() else _zeile(mats["Putz"]))
		zeilen.append_array(neu)
		zahl += 1
		for st: String in STUFEN:
			fertig.append([_stufe(modul, st), datei.get_meta(st), erste])
	if fertig.is_empty():
		return 0
	var bild := Image.create_from_data(FELDER.size(), zeilen.size() / (FELDER.size() * 4), false, Image.FORMAT_RGBAF, zeilen.to_byte_array())
	var tabelle := ImageTexture.create_from_image(bild)
	var sammel := {}
	for g: String in shader:
		var m := ShaderMaterial.new()
		m.shader = shader[g]
		m.set_shader_parameter("tabelle", tabelle)
		for k: String in ["noise_tex", "fleck_tex", "korn_tex"]:
			m.set_shader_parameter(k, (mats["Putz"] as ShaderMaterial).get_shader_parameter(k))
		sammel[g] = m
	for f: Array in fertig:
		var mi: MeshInstance3D = f[0]
		var netz: ArrayMesh = f[1]
		mi.mesh = netz
		for i in netz.get_surface_count():
			var nm := netz.surface_get_name(i)
			mi.set_surface_override_material(i, sammel[nm] if sammel.has(nm) else mats.get(nm, mats["Putz"]))
		mi.set_instance_shader_parameter("block", f[2])
	return zahl


## Gehört die Datei zu diesem Modell? Der Abdruck vergleicht Werkstoffe, Größen und Hüllen und gilt auch im exportierten Spiel. In der Entwicklung zählt
## dazu die Prüfsumme der GLB, aus der das geladene Modell importiert ist
static func passt(datei: Resource, root: Node, glb: String) -> bool:
	if int(datei.get_meta("fassung", 0)) != FASSUNG:
		return false
	var netze := {}
	for st: String in STUFEN:
		var mi := _stufe(root, st)
		if mi == null or not datei.has_meta(st):
			return false
		if mi.mesh is Netzplatz:                        # Gerüst: Den Abdruck des Modells hat geruest_bauen.gd vermerkt
			return datei.has_meta("kollision") and datei.get_meta("abdruck") == root.get_meta(&"abdruck", "")
		netze[st] = mi.mesh
	var ko := _stufe(root, "kollision")
	if ko == null or not datei.has_meta("kollision"):
		return false
	netze["kollision"] = ko.mesh
	if datei.get_meta("abdruck") != abdruck(netze):
		return false
	var md5 := import_md5(glb)
	return md5 == "" or md5 == datei.get_meta("md5")


static func abdruck(netze: Dictionary) -> String:
	var t := ""
	for st: String in netze:
		var m := netze[st] as ArrayMesh
		var h := m.get_aabb()
		t += "%s %s %s;" % [st, h.position.snapped(Vector3.ONE * 0.001), h.size.snapped(Vector3.ONE * 0.001)]
		for i in m.get_surface_count():
			var stoff := m.surface_get_material(i)
			t += "%s %d %d;" % [stoff.resource_name if stoff != null else "", m.surface_get_array_len(i), m.surface_get_array_index_len(i)]
	return t.md5_text()


static func import_md5(glb: String) -> String:
	## Prüfsumme der Quelldatei beim letzten Import, "" ohne Importordner (exportiertes Spiel)
	var p := "res://.godot/imported/%s-%s.md5" % [glb.get_file(), glb.md5_text()]
	return FileAccess.get_file_as_string(p).get_slice("\"", 1) if FileAccess.file_exists(p) else ""


static func _stufe(modul: Node, st: String) -> MeshInstance3D:
	for n in modul.find_children("*_" + st, "MeshInstance3D", true, false):
		return n
	return null


static func _zeile(m: Material) -> PackedFloat32Array:
	## Werte eines Werkstoffs in der Reihenfolge von FELDER, leer bei Werkstoffen, die der Steinshader nicht nachbilden kann
	var z := PackedFloat32Array()
	var werte := {"glatt": 0.0}
	if m is StandardMaterial3D and m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED and m.albedo_texture == null and not m.emission_enabled:
		var c: Color = m.albedo_color.srgb_to_linear()
		werte = {"glatt": 1.0, "c_mittel": Vector3(c.r, c.g, c.b), "rau": m.roughness, "metall": m.metallic}
	elif not m is ShaderMaterial or m.shader.resource_path != STEIN:
		return z
	else:
		for k: String in FEST:                          # Bildwerke und angestrahlte Flächen rechnet nur der volle Shader
			var w: Variant = m.get_shader_parameter(k)
			if k != "flut_farbe" and w != null and float(w) != 0.0:
				return z
	for feld: Array in FELDER:
		var n := 0
		for k: String in feld:
			var w: Variant = werte.get(k)
			if w == null and m is ShaderMaterial:
				w = m.get_shader_parameter(k)
			if w == null:
				w = _vorgaben[k]
			if w is Vector3:
				z.append_array(PackedFloat32Array([w.x, w.y, w.z]))
				n += 3
			elif w is Vector2:
				z.append_array(PackedFloat32Array([w.x, w.y]))
				n += 2
			else:
				z.append(float(w))
				n += 1
		while n < 4:
			z.append(0.0)
			n += 1
	return z


static func _bauen() -> Dictionary:
	## Steinshader mit Werten aus der Tabelle statt aus uniform, einmal je Programmlauf. Leer, wenn landmark_stone.gdshader Werte bekommen hat, die FELDER nicht kennt
	_schloss.lock()
	if not _versucht:
		_versucht = true
		var code: String = (load(STEIN) as Shader).code
		var holen := "\n\tivec2 zl = ivec2(0, int(zeile + 0.5));\n"
		var bekannt := {"glatt": true}
		_vorgaben = {"glatt": 0.0}
		var muster := RegEx.create_from_string("(?m)^uniform (bool|float|vec2|vec3) (\\w+)[^=;]*= ([^;]+);.*$")
		var typ := {}
		for t in muster.search_all(code):
			var k := t.get_string(2)
			bekannt[k] = true
			if FEST.has(k):
				code = code.replace(t.get_string(), "const %s %s = %s;" % [t.get_string(1), k, FEST[k]])
				continue
			typ[k] = t.get_string(1)
			var zahlen := t.get_string(3).trim_prefix("vec2(").trim_prefix("vec3(").trim_suffix(")").split_floats(",")
			match t.get_string(1):
				"float": _vorgaben[k] = zahlen[0]
				"vec2": _vorgaben[k] = Vector2(zahlen[0], zahlen[zahlen.size() - 1])
				"vec3": _vorgaben[k] = Vector3(zahlen[0], zahlen[zahlen.size() / 2], zahlen[zahlen.size() - 1])
			code = code.replace(t.get_string() + "\n", "")
		for i in FELDER.size():
			holen += "\tvec4 w%d = texelFetch(tabelle, zl + ivec2(%d, 0), 0);\n" % [i, i]
			var ab := 0
			for k: String in FELDER[i]:
				var n: int = {"float": 1, "vec2": 2, "vec3": 3}[typ.get(k, "float")]
				if k != "glatt":
					holen += "\t%s %s = w%d.%s;\n" % [typ.get(k, "float"), k, i, "xyzw".substr(ab, n)]
				typ.erase(k)
				ab += n
		var kopf := "void fragment() {"
		var ecken := "void vertex() {"
		if not typ.is_empty() or code.count(kopf) != 1 or code.count(ecken) != 1 or code.count("cull_disabled") != 1:
			push_warning("Sammelnetz: landmark_stone.gdshader hat sich geändert (%s), die Häuser behalten ihre Flächen" % [typ.keys()])
		else:
			# Schlichte Farbflächen rechnen wie StandardMaterial3D, alles andere wie der Steinshader
			holen += "\tif (w10.z > 0.5) {\n\t\tALBEDO = c_mittel;\n\t\tROUGHNESS = rau;\n\t\tMETALLIC = metall;\n\t\tSPECULAR = 0.5;\n\t} else {"
			var kopfteil := "uniform sampler2D tabelle : filter_nearest, repeat_disable;\ninstance uniform int block = 0;\nvarying flat float zeile;\n\n"
			code = code.replace(ecken, kopfteil + ecken + "\n\tzeile = floor(CUSTOM0.r * 255.0 + 0.5) + float(block);")
			code = code.replace(kopf, kopf + holen).strip_edges() + "\n}\n"
			for g: String in ["Sammel", "Stein"]:
				_shader[g] = WERKSTOFF_VORRAT.eigener(code.replace("cull_disabled", "cull_back") if g == "Sammel" else code)
	_schloss.unlock()
	return _shader
