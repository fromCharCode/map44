shader_type spatial;

// Dächer: Farbe je Gebäude aus dem Luftbild, Deckung je Gebäude aus Neigung, Farbe und Bauzeit (buildings.gd, _roof_code).
// COLOR.a * 16 = Deckung: 0 Biberschwanz, 1 Falzziegel, 2 Schiefer, 3 alte Hohlpfanne, 4 Kies, 5 Bitumenbahn,
// 6 besandete Bahn, 7 Blech mit Stehfalz, 8 Kupfer mit Stehfalz. Flache Stücke auf Steildächern werden zu Bitumen.

global uniform float wetness;

uniform sampler2DArray roof_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray roof_nrh : filter_linear_mipmap_anisotropic, repeat_enable;     // Normale XY, Rauheit in B
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

const float TILE[8] = float[8](2.88, 2.0, 8.0, 4.0, 2.0, 20.0, 2.2, 1.0);

varying vec3 wp;
varying vec3 wn;
varying flat vec4 tone;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	tone = COLOR;
}

float line(float x, float w, float a) {
	return clamp((w * 0.5 - abs(x)) / a + 0.5, 0.0, 1.0) * min(1.0, w / a);
}

void fragment() {
	int kind = int(tone.a * 16.0);
	vec3 n = normalize(wn);
	float steep = sqrt(max(1.0 - n.y * n.y, 0.0));
	bool flat_top = steep < 0.16;
	bool crown = flat_top && kind < 4;      // waagerechte Mitte eines Steildachs: Bahn oder Blech, nie in der Farbe der Ziegel
	if (crown) { kind = 5; }
	int layer = min(kind, 7);
	vec2 h = steep > 0.012 ? normalize(n.xz) : vec2(0.0, 1.0);      // ebene Dächer tragen die Richtung der Bahnen als kleines Gefälle
	vec3 along = vec3(-h.y, 0.0, h.x);
	vec3 up = steep > 0.05 ? normalize(cross(n, along)) : vec3(-h.x, 0.0, -h.y);
	if (up.y < 0.0) { up = -up; }
	vec2 m = steep > 0.05 ? vec2(dot(wp, along), wp.y / max(steep, 0.05)) : vec2(dot(wp.xz, vec2(-h.y, h.x)), dot(wp.xz, h));
	float seed = fract(dot(floor(tone.rgb * 255.0), vec3(0.071, 0.137, 0.213)));
	vec2 uv = m / TILE[layer] + seed * vec2(3.7, 5.1);
	vec3 alb = texture(roof_alb, vec3(uv, float(layer))).rgb * 2.5;
	vec3 nrh = texture(roof_nrh, vec3(uv, float(layer))).rgb;
	if (kind == 5) { alb = mix(vec3(1.0), alb, 0.5); }      // die 20 m breite Kachel zeigte sonst lange helle Wischstreifen
	vec2 nm = nrh.xy * 2.0 - 1.0;
	float fw = max(fwidth(m.x), fwidth(m.y)) + 0.0005;

	vec3 tint = pow(max(tone.rgb, vec3(0.0)), vec3(2.2));
	// das Luftbild ist besonnt aufgenommen: zu helle Farben auf glaubhafte Rückstrahlung zurückholen
	float cap = kind <= 1 || kind == 3 ? 0.17 : (kind == 2 ? 0.095 : (kind == 4 ? 0.30 : (kind == 7 ? 0.34 : (kind == 8 ? 0.30 : 0.13))));
	if (flat_top) { cap = min(cap, 0.22); }      // auf flachen Dächern liegt Schmutz, auch helle Bahnen und Bleche werden grau
	float tl = dot(tint, vec3(0.2126, 0.7152, 0.0722));
	tint *= min(1.0, cap / max(tl, 0.001));
	if (kind == 0 || kind == 1 || kind == 3) {
		tint = mix(tint, vec3(0.25, 0.108, 0.066) * clamp(tl / 0.15, 0.55, 1.15), 0.55);      // gebrannter Ton
	} else if (kind == 5) {
		if (crown) { tint = vec3(dot(tint, vec3(0.2126, 0.7152, 0.0722))); }
		tint = mix(vec3(0.075, 0.075, 0.078), tint, 0.45);
	}
	float m1 = texture(noise_tex, m * 0.045 + seed).r;
	float m2 = texture(noise_tex, m * 0.23 + seed * 3.0).r;
	float m3 = texture(noise_tex, vec2(m.x * 0.5, m.y * 0.05) + seed).r;
	vec3 c = tint * alb;
	float rough = nrh.z;
	float spec = 0.35;
	if (kind == 0 || kind == 1 || kind == 3) {
		// einzelne Ziegel verschieden gebrannt, einzelne ausgetauscht; dunkle Läufer, Flechten und Moos auf alten Dächern
		float age = kind == 1 ? 0.45 : 1.0;
		vec2 cell = floor(m / (kind == 0 ? vec2(0.18, 0.145) : (kind == 1 ? vec2(0.2, 0.34) : vec2(0.24, 0.36))));
		float r = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
		float near = 1.0 - smoothstep(0.06, 0.30, fw);
		c *= mix(1.0, mix(0.72, 1.18, r) * (r > 0.965 ? 1.45 : 1.0), near);
		c *= mix(1.10, 0.62, smoothstep(0.35, 0.75, m1 * 0.6 + m3 * 0.45) * age);
		float moss = smoothstep(0.58, 0.78, m2 * 0.6 + m1 * 0.45) * age * smoothstep(0.05, -0.75, n.z * 0.9 - 0.1);
		c = mix(c, vec3(0.055, 0.065, 0.025), moss * 0.55);
		rough = mix(rough, 0.95, moss);
	} else if (kind == 2) {
		c *= mix(1.15, 0.75, m1) * mix(1.0, 0.85, m3);
		rough *= 0.8;
	} else if (kind >= 7) {
		// Stehfalze alle 0,55 m, matte Bahnen mit leicht verschiedenem Ton
		float sx = (fract(m.x / 0.55) - 0.5) * 0.55;
		float band = fract(sin(floor(m.x / 0.55) * 7.31 + seed * 40.0) * 917.0);
		float ex = 0.275 - abs(sx);
		float f = line(ex, 0.03, fw);
		c = tint * mix(0.90, 1.08, band) * mix(1.0, 0.82, m3) * (1.0 - 0.35 * f);
		nm = vec2(sign(sx) * (1.0 - smoothstep(0.0, 0.02, ex)) * 0.8 * clamp(1.5 - fw / 0.03, 0.0, 1.0), 0.0) + (vec2(m1, m2) - 0.5) * 0.05;
		rough = 0.48;
		if (kind == 8) {
			c = mix(vec3(0.115, 0.235, 0.175), tint, 0.35) * mix(0.75, 1.15, m1);
			c = mix(c, vec3(0.055, 0.035, 0.022), smoothstep(0.62, 0.85, m3) * 0.6);
			rough = 0.72;
		}
	} else {
		// flache Dächer: Pfützenränder, Staub, Bahnenstöße
		// Aus der Höhe verschwimmen Flecken und Bahnen zu einem ruhigen Ton, mit vollem Kontrast sah das Dach getarnt aus
		float calm = mix(0.62, 0.28, smoothstep(0.03, 0.14, fw));
		c *= mix(1.0, mix(1.12, 0.74, smoothstep(0.25, 0.75, m1)) * mix(1.05, 0.9, m2), calm);
		if (kind != 4) {
			// Bahnen von einem Meter Breite mit versetzten Querstößen, jede etwas anders verwittert; einzelne Stellen nachgeklebt
			float lane = floor(m.x);
			float jog = fract(sin(lane * 12.9898 + seed * 31.0) * 43758.5453);
			float cut = m.y / 7.5 + jog;
			float one = fract(sin(dot(vec2(lane, floor(cut)), vec2(39.346, 11.135))) * 24634.6345);
			c *= mix(1.0, mix(0.86, 1.12, one), calm);
			c *= 1.0 - 0.28 * max(line(fract(m.x) - 0.5, 0.035, fw), line((fract(cut) - 0.5) * 7.5, 0.045, fw));
			vec2 pc = floor(m / vec2(9.0, 7.0));
			float pr = fract(sin(dot(pc, vec2(12.9898, 78.233)) + seed * 17.0) * 43758.5453);
			vec2 pd = abs(m - (pc + 0.5) * vec2(9.0, 7.0)) - vec2(0.8, 0.6) - vec2(1.9, 1.3) * fract(pr * 7.7);
			float edge = max(pd.x, pd.y);
			float mend = pr > 0.70 ? clamp(0.5 - edge / fw, 0.0, 1.0) : 0.0;
			c *= mix(1.0, pr > 0.86 ? 1.18 : 0.76, mend);
			// Rand alter Pfützen: heller Staubring
			c *= 1.0 + 0.13 * smoothstep(0.07, 0.0, abs(m1 - 0.50)) * (1.0 - mend);
		} else {
			// Kies: verwehte Stellen, an denen die Bahn durchkommt, dazu Moosflecken
			float thin = smoothstep(0.60, 0.70, m2 * 0.55 + m1 * 0.5);
			c = mix(c, vec3(0.07, 0.07, 0.072), thin * calm);
			c = mix(c, vec3(0.06, 0.075, 0.03), smoothstep(0.62, 0.72, m2 * 0.4 + (1.0 - m1) * 0.65) * calm * 0.72);
		}
	}
	if (flat_top) { c *= min(1.0, 0.26 / max(dot(c, vec3(0.2126, 0.7152, 0.0722)), 0.001)); }      // höchstens schmutziges Hellgrau (0,55 in sRGB)
	float puddle = steep < 0.16 ? smoothstep(0.50, 0.60, m1) : 0.0;
	ALBEDO = clamp(c, 0.0, 0.7) * (1.0 - 0.38 * wetness);
	ROUGHNESS = clamp(mix(rough, mix(0.30, 0.04, puddle), wetness * 0.8), 0.03, 1.0);
	SPECULAR = mix(spec, 0.5, wetness * 0.6);
	NORMAL = normalize((VIEW_MATRIX * vec4(n + (along * nm.x + up * nm.y) * (1.0 - puddle * wetness) * 1.0, 0.0)).xyz);
}
