shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Innenräume hinter den großen Glasfassaden: ruhige Flächen mit gebackener Verdeckung (COLOR.r) und gebackenem Lampenlicht (COLOR.a).
// Das Lampenlicht liegt als Eigenleuchten auf den Flächen, echte Lampen in jedem Raum wären viel zu teuer.
//   art: 0 glatt, 1 Holzleisten, 2 Bodenplatten, 3 Bücherregal, 4 Stoffbahn, 5 Leuchte, 6 Dielen; UV in Metern

global uniform float night;

uniform vec3 farbe = vec3(0.6);
uniform int art = 0;
uniform float rau = 0.7;
uniform float raum_licht = 0.5;                       // setzt moderne.gd mit der Uhrzeit
uniform vec3 lampe = vec3(1.0, 0.84, 0.64);           // rund 3500 K
uniform float leucht = 4.0;                           // Leuchtdichte der Lampen selbst

varying vec3 v_o;

float h21(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void vertex() {
	v_o = VERTEX;
}

void fragment() {
	vec3 col = farbe;
	vec2 f = fwidth(UV);
	float nah = 1.0 - smoothstep(0.02, 0.10, max(f.x, f.y));
	if (art == 1) {
		float q = abs(fract(UV.x / 0.12) - 0.5);
		col *= mix(0.86, mix(1.0, 0.42, smoothstep(0.34, 0.42, q)) * mix(0.88, 1.08, h21(vec2(floor(UV.x / 0.12), 3.0))), nah);
	} else if (art == 2) {
		vec2 z = UV / vec2(1.2, 0.6);
		vec2 q = abs(fract(z) - 0.5) * vec2(1.2, 0.6);
		float fu = smoothstep(0.004, 0.004 + max(f.x, f.y), min(0.6 - q.x, 0.3 - q.y));
		col *= mix(0.96, 1.04, h21(floor(z))) * mix(1.0, fu * 0.35 + 0.65, nah);
	} else if (art == 3) {
		// Fachböden alle 34 cm, dazwischen Buchrücken in gedeckten Farben
		float fach = floor(UV.y / 0.34);
		float y = fract(UV.y / 0.34);
		float b = floor(UV.x / 0.035 + h21(vec2(fach, 1.0)) * 9.0);
		float k = h21(vec2(b, fach));
		vec3 bunt = k < 0.3 ? vec3(0.42, 0.38, 0.32) : (k < 0.5 ? vec3(0.30, 0.07, 0.06) : (k < 0.7 ? vec3(0.07, 0.12, 0.20) : (k < 0.85 ? vec3(0.10, 0.17, 0.12) : vec3(0.05))));
		float hoch = step(y, 0.62 + 0.25 * h21(vec2(b, fach + 9.0))) * step(0.06, y);
		float voll = step(0.12, h21(vec2(floor(UV.x / 0.5), fach + 4.0)));
		vec3 fein = mix(farbe * mix(0.25, 1.0, step(y, 0.06)), bunt, hoch * voll);
		col = mix(vec3(0.21, 0.18, 0.16), fein, 1.0 - smoothstep(0.015, 0.06, max(f.x, f.y)));
	} else if (art == 6) {
		vec2 z = vec2(UV.x / 0.14, UV.y / 1.8 + h21(vec2(floor(UV.x / 0.14), 2.0)));
		col *= mix(1.0, mix(0.82, 1.12, h21(floor(z))), nah);
	}
	float ao = COLOR.r;
	ALBEDO = col;
	ROUGHNESS = rau;
	SPECULAR = 0.35;
	AO = ao;
	AO_LIGHT_AFFECT = 0.4;
	if (art == 5) {
		EMISSION = lampe * leucht * raum_licht;
	} else {
		float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
		EMISSION = col * lampe * (e * raum_licht * mix(0.75, 1.0, ao));
		if (art == 4) {
			// Stoff vor hellem Raum: etwas Licht scheint auch am Tag hindurch
			EMISSION += col * lampe * raum_licht * 0.25 + col * 0.10 * (1.0 - night) * ao;
		}
	}
}
