shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Bahnscheiben mit scheinbarem Innenraum: Der Sehstrahl wird in Modellkoordinaten durch einen Wagenkasten verfolgt
// (Boden, Decke mit Lichtband, Sitzreihen, Haltestangen, gegenüberliegende Fenster). Die Modelle haben keinen
// Innenraum; ohne diesen Schritt waren die Fenster schwarze Flächen.
// Türflügel (tram_doors.gd) nutzen denselben Shader: Verschoben rechnet er am neuen Ort weiter, und neben der Öffnung zeigt
// die Scheibe die Außenwand dahinter statt des Innenraums.
// Tagsüber beleuchtet das Licht der Szene die Innenfarben mit, nachts die Deckenleuchten (EMISSION).
#include "res://shaders/car_common.gdshaderinc"

global uniform float night;
global uniform float wetness;
uniform float half_width = 1.12;
uniform float floor_y = 0.42;
uniform float ceil_y = 2.32;
uniform vec2 pane = vec2(1.02, 1.98);       // Fensterband der Gegenseite (Unter-/Oberkante)
uniform float windshield = 0.0;             // 1: Front-/Heckscheibe, Blick längs durch den Wagen
uniform vec3 seat_col : source_color = vec3(0.10, 0.13, 0.30);
uniform float lit = 1.0;
uniform float open_air = 0.0;               // 1: offene Tür aus der Ferne, Innenraum ohne Glas davor
uniform vec3 wall_col : source_color = vec3(0.76, 0.38, 0.0);
uniform vec2 wall_dark = vec2(1.25, 2.60);  // dunkles Fensterband der Außenwand
instance uniform vec3 leaf : instance_index(10) = vec3(0.0);        // Weg des Türflügels aus der geschlossenen Lage (m)
instance uniform vec2 doorway : instance_index(11) = vec2(0.0);     // Türmitte (z) und halbe Breite, 0 = kein Türflügel

varying vec3 mpos;
varying vec3 mdir;

void vertex() {
	mpos = VERTEX + leaf;
	mdir = VERTEX - (inverse(MODELVIEW_MATRIX) * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
}

// Farbe des Innenraums (rgb) und Eigenhelligkeit bei Nacht (a)
vec4 cabin(vec3 p, vec3 d, float px) {
	vec3 inv = 1.0 / (abs(d) + 1e-4);
	vec3 s = sign(d + vec3(1e-5));
	float tx = (s.x * half_width - p.x) * s.x * inv.x;
	float ty = ((s.y > 0.0 ? ceil_y : floor_y) - p.y) * s.y * inv.y;
	float t = min(max(tx, 0.02), max(ty, 0.02));
	vec3 h = p + d * t;
	vec4 c;
	float soft = clamp(px / 0.02, 0.0, 1.0);
	if (tx < ty) {
		// Gegenseite: Verkleidung, darin Fenster mit hellem Außenlicht
		float q = abs(fract(h.z / 1.55) - 0.5) * 1.55;
		float win = smoothstep(pane.x - 0.01, pane.x + 0.01, h.y) * (1.0 - smoothstep(pane.y - 0.01, pane.y + 0.01, h.y)) * smoothstep(0.03, 0.05, q);
		c = mix(vec4(0.40, 0.40, 0.38, 0.55), vec4(0.62, 0.66, 0.70, 0.03), win);
	} else if (s.y > 0.0) {
		float band = 1.0 - smoothstep(0.10, 0.13, abs(abs(h.x) - 0.45));
		c = vec4(mix(vec3(0.52), vec3(0.85), band), mix(0.6, 5.0, band));
	} else {
		c = vec4(vec3(0.16, 0.165, 0.18) * (0.9 + 0.2 * cc_noise(h * 9.0)), 0.5);
	}
	// Sitzreihen: Lehnen quer zur Fahrtrichtung, beiderseits des Mittelgangs
	float zi = s.z * inv.z;
	float z0 = s.z > 0.0 ? ceil(p.z / 0.82) : floor(p.z / 0.82);
	for (int i = 0; i < 4; i++) {
		float zp = (z0 + s.z * float(i)) * 0.82;
		float tz = (zp - p.z) * zi;
		if (tz <= 0.0 || tz >= t) {
			continue;
		}
		vec3 k = p + d * tz;
		float row = z0 + s.z * float(i);
		float ax = abs(k.x);
		vec2 e = vec2(abs(ax - 0.80) - 0.30, k.y - (floor_y + 0.92));
		float lane = abs(abs(ax - 0.80) - 0.15) - 0.135;
		bool door = fract(row * 0.25) < 0.2;
		if (!door && max(e.x, e.y) < 0.0 && lane < 0.0) {
			float y = (k.y - floor_y) / 0.92;
			c = vec4(seat_col * (0.55 + 0.6 * y) * (0.85 + 0.3 * step(0.86, y)), 0.45);
			t = tz;
			break;
		}
		float pole = abs(ax - 0.44) - 0.016 - px * 0.5;
		if (pole < 0.0) {
			c = mix(c, vec4(0.70, 0.45, 0.03, 0.8), 0.9 - 0.5 * soft);
		}
	}
	c.rgb *= 1.0 / (1.0 + 0.10 * t * t);
	return c;
}

void fragment() {
	float px = length(VERTEX) * 0.0011;
	vec3 d = normalize(mdir);
	vec4 c = cabin(mpos, d, px);
	if (doorway.y > 0.0 && leaf.x > 0.01) {
		vec3 h = mpos - d * leaf.x / min(d.x, -0.05);
		float beside = smoothstep(-0.01, 0.01, abs(h.z - doorway.x) - doorway.y);
		float band = smoothstep(wall_dark.x - 0.01, wall_dark.x + 0.01, h.y) * (1.0 - smoothstep(wall_dark.y - 0.01, wall_dark.y + 0.01, h.y));
		// im Spalt zwischen Flügel und Wand kommt wenig Licht an
		c = mix(c, vec4(mix(wall_col, vec3(0.02), band) * 0.6, 0.0), beside);
	}
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float trans = 0.55 * (1.0 - pow(max(1.0 - ndv, 0.0), 4.0));
	if (windshield > 0.5) {
		trans *= 0.6;
	}
	trans = mix(trans, 1.0, open_air);
	float dust = 0.02 + 0.05 * cc_noise(mpos * 5.0) * (1.0 - wetness);
	vec3 n = NORMAL;
	if (wetness > 0.02 && open_air < 0.5) {
		vec2 q = abs(d.x) > 0.0 && windshield < 0.5 ? mpos.zy : mpos.xy;
		vec3 ta = windshield < 0.5 ? vec3(0, 0, 1) : vec3(1, 0, 0);
		vec3 r = cc_drops(q * vec2(1.0, 0.7), px, wetness * 0.8, TIME);
		n = normalize(n + mat3(VIEW_MATRIX) * (MODEL_NORMAL_MATRIX * (ta * r.x + vec3(0, 1, 0) * r.y)) * 0.8);
	}
	NORMAL = n;
	ALBEDO = c.rgb * trans * 0.42 + vec3(0.30, 0.28, 0.25) * dust;
	EMISSION = c.rgb * c.a * vec3(1.0, 0.93, 0.80) * trans * lit * mix(0.03, 0.85, night);
	ROUGHNESS = mix(0.035, 0.9, open_air);
	METALLIC = 0.0;
	SPECULAR = mix(0.55, 0.0, open_air);
}
