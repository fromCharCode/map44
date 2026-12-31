// Himmel für die Spiegelung in Autoglas und Klarlack. Mit SDFGI kommt die Spiegelung durchsichtiger Flächen nur aus groben Sonden:
// Wolken fehlen darin ganz, Scheiben wirken wie graue Folie. Hier wird der Himmel selbst abgefragt, ohne Wolken aus einer kleinen
// Tafel, die Wolken aus der Karte des Himmels (cloud_map.gd). Ob er in der gespiegelten Richtung frei ist, steht in sky_view.
// Alle drei Texturen setzt scripts/car_sky.gd.
global uniform vec4 cloud_state;
global uniform vec4 cloud_drift;
uniform sampler2DArray cloud_map : filter_linear, repeat_disable;
uniform sampler2D sky_dome : filter_linear, repeat_enable, hint_default_black;     // x Himmelsrichtung, y Wurzel aus dem Sinus der Höhe
// Je Himmelsrichtung eine Spalte. Zeile 0: r Sinus der Höhe, ab der der Himmel frei ist, g Sinus der Höhe, ab der die Hauswand
// in der Sonne liegt, b Licht auf der Fahrbahn neben dem Wagen. Zeile 1: Licht auf der besonnten Wand, Zeile 2: Licht auf der Wand im Schatten
uniform sampler2D sky_view : filter_linear, repeat_enable, hint_default_white;
uniform float town = 1.0;                                                         // Anteil der gerechneten Häuser

const vec3 CS_HOUSE = vec3(0.32, 0.285, 0.235);                                   // Putz und Sandstein, Fenster eingerechnet
const vec3 CS_ROAD = vec3(0.082, 0.081, 0.077);                                   // Asphalt, Mittel der Beläge a und b in terrain.gdshader

vec4 cs_cloud(vec3 dir, vec2 drift, float layer) {
	// wie cloud_at() in sky.gdshader: Schnitt mit der Kugelschale in 1,65 km Höhe, vom Boden aus gerechnet
	float m = 6371.12 * dir.y;
	float d = 19497.0 / (m + sqrt(m * m + 19497.0));
	vec3 p = vec3(dir.x * d + drift.x, dir.y * d, dir.z * d + drift.y);
	p.xz /= abs(p.x) + abs(p.y) + abs(p.z);
	return textureLod(cloud_map, vec3(vec2(p.x + p.z, p.x - p.z) * 0.5 + 0.5, layer), 0.0);
}

float cs_azimuth(vec3 dir) {
	return atan(dir.x, dir.z) / TAU + 0.03125;                          // 16 Richtungen, Werte in der Mitte der Bildpunkte
}

// Häuserzeile, wo sie den Himmel verdeckt: rgb Leuchtdichte, a Deckung. Godots scharfe Spiegelung liest an dieser Stelle die
// groben SDFGI-Würfel, Fassaden erscheinen darin fast schwarz und Türen und Scheiben wirken wie ausgestanzt.
// Der Rand bleibt etwas unter der Dachkante, damit nichts über den wirklich gespiegelten Himmel läuft.
vec4 car_town(vec3 dir) {
	float az = cs_azimuth(dir);
	vec2 v = textureLod(sky_view, vec2(az, 1.0 / 6.0), 0.0).rg;
	float a = (1.0 - smoothstep(v.r - 0.10, v.r - 0.02, dir.y)) * smoothstep(-0.06, -0.01, dir.y);
	a *= town * (1.0 - smoothstep(1.0, 1.3, v.r));                      // über 1: Brücke, Tunnel oder abgeschaltet
	if (a < 0.004) {
		return vec4(0.0);
	}
	vec3 lit = textureLod(sky_view, vec2(az, 0.5), 0.0).rgb;
	vec3 shade = textureLod(sky_view, vec2(az, 5.0 / 6.0), 0.0).rgb;
	return vec4(CS_HOUSE * mix(shade, lit, smoothstep(v.g - 0.05, v.g + 0.05, dir.y)), a);
}

// Umgebung in Richtung dir (Weltkoordinaten): Himmel mit Wolken, wo er frei ist, darunter die Häuserzeile. rgb Leuchtdichte,
// a Deckung (0 unter dem Horizont oder überall verdeckt)
vec4 car_sky(vec3 dir) {
	float az = cs_azimuth(dir);
	float free = textureLod(sky_view, vec2(az, 1.0 / 6.0), 0.0).r;
	float open = smoothstep(free - 0.06, free + 0.06, dir.y) * smoothstep(0.0, 0.05, dir.y);
	vec4 house = car_town(dir);
	if (open < 0.004) {
		return house;
	}
	vec3 col = textureLod(sky_dome, vec2(az, (sqrt(dir.y) * 4.0 + 0.5) / 5.0), 0.0).rgb;
	if (cloud_state.w > 0.5) {
		vec3 cd = normalize(vec3(dir.x, max(dir.y, 0.022), dir.z));
		vec4 cl = mix(cs_cloud(cd, cloud_drift.xy, cloud_state.x), cs_cloud(cd, cloud_drift.zw, cloud_state.y), cloud_state.z);
		col = col * cl.a + cl.rgb;
	}
	return vec4((col * open + house.rgb * house.a) / (open + house.a), min(open + house.a, 1.0));
}

// Umgebung für rauere Teile in Radhöhe: unter dem Horizont die Fahrbahn, darüber Häuser und Himmel, beides mit breitem Übergang.
// Felgen spiegeln von oben gesehen fast nur Straße; Godots Spiegelung mischt dort die hellen SDFGI-Würfel der Umgebung hinein.
// a = 0: Himmelsrichtungen sind nicht abgetastet (ohne SDFGI, unter Brücken), dann gilt Godots Umgebung.
vec4 car_low(vec3 dir) {
	vec3 v = textureLod(sky_view, vec2(cs_azimuth(dir), 1.0 / 6.0), 0.0).rgb;
	float on = 1.0 - smoothstep(0.994, 1.0, v.r);
	if (on < 0.004) {
		return vec4(0.0);
	}
	vec3 above = car_sky(normalize(vec3(dir.x, max(dir.y, 0.0) * 0.9 + 0.08, dir.z))).rgb;
	return vec4(mix(above, CS_ROAD * v.b, smoothstep(0.14, -0.20, dir.y)), on);
}

// Umgebungslicht samt Spiegelung für Felgen und Bremsscheiben, dir = Spiegelrichtung in der Welt. a = Anteil, um den Godots
// Umgebungslicht dafür zurückgenommen werden muss
vec4 car_rim(vec3 dir, vec3 col, float cs_metal, float cs_rough, float ndv) {
	vec4 low = car_low(dir);
	vec3 f0 = mix(vec3(0.04), col, cs_metal);
	vec3 f = f0 + (max(vec3(1.0 - cs_rough), f0) - f0) * pow(max(1.0 - ndv, 0.0), 5.0);
	return vec4(low.rgb * (f + col * (1.0 - cs_metal) * 0.5) * low.a, low.a);
}
