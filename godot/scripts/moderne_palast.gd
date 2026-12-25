extends RefCounted
## Vorplatz des Kulturpalasts (tools/blender/moderne/kp_platz.py): Lage, Werkstoffe, Gelände und Möbel der Karte.
## Achsen des Hauses: s nach Osten, v nach Süden, gemessen von der Hausmitte. Höhen sind Spielhöhen

const DATEI := "kp_platz.glb"
const MITTE := Vector2(571.2, -45.75)
const GRAD := -12.47
const BAUTEN := [
	{"file": DATEI, "x": 561.051, "y": 0.0, "z": 0.141, "yaw": GRAD, "name": "KulturpalastPlatz", "gruppe": "KulturpalastPlatz", "gids": [], "gegen": [Vector4.ZERO, Vector4.ZERO], "fern": {}},
]
const FLAECHEN := {}
const EINFACH := {
	"KpFuge": [Color(0.045, 0.043, 0.036), 0.95, 0.0],
	"KpDuese": [Color(0.022, 0.022, 0.022), 0.55, 0.0],
	"KpSchild": [Color(0.230, 0.022, 0.016), 0.45, 0.0],
}
# Granitplatten von 1,035 m, Farben aus Fotos bei Sonne und bei bedecktem Himmel (moderne_halle.gdshader)
const HALLE := {
	"KpRot": [Color(0.300, 0.207, 0.164), 0.78, 0.0, 0.30, 1, {"platte": Vector2(1.035, 1.035), "fuge": 0.007, "wechsel": 0.10, "versatz": 0.0, "fugenton": -0.70, "granit": 0.35, "pfuetzen": 1.0}],
	"KpGrau": [Color(0.292, 0.294, 0.268), 0.76, 0.0, 0.28, 1, {"platte": Vector2(1.035, 1.035), "fuge": 0.007, "wechsel": 0.08, "versatz": 0.0, "fugenton": -0.70, "granit": 0.80, "pfuetzen": 1.0}],
	"KpRand": [Color(0.200, 0.208, 0.194), 0.80, 0.0, 0.28, 1, {"platte": Vector2(0.345, 0.5175), "fuge": 0.006, "wechsel": 0.12, "versatz": 0.0, "fugenton": -0.65, "granit": 0.30, "pfuetzen": 1.0}],
	"KpBand": [Color(0.214, 0.212, 0.202), 0.80, 0.0, 0.30, 1, {"platte": Vector2(1.035, 1.035), "fuge": 0.007, "wechsel": 0.10, "versatz": 0.0, "fugenton": -0.65, "granit": 0.30, "pfuetzen": 1.0}],
	"KpHell": [Color(0.318, 0.310, 0.280), 0.82, 0.0, 0.40, 1, {"platte": Vector2(1.035, 1.035), "fuge": 0.007, "wechsel": 0.13, "versatz": 0.0, "fugenton": -0.60, "granit": 0.45, "pfuetzen": 1.0}],
	"KpGranit": [Color(0.330, 0.322, 0.296), 0.72, 0.0, 0.45, 0, {"granit": 1.0, "ao_frei": 1.0}],
	"KpGranitNass": [Color(0.215, 0.190, 0.140), 0.34, 0.0, 0.60, 0, {"granit": 0.6, "ao_frei": 1.0}],
	"KpRost": [Color(0.050, 0.045, 0.040), 0.60, 0.3, 0.30, 6, {}],
	"KpDeckel": [Color(0.075, 0.062, 0.050), 0.55, 0.4, 0.40, 1, {"platte": Vector2(0.055, 0.055), "fuge": 0.016, "wechsel": 0.05, "versatz": 0.5, "fugenton": -0.60}],
	"KpHolz": [Color(0.410, 0.228, 0.112), 0.58, 0.0, 0.18, 8, {"farbe2": Vector3(0.290, 0.140, 0.062)}],
	"KpStahl": [Color(0.200, 0.202, 0.204), 0.45, 0.5, 0.15, 0, {}],
}
const DURCHSICHTIG := ["KpStrahl"]

# Belag: Ränder und Gefälle. Gleichlautend in kp_platz.py
const S0 := -50.348
const S1 := 50.048
const V0 := 33.04
const V1 := 61.0
const PROFIL: Array[Vector2] = [Vector2(33.0, 0.700), Vector2(36.0, 0.695), Vector2(40.0, 0.655), Vector2(45.75, 0.560), Vector2(52.0, 0.630), Vector2(57.0, 0.645), Vector2(61.0, 0.595)]
const TIEFER := 0.035               # Gelände unter dem Belag; mehr sähe man an den Füßen der Passanten, die auf dem Gelände gehen


static func haus(x: float, z: float) -> Vector2:
	return (Vector2(x, z) - MITTE).rotated(deg_to_rad(GRAD))


static func welt(s: float, v: float) -> Vector2:
	return MITTE + Vector2(s, v).rotated(-deg_to_rad(GRAD))


static func bereich() -> Rect2:
	return Rect2(welt(S0 - 5.0, V0 - 2.0), Vector2.ZERO).expand(welt(S1 + 5.0, V0 - 2.0)).expand(welt(S0 - 5.0, V1 + 3.0)).expand(welt(S1 + 5.0, V1 + 3.0))


static func platz(v: float) -> float:
	var y := PROFIL[0].y
	for i in PROFIL.size() - 1:
		if v >= PROFIL[i].x:
			y = lerpf(PROFIL[i].y, PROFIL[i + 1].y, clampf((v - PROFIL[i].x) / (PROFIL[i + 1].x - PROFIL[i].x), 0.0, 1.0))
	return y


static func boden(s: float, v: float, alt: float) -> float:
	var seite := maxf(maxf(S0 - s, s - S1), 0.0)
	if v > V1:
		# Vor dem Bordstein liegt die Straße 12 cm tiefer, sonst stünde das Pflaster der Karte bis zur Krone des Steins an
		var y := minf(alt, platz(V1) - 0.12)
		return lerpf(y, alt, maxf(smoothstep(V1 + 1.2, V1 + 2.6, v), smoothstep(0.0, 4.0, seite)))
	var weg := Vector2(seite, maxf(V0 - v, 0.0) * 2.5).length()
	return lerpf(platz(v) - TIEFER, alt, smoothstep(0.0, 4.5, weg))


static func ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	var bb := bereich()
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var q := haus(ox + x, oz + z)
			if q.x > S0 - 5.0 and q.x < S1 + 5.0 and q.y > V0 - 2.0 and q.y < V1 + 3.0:
				h[z * w + x] = boden(q.x, q.y, h[z * w + x])
	return h


static func karte(city: Dictionary) -> void:
	## Die beiden Bänke der Karte bringt das Modell mit. Cafétische stehen auf dem Belag und nicht auf der alten Geländehöhe
	var drauf := func(x: float, z: float) -> bool:
		var q := haus(x, z)
		return q.x > S0 and q.x < S1 and q.y > V0 and q.y < V1
	city["props"] = (city.get("props", []) as Array).filter(func(p) -> bool: return not (String(p[3]) == "bench" and drauf.call(p[0], p[1])))
	# Der Bordstein kommt aus dem Modell, die Fahrbahn reicht bis unter seine Kante. An beiden Enden läuft sie auf den Bord der Karte
	# aus, der weiter draußen liegt (v 61,5 im Westen, 62,4 im Osten). Beide Schlüssel liest terrain.gd beim Straßenbau
	var ring := func(l: Array) -> PackedVector2Array:
		var r := PackedVector2Array()
		for q: Vector2 in l:
			r.append(welt(q.x, q.y))
		return r
	city.get_or_add("_ohne_bord", []).append(ring.call([Vector2(S0, V1 - 4.0), Vector2(S1, V1 - 4.0), Vector2(S1, V1 + 3.0), Vector2(S0, V1 + 3.0)]))
	city.get_or_add("_fahrbahn", []).append(ring.call([Vector2(-59.0, 61.5), Vector2(-56.0, V1), Vector2(-50.0, V1), Vector2(-49.0, V1 - 0.5),
			Vector2(49.0, V1 - 0.5), Vector2(50.0, V1), Vector2(54.4, V1), Vector2(54.6, 62.5), Vector2(52.0, 63.0), Vector2(-59.0, 63.0)]))
	var life: Dictionary = city.get("life", {})
	if life.has("furniture"):                            # die Karte führt jede Bank zweimal, in props und hier
		life["furniture"] = (life["furniture"] as Array).filter(func(f) -> bool: return not (String(f[0]) == "bench" and drauf.call(f[1], f[2])))
	for f: Array in life.get("furniture", []):
		if f.size() > 4 and drauf.call(f[1], f[2]):
			f[4] = platz(haus(f[1], f[2]).y)


static func werkstoffe(mats: Dictionary, noise: Texture2D) -> void:
	for paar: Array in [["KpWasser", "moderne_becken"], ["KpStrahl", "moderne_strahl"]]:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % paar[1])
		m.set_shader_parameter("noise_tex", noise)
		mats[paar[0]] = m
