class_name Trachenberge
extends RefCounted
## Trachenberge und Rehefelder Straße: eigene Modelle (Rehefelder Straße 23 und 30, Döbelner Straße 76, Hubertusstraße 32/34, Verwaltungsbau des
## Straßenbahnhofs, Turm von St. Josef) und Vorgaben
## für den Fassadenbau je Haus. Modelle: tools/trachenberge/haeuser.py, Verzeichnis modelle.json {Kachel: [{datei, ort, weg}]}, ein leeres weg ergänzt
## die Karte nur. Vorgaben: tools/trachenberge/aussehen.py, aussehen.json {gid: look}, Schlüssel siehe FacadeVorgaben.
## Netzstufen, Werkstoffe und Kollision wie in Löbtau (loebtau_nord.gd, StadtteilBauten). Läuft im Faden der Kachel.

const NORD := preload("res://scripts/loebtau_nord.gd")
const DIR := "res://assets/models/trachenberge/"
const KACHELN := ["408_5658", "408_5660", "410_5658", "410_5660"]
# Werkstoffe, die weder StadtteilBauten noch Löbtau führen: Vorlage, Farben linear [hell, mittel, dunkel], abweichende Parameter
const STEIN := {
	"KlinkerSchwarz": ["Klinkerrot", [[0.085, 0.076, 0.076], [0.060, 0.054, 0.055], [0.030, 0.028, 0.029]], {"ton": 0.22}],
	"KlinkerSand": ["KlinkerHonig", [[0.440, 0.305, 0.175], [0.360, 0.245, 0.135], [0.190, 0.130, 0.075]], {}],
	"SchieferHell": ["Schieferschuppen", [[0.205, 0.198, 0.185], [0.155, 0.150, 0.140], [0.080, 0.077, 0.072]], {}],
	"Wegplatten": ["Stufe", [[0.200, 0.190, 0.175], [0.155, 0.147, 0.135], [0.085, 0.081, 0.075]], {}],
	"PutzJosef": ["Putz", [[0.570, 0.455, 0.290], [0.480, 0.380, 0.240], [0.265, 0.210, 0.138]], {"wolken": 0.5, "fahnen": 0.12}],
}
const EIGENER_ZAUN := ["DESNATPU1000Eay1"]       # Döbelner Straße 76: Das Modell bringt den hellen Stabzaun nach Foto mit
const KORB := [Vector2(-679.43, -3188.39), Vector2(0.97, -8.9)]      # Papierkorb der Karte genau vor der Haustür von Nr. 23: Ort, Versatz entlang des Gehwegs bis zur Hausgrenze
static var enabled := not OS.has_environment("MAP44_OHNE_TRACHENBERGE")      # aus nur für Vergleichsbilder


static func vor(tile: Tile, noise: Texture2D) -> void:
	if not enabled or not tile.key in KACHELN:
		return
	for e: Dictionary in _lesen("modelle.json").get(tile.key, []):
		if World.quitting:
			return
		var pfad: String = DIR + e["datei"] + ".glb"
		var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
		if szene == null:
			push_warning("Trachenberge: %s fehlt, das Haus der Karte bleibt stehen" % e["datei"])
			continue
		NORD.werkstoffe(noise)
		_werkstoffe()
		var root := szene.instantiate()
		tile._mods.append(NORD.setzen(e, root, noise))
		root.free()
		NORD.ersetzen(tile.city, e)
	_korb(tile.city)
	var looks := _lesen("aussehen.json")
	for b: Dictionary in tile.city["buildings"]:
		var lk: Dictionary = looks.get(String(b.get("gid", "")), {})
		if lk.is_empty():
			continue
		b["look"] = lk
		for k: String in ["style", "era", "wall"]:
			if lk.has(k):
				b[k] = "#" + String(lk[k]) if k == "wall" else lk[k]


## Vorgartenzüge ohne die Häuser, deren Modell den Zaun schon enthält (Aufruf in vorgarten.gd)
static func zuege(alle: Array) -> Array:
	return alle.filter(func(z: Array) -> bool: return not String(z[0]) in EIGENER_ZAUN) if enabled else alle


static func _korb(city: Dictionary) -> void:
	for f: Array in (city.get("life", {}) as Dictionary).get("furniture", []):
		if f[0] == "bin_public" and Vector2(f[1], f[2]).distance_to(KORB[0]) < 0.6:
			f[1] = float(f[1]) + (KORB[1] as Vector2).x
			f[2] = float(f[2]) + (KORB[1] as Vector2).y


static func _lesen(datei: String) -> Dictionary:
	if not FileAccess.file_exists(DIR + datei):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(DIR + datei))
	return d if d is Dictionary else {}


static func _werkstoffe() -> void:
	var mats := StadtteilBauten._mats
	StadtteilBauten._schloss.lock()
	for nm: String in STEIN:
		if mats.has(nm):
			continue
		var m := RenderUtil.kopie(mats[STEIN[nm][0]] as ShaderMaterial)
		for i in 3:
			var c: Array = STEIN[nm][1][i]
			m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(c[0], c[1], c[2]))
		for k: String in STEIN[nm][2]:
			m.set_shader_parameter(k, STEIN[nm][2][k])
		mats[nm] = m
	mats["Fassade"] = FacadeRelief.trim_material()      # Putz und Werkstein wie an den Nachbarhäusern, Farbe und Oberfläche je Eckpunkt
	if not mats.has("FassadeKlinker"):                   # derselbe Shader mit gerechneten Verblendern (tools/trachenberge/klinker_textur.py)
		var kl := RenderUtil.kopie(FacadeRelief.trim_material())
		kl.set_shader_parameter("wall_alb", load(DIR + "klinker_alb.png"))
		kl.set_shader_parameter("wall_nrh", load(DIR + "klinker_nrh.png"))
		mats["FassadeKlinker"] = kl
	StadtteilBauten._schloss.unlock()
