shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Fahrgastraum der Straßenbahnen (tools/blender/tram/tram_inner.py), zu sehen durch offene Türen. Alle Teile liegen in
// einem Material: UV.x = Teilnummer, UV.y = Verdeckung. Muster entstehen aus der Lage im Wagen, nicht aus Texturen.
// Die Deckenleuchten brennen immer, ihre Wirkung rechnet der Shader aus Lage und Neigung der Fläche: Echte Lichter je
// Bahn wären zu teuer, und ohne sie wäre der Raum am Tag ein schwarzes Loch.
#include "res://shaders/car_common.gdshaderinc"

global uniform float night;
global uniform float wetness;
uniform vec2 strip = vec2(0.56, 2.58);      // Abstand der Lichtbänder von der Wagenmitte und ihre Höhe (m)
uniform float half_width = 1.08;
uniform float floor_y = 0.35;

const int WALL = 0;
const int FLOOR = 1;
const int FABRIC = 2;
const int SHELL = 3;
const int POLE = 4;
const int EDGE = 5;
const int DARK = 6;
const int BAND = 7;
const int CEIL = 8;
const int RED = 9;
const int SCREEN = 10;
const int MAP = 11;
const int VALID = 12;
const vec3 ALB[13] = { vec3(0.46, 0.46, 0.44), vec3(0.085, 0.088, 0.098), vec3(0.030, 0.042, 0.110), vec3(0.115, 0.120, 0.130), vec3(0.62, 0.36, 0.010),
	vec3(0.66, 0.42, 0.015), vec3(0.018, 0.018, 0.020), vec3(0.80), vec3(0.58, 0.58, 0.56), vec3(0.45, 0.012, 0.010), vec3(0.010, 0.012, 0.016),
	vec3(0.62, 0.62, 0.60), vec3(0.58, 0.33, 0.012) };
// Rauheit, Spiegelanteil
const vec2 RM[13] = { vec2(0.55, 0.5), vec2(0.62, 0.45), vec2(0.95, 0.2), vec2(0.45, 0.5), vec2(0.32, 0.5), vec2(0.60, 0.4), vec2(0.65, 0.4), vec2(0.4, 0.5),
	vec2(0.70, 0.4), vec2(0.35, 0.5), vec2(0.12, 0.5), vec2(0.35, 0.5), vec2(0.40, 0.5) };

varying vec3 mpos;
varying vec3 mnrm;

// Beleuchtungsstärke eines Lichtbands entlang der Wagenachse
float line_light(vec2 p, vec2 n, vec2 l) {
	vec2 d = l - p;
	float r = max(length(d), 0.14);
	return max(dot(n, d / r) * 0.85 + 0.15, 0.0) / r;
}

// Fläche zwischen den Kanten a und b, an beiden Seiten um px weich
float bar(float x, float a, float b, float px) {
	return smoothstep(a - px, a + px, x) * (1.0 - smoothstep(b - px, b + px, x));
}

void vertex() {
	mpos = VERTEX;
	mnrm = NORMAL;
}

void fragment() {
	int part = clamp(int(UV.x), 0, 12);
	float ao = clamp(1.0 - UV.y, 0.0, 1.0);         // glTF zählt v von oben
	float px = length(VERTEX) * 0.0011;
	vec3 n = normalize(mnrm);
	vec3 c = ALB[part];
	float rough = RM[part].x;
	float spec = RM[part].y;
	vec3 glow = vec3(0.0);
	float fine = 1.0 - smoothstep(0.0010, 0.0035, px);
	if (part == FLOOR) {
		// Kunststoffbelag mit eingestreuten Körnern, dazu Laufspuren und Nässe von der Straße im Gang
		float grit = cc_noise(mpos * 420.0);
		c *= 1.0 + (smoothstep(0.62, 0.75, grit) * 1.5 - smoothstep(0.36, 0.22, grit) * 0.5) * fine;
		float dirt = cc_noise(mpos * vec3(3.0, 1.0, 2.2)) * 0.6 + cc_noise(mpos * vec3(9.0, 1.0, 7.0)) * 0.4;
		c = mix(c, vec3(0.085, 0.074, 0.062), 0.35 * smoothstep(0.35, 0.8, dirt));
		float wet = wetness * smoothstep(0.45, 0.70, dirt + 0.35 * smoothstep(0.2, 0.9, mpos.x));
		c *= 1.0 - 0.35 * wet;
		rough = mix(rough, 0.16, wet);
	} else if (part == FABRIC) {
		// Webmuster: versetzte Rauten in drei Blautönen, aus der Nähe Fadenstruktur
		vec2 q = vec2(mpos.x, mpos.y + mpos.z) * 26.0;
		vec2 g = abs(fract(q + vec2(0.5 * floor(q.y), 0.0)) - 0.5);
		float pick = cc_hash(vec3(floor(q + vec2(0.5 * floor(q.y), 0.0)), 3.0));
		float w = clamp(px * 40.0, 0.02, 0.5);
		float dot_ = 1.0 - smoothstep(0.30 - w, 0.30 + w, g.x + g.y);
		vec3 tone = pick < 0.22 ? vec3(0.19, 0.22, 0.27) : (pick < 0.34 ? vec3(0.42, 0.25, 0.012) : vec3(0.012, 0.018, 0.055));
		c = mix(c, tone, dot_ * 0.75);
		c *= 1.0 + 0.30 * (cc_noise(mpos * vec3(900.0, 300.0, 900.0)) - 0.5) * fine;
	} else if (part == WALL) {
		c *= 0.94 + 0.10 * cc_noise(mpos * vec3(4.0, 5.0, 2.0));
		// Fuge zwischen den Verkleidungsteilen
		float s = abs(fract(mpos.z / 1.30) - 0.5) * 1.30;
		c *= 1.0 - 0.75 * (1.0 - smoothstep(0.0015, 0.0035 + px, s)) * step(0.5, abs(n.x)) * min(1.0, 0.003 / max(px, 0.0015));
		c = mix(c, vec3(0.16, 0.14, 0.12), 0.45 * smoothstep(floor_y + 0.18, floor_y, mpos.y));
	} else if (part == CEIL) {
		// gelochte Deckenpaneele mit Querfugen
		vec2 h = fract(mpos.xz * 55.0) - 0.5;
		float hole = (1.0 - smoothstep(0.20, 0.28, length(h))) * (1.0 - smoothstep(0.002, 0.005, px));
		c *= mix(0.90, 1.0 - 0.75 * hole, 1.0 - smoothstep(0.002, 0.005, px));
		c *= 1.0 - 0.6 * (1.0 - smoothstep(0.002, 0.005 + px, abs(fract(mpos.z / 0.9) - 0.5) * 0.9));
	} else if (part == BAND) {
		glow = vec3(1.0, 0.95, 0.86) * mix(1.6, 2.6, night) * (1.0 - 0.35 * (1.0 - smoothstep(0.004, 0.010, abs(fract(mpos.z / 1.2) - 0.5) * 1.2)));
	} else if (part == SCREEN) {
		// Fahrgastinformation: helle Kopfzeile, darunter Zeilen einer Haltestellenliste ohne lesbaren Text
		vec2 q = vec2(fract((abs(mpos.x) - 0.012) / 0.323), (mpos.y - strip.y) / 0.21);
		float row = fract(q.y * 6.0);
		float txt = bar(row, 0.30, 0.62, 0.08) * step(0.12, q.x) * step(q.x, 0.45 + 0.4 * cc_hash(vec3(floor(q.y * 6.0), 1.0, 5.0)));
		vec3 pic = mix(vec3(0.02, 0.05, 0.12), vec3(0.65, 0.70, 0.75), txt * 0.8);
		pic = mix(pic, vec3(0.62, 0.40, 0.02), step(0.05, q.x) * step(q.x, 0.085));
		glow = pic * mix(0.9, 0.7, night);
	} else if (part == MAP) {
		// Linienband: durchgehender Strich mit Haltepunkten
		float along = fract(mpos.z / 0.075) - 0.5;
		float mid = strip.y - 0.175;
		float dy = mpos.y - mid;
		float line = 1.0 - smoothstep(0.004, 0.006 + px, abs(dy));
		float stop = 1.0 - smoothstep(0.008, 0.010 + px, length(vec2(along * 0.075, dy)));
		c = mix(c, vec3(0.45, 0.02, 0.02), line);
		c = mix(c, vec3(0.03), stop);
	} else if (part == VALID) {
		// Entwerter: dunkles Display und Schlitz auf der Vorderseite
		c = mix(c, vec3(0.012), step(0.5, abs(n.z)) * bar(mpos.y, 1.30, 1.36, 0.001 + px));
	} else if (part == EDGE) {
		c *= 0.80 + 0.30 * cc_noise(mpos * vec3(14.0, 3.0, 14.0));
	} else if (part == POLE) {
		rough += 0.12 * (cc_noise(mpos * 30.0) - 0.5);
	}
	float e = line_light(mpos.xy, n.xy, strip) + line_light(mpos.xy, n.xy, vec2(-strip.x, strip.y));
	// am Tag kommt Licht durch die Fenster dazu, das übernehmen Himmelslicht und SDFGI; das Kunstlicht bleibt darunter
	vec3 lamp = c * vec3(1.0, 0.95, 0.86) * min(e * 0.19 + 0.05, 0.75) * mix(0.42, 1.0, smoothstep(0.25, 0.8, night)) * (0.35 + 0.65 * ao);
	ALBEDO = c;
	ROUGHNESS = clamp(rough, 0.05, 1.0);
	METALLIC = 0.0;
	SPECULAR = spec;
	// Der Wagenkasten hält den größten Teil des Himmels ab, das Umgebungslicht weiß davon nichts
	AO = ao * mix(0.34, 0.70, smoothstep(0.35, 1.0, mpos.x / half_width) * step(0.5, n.y + abs(n.z)));
	AO_LIGHT_AFFECT = 0.0;
	EMISSION = lamp + glow;
}
