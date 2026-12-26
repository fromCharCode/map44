extends RefCounted
## Schillerplatz und Loschwitzer Straße in Blasewitz samt Angelsteg, Naumannstraße und den Anfängen von Hübler- und Berggartenstraße. Aufgerufen von blasewitz.gd.
##
## Die geschlossenen Zeilen am Platz stammen aus tools/blasewitz/platz/haeuser.py (Ordner platz), die Villen der Loschwitzer Straße aus
## tools/blasewitz/loschwitzer/haeuser.py (Ordner loschwitzer). Gesetzt werden beide von blasewitz_villen.gd. Die übrigen belegten Häuser baut der
## Fassadenbau nach aussehen.json (Schlüssel siehe FacadeVorgaben).

const VILLEN := preload("res://scripts/blasewitz_villen.gd")
const NORD := preload("res://scripts/loebtau_nord.gd")
const ORDNER := ["res://assets/models/blasewitz/platz/", "res://assets/models/blasewitz/loschwitzer/"]
static var enabled := not OS.has_environment("MAP44_OHNE_BLASEWITZ_PLATZ")     # aus nur für Vergleichsbilder

# Töne der Platzhäuser, an den Fotos gemessen und um etwa 18 % entsättigt. Farben linear [hell, mittel, dunkel] und abweichende Parameter des Steinshaders.
# Vorlage: Klinker* nach Klinkerrot, Quader* nach Quaderstein, sonst Sandstein
const STEIN := {
	"KlinkerSchiller": [[0.500, 0.236, 0.112], [0.410, 0.190, 0.088], [0.215, 0.106, 0.056], {"ton": 0.16, "neu": 0.0}],
	"SandsteinGelb": [[0.520, 0.415, 0.255], [0.420, 0.332, 0.200], [0.190, 0.150, 0.098], {}],
	"QuaderGelb": [[0.500, 0.398, 0.245], [0.400, 0.316, 0.192], [0.180, 0.142, 0.094], {}],
	"SandsteinDunkel": [[0.400, 0.330, 0.218], [0.305, 0.250, 0.164], [0.105, 0.087, 0.063], {}],
	"QuaderDunkel": [[0.385, 0.317, 0.210], [0.290, 0.238, 0.157], [0.100, 0.083, 0.061], {}],
	"WerkDunkel": [[0.390, 0.322, 0.213], [0.298, 0.244, 0.160], [0.105, 0.087, 0.063], {"fuge": 0.005, "bosse": 0.0, "quader": Vector2(0.95, 0.36), "ton": 0.10}],
}
# Glatte Werkstoffe: [Farbe linear, Rauheit, Metall]
const GLATT := {
	"Kupfergruen": [Color(0.205, 0.345, 0.275), 0.6, 0.15], "Goldkugel": [Color(0.700, 0.460, 0.120), 0.35, 0.7], "Markise": [Color(0.330, 0.060, 0.110), 0.8, 0.0], "Goldocker": [Color(0.520, 0.330, 0.050), 0.8, 0.0],
	"Fensterpetrol": [Color(0.030, 0.120, 0.150), 0.5, 0.0], "Fenstersalbei": [Color(0.190, 0.240, 0.190), 0.55, 0.0], "Fliesenrot": [Color(0.230, 0.040, 0.028), 0.35, 0.0],
}


static func vor(tile: Tile, noise: Texture2D) -> void:
	if not enabled:
		return
	werkstoffe(noise)
	for dir: String in ORDNER:
		VILLEN.vor(tile, noise, dir)


static func werkstoffe(noise: Texture2D) -> void:
	NORD.werkstoffe(noise)
	var mats := StadtteilBauten._mats
	StadtteilBauten._schloss.lock()
	if not mats.has("BwPlatz"):
		for nm: String in STEIN:
			var vorlage := "Klinkerrot" if nm.begins_with("Klinker") else ("Quaderstein" if nm.begins_with("Quader") else "Sandstein")
			var m := RenderUtil.kopie(mats[vorlage] as ShaderMaterial)
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(STEIN[nm][i][0], STEIN[nm][i][1], STEIN[nm][i][2]))
			for k: String in STEIN[nm][3]:
				m.set_shader_parameter(k, STEIN[nm][3][k])
			mats[nm] = m
		for nm: String in GLATT:
			var s := StandardMaterial3D.new()
			s.albedo_color = (GLATT[nm][0] as Color).linear_to_srgb()
			s.roughness = GLATT[nm][1]
			s.metallic = GLATT[nm][2]
			mats[nm] = s
		mats["BwPlatz"] = mats["Putz"]                # Merker: eigene Töne sind eingetragen
	StadtteilBauten._schloss.unlock()
