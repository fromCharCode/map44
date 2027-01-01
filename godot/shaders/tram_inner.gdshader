shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Fahrgastraum der Straßenbahnen (tools/blender/tram/tram_inner.py), zu sehen durch offene Türen. Alle Teile liegen in
// einem Material: UV.x = Teilnummer, UV.y = Verdeckung. Muster entstehen aus der Lage im Wagen, nur der Sitzbezug ist eine Textur.
// Die Deckenleuchten brennen immer, ihre Wirkung rechnet der Shader aus Lage und Neigung der Fläche: Echte Lichter je
// Bahn wären zu teuer, und ohne sie wäre der Raum am Tag ein schwarzes Loch.
#include "res://shaders/car_common.gdshaderinc"

global uniform float night;
global uniform float wetness;
uniform vec2 strip = vec2(0.56, 2.58);      // Abstand der Lichtbänder von der Wagenmitte und ihre Höhe (m)
uniform float half_width = 1.08;
uniform float floor_y = 0.35;
uniform float am_tag = 0.42;                // Anteil des Lampenlichts bei Tag, im Bus ist es dann aus
// 1 = die einfachen Sitze verschwinden, scripts/fahrgaeste.gd hat an ihre Stelle die ausgearbeiteten gesetzt (sitz.py, glaetten.py)
instance uniform float neue_sitze = 0.0;

// Sitzbezug (tools/fahrgastraum/bezug.py). Ohne Textur bleibt er einfarbig dunkel
uniform sampler2D bezug : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int bezug_art = 0;                  // 0 Punkte: gelb an der Fuge des Sitzpaars, grau außen. 1 Löwen über ein Sitzpaar. 2 Busmuster
uniform vec2 rapport = vec2(0.42, 0.21);    // Breite und Höhe der Textur (m)
uniform float fuge = 0.60;                  // Abstand der Fuge im Sitzpaar von der Wagenmitte
uniform vec3 schale_c = vec3(0.030, 0.034, 0.040);
uniform vec3 stange_c = vec3(0.62, 0.36, 0.010);
uniform vec3 buegel_c = vec3(0.030, 0.034, 0.040);
uniform float buegel_metall = 0.0;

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
const int BOW = 13;
const vec3 ALB[14] = { vec3(0.46, 0.46, 0.44), vec3(0.085, 0.088, 0.098), vec3(0.030, 0.042, 0.110), vec3(0.115, 0.120, 0.130), vec3(0.62, 0.36, 0.010),
	vec3(0.66, 0.42, 0.015), vec3(0.018, 0.018, 0.020), vec3(0.80), vec3(0.58, 0.58, 0.56), vec3(0.45, 0.012, 0.010), vec3(0.010, 0.012, 0.016),
	vec3(0.62, 0.62, 0.60), vec3(0.58, 0.33, 0.012), vec3(0.03) };
// Rauheit, Spiegelanteil
const vec2 RM[14] = { vec2(0.55, 0.5), vec2(0.62, 0.45), vec2(0.95, 0.2), vec2(0.45, 0.5), vec2(0.32, 0.5), vec2(0.60, 0.4), vec2(0.65, 0.4), vec2(0.4, 0.5),
	vec2(0.70, 0.4), vec2(0.35, 0.5), vec2(0.12, 0.5), vec2(0.35, 0.5), vec2(0.40, 0.5), vec2(0.38, 0.5) };

varying vec3 mpos;
varying vec3 mnrm;
varying vec3 sitzort;                        // Lage im Sitz, für den Zuschnitt des Bezugs
varying flat vec2 mitte;                    // Ort des Sitzes im Wagen
varying flat float um;                       // 1 = Blick nach vorn, -1 = nach hinten

// Normale aus einer Höhe h in Metern (Bildschirmableitungen)
vec3 relief(vec3 n, vec3 vertex, float h) {
	vec3 dpx = dFdx(vertex);
	vec3 dpy = dFdy(vertex);
	vec3 r1 = cross(dpy, n);
	vec3 r2 = cross(n, dpx);
	float det = dot(dpx, r1);
	vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2);
	return normalize(abs(det) * n - g * step(1e-14, abs(det)));
}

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
	// Sitze aus einem gemeinsamen Netz: INSTANCE_CUSTOM trägt ihren Ort im Wagen und die Blickrichtung (1 = nach hinten)
	um = INSTANCE_CUSTOM.w > 0.5 ? -1.0 : 1.0;
	sitzort = VERTEX;
	mitte = INSTANCE_CUSTOM.xz;
	mpos = VERTEX * vec3(um, 1.0, um) + INSTANCE_CUSTOM.xyz;
	mnrm = NORMAL * vec3(um, 1.0, um);
	if (neue_sitze > 0.5 && fract(UV.x) > 0.62) {
		VERTEX = vec3(0.0, floor_y, 0.0);
	}
}

void fragment() {
	int part = clamp(int(UV.x), 0, 13);
	float ao = clamp(1.0 - UV.y, 0.0, 1.0);         // glTF zählt v von oben
	float px = length(VERTEX) * 0.0011;
	vec3 n = normalize(mnrm);
	vec3 c = ALB[part];
	float rough = RM[part].x;
	float spec = RM[part].y;
	vec3 glow = vec3(0.0);
	float fine = 1.0 - smoothstep(0.0010, 0.0035, px);
	float h = 0.0;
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
		// Zuschnitt: quer zum Sitz und die Polsterlinie entlang, von der Oberkante der Lehne (1,13 m) bis zur Vorderkante
		float lang_ = 1.13 - sitzort.z - 0.9 * sitzort.y;
		float quer = -um * (mpos.x - sign(mpos.x) * fuge);                    // von vorn gesehen nach rechts
		vec2 q = vec2(quer / rapport.x, lang_ / rapport.y);
		if (bezug_art == 0) {
			q.x = clamp(abs(quer) / rapport.x, 0.004, 0.996);
		} else if (bezug_art == 1) {
			q.x += 0.5;
		} else {
			q += mitte * vec2(0.37, 0.73);           // jeder Sitz ist anders zugeschnitten
		}
		vec4 stoff = textureGrad(bezug, q, dFdx(vec2(abs(quer), lang_)) / rapport, dFdy(vec2(abs(quer), lang_)) / rapport);
		c = stoff.rgb * 0.88;
		// Velours: kurzer Flor in feinen Reihen, aus der Nähe einzelne Fäden. Im Streiflicht hellt er auf, zur Naht hin liegt er platt
		float reihe = 0.5 + 0.5 * sin(sitzort.x * 3927.0);
		float faden = cc_noise(mpos * vec3(1100.0, 420.0, 420.0));
		float naht = smoothstep(0.55, 0.95, ao);
		// abgesteppte Falte oben in der Lehne
		float falte = (1.0 - smoothstep(0.0012, 0.0035 + px, abs(sitzort.y - 0.795))) * (1.0 - smoothstep(0.070, 0.085, abs(sitzort.x))) * step(0.1, sitzort.z);
		h = (stoff.a * 0.00050 + reihe * 0.00016 + faden * 0.00028) * fine * naht + 0.0006 - falte * 0.0006;
		c *= 1.0 + (0.16 * (reihe - 0.5) + 0.40 * (faden - 0.5)) * fine;
		c *= (0.90 + 0.20 * cc_noise(mpos * 9.0)) * (1.0 - 0.55 * falte);      // abgesessene Stellen
		float streif = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		c += (c * 0.45 + vec3(0.010, 0.010, 0.012)) * streif * streif * streif;
	} else if (part == SHELL) {
		// genarbter Kunststoff mit hellen Kratzern
		c = schale_c;
		h = cc_noise(mpos * 620.0) * 0.00022 * fine;
		float kratz = smoothstep(0.70, 0.86, cc_noise(mpos * vec3(18.0, 150.0, 150.0))) * smoothstep(0.45, 0.75, cc_noise(mpos * 7.0));
		c *= 1.0 + 0.45 * kratz * fine;
		// Rückseite: umlaufende Nut und Griffmulde unter der Oberkante
		if (sitzort.z > 0.16 && dot(mnrm.xz, vec2(0.0, um)) > 0.5) {
			vec2 r = abs(vec2(sitzort.x, sitzort.y - 0.735)) - vec2(0.170, 0.215);
			float rand = abs(length(max(r, 0.0)) + min(max(r.x, r.y), 0.0) - 0.012);
			vec2 g = abs(vec2(sitzort.x, sitzort.y - 0.985)) - vec2(0.100, 0.006);
			float mulde = 1.0 - smoothstep(0.0, 0.006 + px, length(max(g, 0.0)) - 0.004);
			c *= (1.0 - 0.45 * (1.0 - smoothstep(0.0010, 0.0030 + px, rand))) * (1.0 - 0.70 * mulde);
		}
		rough += 0.16 * (cc_noise(mpos * 45.0) - 0.5);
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
	} else if (part == POLE || part == BOW) {
		c = part == POLE ? stange_c : buegel_c;
		rough += 0.12 * (cc_noise(mpos * 30.0) - 0.5);
	}
	if (h > 0.0) {
		vec3 nv = relief(NORMAL, VERTEX, h);
		n = normalize(n + (INV_VIEW_MATRIX * vec4(nv - NORMAL, 0.0)).xyz * 1.6);      // das Lampenlicht rechnet mit derselben Narbung
		NORMAL = nv;
	}
	float e = line_light(mpos.xy, n.xy, strip) + line_light(mpos.xy, n.xy, vec2(-strip.x, strip.y));
	// am Tag kommt Licht durch die Fenster dazu, das übernehmen Himmelslicht und SDFGI; das Kunstlicht bleibt darunter
	vec3 lamp = c * vec3(1.0, 0.95, 0.86) * min(e * 0.19 + 0.05, 0.75) * mix(am_tag, 1.0, smoothstep(0.25, 0.8, night)) * (0.35 + 0.65 * ao);
	ALBEDO = c;
	ROUGHNESS = clamp(rough, 0.05, 1.0);
	METALLIC = part == BOW ? buegel_metall : 0.0;
	SPECULAR = spec;
	// Der Wagenkasten hält den größten Teil des Himmels ab, das Umgebungslicht weiß davon nichts
	AO = ao * mix(0.34, 0.70, smoothstep(0.35, 1.0, mpos.x / half_width) * step(0.5, n.y + abs(n.z)));
	AO_LIGHT_AFFECT = 0.0;
	EMISSION = lamp + glow;
}
