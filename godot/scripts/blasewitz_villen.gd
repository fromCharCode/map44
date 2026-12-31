extends RefCounted
## Gemeinsamer Einbau der Blasewitzer Häuser. Jeder Teil (blasewitz_ufer.gd, blasewitz_platz.gd, blasewitz_ost.gd) ruft vor() mit seinem Modellverzeichnis:
##
##   const VILLEN := preload("res://scripts/blasewitz_villen.gd")
##   static func vor(tile: Tile, noise: Texture2D) -> void:
##       VILLEN.vor(tile, noise, "res://assets/models/blasewitz/ufer/")
##
## Das Verzeichnis enthält modelle.json {Kachel: [{datei, ort, weg}]}, aussehen.json {gid: Vorgaben} und die GLB, alles geschrieben von tools/blasewitz/villa.py.
## Fehlt ein Modell oder ist es nicht importiert, bleibt das Haus der Karte stehen.

const NORD := preload("res://scripts/loebtau_nord.gd")
const SAMMEL := preload("res://scripts/haus_sammel.gd")
static var enabled := not OS.has_environment("MAP44_OHNE_BLASEWITZ")      # aus nur für Vergleichsbilder

# Töne je Haus stehen im Namen des Werkstoffs: Putz#cbb58c, Klinker#8a4030, Stein#b5a583, Dach#7c4a38, Glatt#3b2a20 (sRGB, am Foto abgelesen). Vorlage ist jeweils der
# vorhandene Werkstoff, nur die Farbe wird ersetzt.
const VORLAGE := {"Putz": "Putz", "Klinker": "Klinkerrot", "Stein": "Sandstein", "Sockel": "Sockelstein", "Altstein": "Sandstein", "Dach": "Ziegeldach", "Schiefer": "Schiefer", "Schieferschuppen": "Schieferschuppen", "Blech": "Blech", "Quader": "Quaderstein", "Pflaster": "Quaderstein",
	"Glatt": "", "Holzbraun": ""}      # leer: glatter Anstrich ohne Vorlage
# Farben kommen im Tageslicht des Spiels satter an als auf den Fotos. Je Stoff: Abzug der Sättigung, ab welcher Sättigung er voll gilt (blasse Töne stimmen), Helligkeit
const DAEMPFUNG := {"Putz": [0.30, 0.45, 1.0], "Klinker": [0.30, 0.40, 0.90], "Stein": [0.20, 0.40, 1.0], "Sockel": [0.40, 0.20, 0.78], "Altstein": [0.40, 0.20, 0.80], "Dach": [0.20, 0.30, 0.92], "Schiefer": [0.0, 1.0, 1.0]}
const WARM := 10.0
# Alterung: Altersflecken, Ablauffahnen, Streuung der Ziegel, jung zieht vom Alter ab
const ALTER := {
	"Putz": {"wolken": 0.85, "fahnen": 0.22, "jung": 0.13, "korn": 0.5}, "Klinker": {"streu": 0.10, "fahnen": 0.16, "wolken": 0.8, "jung": 0.16},
	"Stein": {"fahnen": 0.24}, "Sockel": {"wolken": 1.0, "fahnen": 0.3, "jung": 0.08}, "Altstein": {"wolken": 1.0, "fahnen": 0.35, "jung": 0.06},
	"Dach": {"ton": 0.38, "streu": 0.16, "wolken": 1.0, "jung": 0.12},
	"Schiefer": {}, "Schieferschuppen": {}, "Blech": {},
	"Quader": {"quader": Vector2(0.56, 0.26), "fuge": 0.009, "bosse": 0.012, "ton": 0.26, "wolken": 1.0, "fahnen": 0.3},      # Gartenmauern
	"Pflaster": {"quader": Vector2(0.17, 0.15), "fuge": 0.014, "bosse": 0.010, "ton": 0.28, "wolken": 0.6, "fahnen": 0.0},      # Granitkleinpflaster
}
# Gepflegter Putz: Anteil von Flecken und Ablauffahnen aus ALTER, der bleibt; auf Rosa- und Gelbtönen fallen sie stärker auf
const PFLEGE := 0.67
const PFLEGE_BUNT := 0.5
# Glatte Werkstoffe: [Farbe linear, Rauheit, Metall]
const GLATT := {
	"Kupferpatina": [Color(0.235, 0.330, 0.285), 0.6, 0.2],
}


static func vor(tile: Tile, noise: Texture2D, dir: String) -> void:
	if not enabled:
		return
	var liste := modelle(dir, tile.key)
	var bereit := {}
	# Im Spiel alle zugleich anfordern: nacheinander kostet das Laden ein Vielfaches. Nur ohne Grafik (--headless, Prüfläufe) lädt vor() nacheinander,
	# weil der Ersatz-Renderer dort beim gleichzeitigen Anlegen der Netze vereinzelt abstürzt. Prüfläufe sagen also nichts über das gleichzeitige Laden aus.
	var einzeln := DisplayServer.get_name() == "headless"
	for e: Dictionary in liste:
		var pfad := _quelle(dir + e["datei"] + ".glb")
		if ResourceLoader.exists(pfad) and (einzeln or ResourceLoader.load_threaded_request(pfad, "PackedScene") == OK):
			bereit[pfad] = true
		pfad = dir + e["datei"] + SAMMEL.ENDUNG
		if SAMMEL.enabled and ResourceLoader.exists(pfad) and (einzeln or ResourceLoader.load_threaded_request(pfad) == OK):
			bereit[pfad] = true
	var weg := {}
	var paare: Array = []                    # [gesetztes Haus, Sammelnetze oder null]
	for e: Dictionary in liste:
		var pfad: String = dir + e["datei"] + ".glb"
		if einzeln and World.quitting:
			break
		var szene: PackedScene = null
		var quelle := _quelle(pfad)
		if bereit.has(quelle):
			szene = (load(quelle) if einzeln else ResourceLoader.load_threaded_get(quelle)) as PackedScene
		var neben := pfad.trim_suffix(".glb") + SAMMEL.ENDUNG
		var sammel: Resource = null
		if bereit.has(neben):
			sammel = load(neben) if einzeln else ResourceLoader.load_threaded_get(neben)
		if World.quitting:                   # die übrigen Anforderungen trotzdem abholen
			continue
		if szene == null:
			push_warning("Blasewitz: %s fehlt, das Haus der Karte bleibt stehen" % e["datei"])
			continue
		var root := szene.instantiate()
		if not SAMMEL.vorbereiten(sammel, root, pfad):
			sammel = null
		var modul := setzen(e, root, noise)
		if sammel != null:
			SAMMEL.kollision(sammel, modul)
		paare.append([modul, sammel])
		tile._mods.append(modul)
		root.free()
		for g: String in e["weg"]:
			weg[g] = true
	if World.quitting:
		return
	SAMMEL.ersetzen(paare)
	if not weg.is_empty():
		tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not weg.has(String(b.get("gid", ""))))
	aussehen(tile.city, dir)


static func _quelle(glb: String) -> String:
	return Geruest.haus(glb) if SAMMEL.enabled else glb


static func modelle(dir: String, key: String) -> Array:
	var d = JSON.parse_string(FileAccess.get_file_as_string(dir + "modelle.json")) if FileAccess.file_exists(dir + "modelle.json") else null
	return (d as Dictionary).get(key, []) if d is Dictionary else []


static func setzen(e: Dictionary, root: Node, noise: Texture2D) -> StadtteilBauten:
	NORD.werkstoffe(noise)
	var namen := {}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mesh := (n as MeshInstance3D).mesh
		for i in mesh.get_surface_count():
			if mesh.surface_get_material(i) != null:
				namen[String(mesh.surface_get_material(i).resource_name)] = true
	werkstoffe(namen.keys())
	var modul := NORD.setzen(e, root, noise)
	_entlasten(modul)
	return modul


static func _entlasten(modul: StadtteilBauten) -> void:
	## Grafikspeicher: Die Netze halten sonst die Werkstoffe aus der GLB fest, die nie zu sehen sind (rund 0,35 MB je Haus). Sie bekommen dieselben wie die
	## Instanz, der Name bleibt lesbar, falls das Netz noch einmal gesetzt wird. Das eigene Netz für Tiefe und Schatten lohnt in der Nahstufe nicht: Es
	## kostet noch einmal so viel, und näher als 110 m stehen nur wenige Häuser zugleich
	StadtteilBauten._schloss.lock()
	for mi in modul.get_children():
		if not mi is MeshInstance3D or mi.mesh is Netzplatz:
			continue
		var netz := mi.mesh as ArrayMesh
		for i in netz.get_surface_count():
			var m: Material = mi.get_surface_override_material(i)
			var alt := netz.surface_get_material(i)       # festhalten: surface_set_material gibt den alten frei, bevor der Renderer den neuen kennt
			if m == null or alt == m:
				continue
			var nm := alt.resource_name
			if m.resource_name == "":
				m.resource_name = nm
			if m.resource_name == nm:
				netz.surface_set_material(i, m)
		if String(mi.name).ends_with("_nah"):
			netz.shadow_mesh = null
	StadtteilBauten._schloss.unlock()


static func werkstoffe(namen: Array) -> void:
	## Wird im Kachelfaden gerufen, nie im Hauptfaden
	var mats := StadtteilBauten._mats
	StadtteilBauten._schloss.lock()
	for nm: String in namen:
		if mats.has(nm):
			continue
		if GLATT.has(nm):
			mats[nm] = _glatt(GLATT[nm][0], GLATT[nm][1], GLATT[nm][2])
			continue
		var t := nm.split("#")
		if t.size() != 2 or not VORLAGE.has(t[0]):
			continue
		var c := _ton(t[0], t[1])
		if VORLAGE[t[0]] == "":
			mats[nm] = _glatt(c, 0.5, 0.0)
			continue
		var m := _wie(VORLAGE[t[0]])
		var v := Vector3(c.r, c.g, c.b)
		m.set_shader_parameter("c_hell", _hoechstens(v * 1.16, 0.7))
		m.set_shader_parameter("c_mittel", _hoechstens(v, 0.66))
		m.set_shader_parameter("c_dunkel", v * 0.52)
		for k: String in ALTER[t[0]]:
			m.set_shader_parameter(k, ALTER[t[0]][k])
		if t[0] == "Putz":
			var f := _pflege(t[1])
			for k: String in ["wolken", "fahnen"]:
				m.set_shader_parameter(k, float(ALTER["Putz"][k]) * f)
		mats[nm] = m
	StadtteilBauten._schloss.unlock()


static func _wie(vorlage: String) -> ShaderMaterial:
	## Neuer Werkstoff mit den Werten der Vorlage. Kein duplicate(): Das fragt den Shader ab und wartet im Kachelfaden je Kopie auf rund 26 Bilder des Hauptfadens
	var alt: ShaderMaterial = StadtteilBauten._mats[vorlage]
	var m := ShaderMaterial.new()
	m.shader = alt.shader
	for k: String in ["noise_tex", "fleck_tex", "korn_tex"]:
		m.set_shader_parameter(k, alt.get_shader_parameter(k))
	var werte: Dictionary = StadtteilBauten.STEIN[vorlage][3]
	for k: String in werte:
		m.set_shader_parameter(k, werte[k])
	return m


static func _ton(stoff: String, ton: String) -> Color:
	## Am Foto abgelesener Farbton (sRGB) für das Spiellicht gedämpft, linear. Die Leuchtdichte bleibt bis auf den Faktor aus DAEMPFUNG erhalten
	var c := Color.html(ton)
	if not DAEMPFUNG.has(stoff):
		return c.srgb_to_linear()
	var d: Array = DAEMPFUNG[stoff]
	var hell := c.srgb_to_linear().get_luminance()
	c = Color.from_hsv(_warm(c) if stoff == "Putz" else c.h, c.s * (1.0 - d[0] * smoothstep(0.12, d[1], c.s)), c.v).srgb_to_linear()
	return c * (d[2] * hell / maxf(c.get_luminance(), 0.001))


static func _hoechstens(v: Vector3, grenze: float) -> Vector3:
	## Helligkeit begrenzen, Farbton behalten: Je Kanal gekappt wurden Mint, Pfirsich und Creme zu Weiß
	return v * minf(1.0, grenze / maxf(maxf(v.x, maxf(v.y, v.z)), 0.001))


static func _warm(c: Color) -> float:
	## Creme und Blassgelb kippen unter dem blauen Himmelslicht ins Grünliche: Farbwinkel um bis zu WARM Grad Richtung Orange, weich auslaufend. Goldgelb bleibt, wie es ist
	var w := c.h * 360.0
	if w > 100.0 and w < 190.0:            # Mint kippt aus demselben Grund ins Türkise
		return (w - 16.0 * smoothstep(100.0, 130.0, w) * (1.0 - smoothstep(170.0, 190.0, w))) / 360.0
	return (w - WARM * smoothstep(36.0, 46.0, w) * (1.0 - smoothstep(66.0, 80.0, w)) * (1.0 - smoothstep(0.46, 0.62, c.s))) / 360.0


static func _pflege(ton: String) -> float:
	## Rosa bis Gelb: Farbwinkel von 330 über 0 bis 65 Grad, ab merklicher Sättigung. Weiß, Creme und Grau behalten den allgemeinen Anteil
	var c := Color.html(ton)
	var bunt := c.h <= 65.0 / 360.0 or c.h >= 330.0 / 360.0
	return lerpf(PFLEGE, PFLEGE_BUNT, smoothstep(0.10, 0.22, c.s)) if bunt else PFLEGE


static func _glatt(c: Color, rau: float, metall: float) -> StandardMaterial3D:
	var s := StandardMaterial3D.new()
	s.albedo_color = c.linear_to_srgb()
	s.roughness = rau
	s.metallic = metall
	return s


static func aussehen(city: Dictionary, dir: String) -> void:
	## Nach Fotos beschriebene Häuser ohne eigenes Modell: Vorgaben für den Fassadenbau (Schlüssel siehe FacadeVorgaben), je gid
	var looks = JSON.parse_string(FileAccess.get_file_as_string(dir + "aussehen.json")) if FileAccess.file_exists(dir + "aussehen.json") else null
	if not looks is Dictionary or (looks as Dictionary).is_empty():
		return
	for b: Dictionary in city["buildings"]:
		var lk: Dictionary = (looks as Dictionary).get(String(b.get("gid", "")), {})
		if lk.is_empty():
			continue
		lk = lk.duplicate()
		if lk.has("wall"):                    # gedämpft in die Vorgabe selbst: BuildingFix liest look["wall"] vor b["wall"]
			lk["wall"] = _ton("Klinker" if int(lk.get("style", 0)) == 6 else "Putz", String(lk["wall"])).linear_to_srgb().to_html(false)
		if not lk.has("sauber"):              # die Fotos zeigen fast nur sanierte Häuser: keine ausgeloste starke Alterung
			lk["sauber"] = 1
		b["look"] = lk
		for k: String in ["style", "era", "wall"]:
			if lk.has(k):
				b[k] = "#" + String(lk[k]) if k == "wall" else lk[k]
