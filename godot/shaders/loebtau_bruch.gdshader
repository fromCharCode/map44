shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Zyklopenmauerwerk aus vieleckig zugerichtetem Sandstein (Friedenskirche Löbtau). Netze und Eckfarben wie bei landmark_stone.gdshader:
// UV in Metern, COLOR = (Verdeckung, Fugen, Alter, Anstrahlung). Die Steine entstehen wie in eb_rubble.gdshader aus einem Voronoi-Netz mit
// echtem Kantenabstand, damit die Fugen überall gleich breit bleiben. Die Mörtelfarbe ist frei wählbar, weil die Fugen der Friedenskirche
// nach der Sanierung heller sind als der Stein.

global uniform float wetness;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D fleck_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D korn_tex : filter_linear_mipmap_anisotropic, repeat_enable;      // Normalen (nur XY, BC5)
uniform vec3 c_hell = vec3(0.36, 0.28, 0.20);
uniform vec3 c_mittel = vec3(0.20, 0.15, 0.115);
uniform vec3 c_dunkel = vec3(0.055, 0.048, 0.042);
uniform vec3 moertel = vec3(0.40, 0.35, 0.28);
uniform vec2 stein = vec2(0.52, 0.40);                 // mittlere Breite und Höhe eines Steins in Metern
uniform float fuge = 0.010;                           // halbe Fugenbreite in Metern
uniform float woelbung = 0.75;                        // Rundung der Steine zur Fuge hin
uniform float ton = 0.30;                             // Streuung von Stein zu Stein
uniform float wolken = 0.6;
uniform float jung = 0.10;
uniform float flut = 0.0;
uniform vec3 flut_farbe : source_color = vec3(1.0, 0.69, 0.39);
uniform float flut_kraft = 0.013;

varying vec3 wpos;
varying vec3 wnorm;

vec2 hash22(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	float px = max(max(length(dx), length(dy)), 1e-4);
	vec2 p = UV / stein;
	vec2 ip = floor(p);
	vec2 fp = fract(p);
	vec2 mr = vec2(0.0);
	vec2 mg = vec2(0.0);
	float md = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 r = g + 0.5 + (hash22(ip + g) - 0.5) * 0.80 - fp;
			float d = dot(r, r);
			if (d < md) {
				md = d;
				mr = r;
				mg = g;
			}
		}
	}
	float ed = 8.0;
	vec2 en = vec2(0.0);
	// Aus der Ferne sind Fugen kleiner als ein Bildpunkt: Dann genügt der Stein, die teure Kantensuche entfällt
	if (px < 0.12) {
		for (int j = -2; j <= 2; j++) {
			for (int i = -2; i <= 2; i++) {
				vec2 g = mg + vec2(float(i), float(j));
				vec2 df = g + 0.5 + (hash22(ip + g) - 0.5) * 0.80 - fp - mr;
				if (dot(df, df) > 1e-5) {
					vec2 n = normalize(df);
					float d = dot(mr + 0.5 * df, n);
					if (d < ed) {
						ed = d;
						en = n;
					}
				}
			}
		}
	}
	float e = ed * min(stein.x, stein.y);              // Abstand zur Fugenmitte in Metern
	vec2 id = ip + mg;
	vec2 h = hash22(id + 7.3);
	float h3 = hash22(id + 31.7).x;
	float fein = 1.0 - smoothstep(0.05, 0.16, px);     // Muster je Stein nur, solange ein Stein mehrere Bildpunkte hat
	float weich = max(px, 0.004);
	float joint = (1.0 - smoothstep(fuge, fuge + weich, e)) * clamp(fuge * 2.0 / px, 0.0, 1.0);
	// aus der Ferne der mittlere Fugenanteil der Fläche, sonst würde die Wand beim Zurückgehen dunkler
	float anteil = clamp(2.0 * fuge * (1.0 / stein.x + 1.0 / stein.y), 0.0, 0.4);
	joint = mix(anteil, joint, fein) * COLOR.g;

	vec2 weg = h * 3.7;
	float fl = texture(fleck_tex, UV * 0.55 + weg * fein).g;
	vec2 kn = texture(korn_tex, UV * 0.75 + weg.yx * fein).xy * 2.0 - 1.0;
	float g1 = texture(noise_tex, wpos.xz * 0.013 + vec2(wpos.y * 0.021, 0.0)).r;
	float g2 = texture(noise_tex, vec2(wpos.x + wpos.z, wpos.y) * 0.09).r;
	float t = clamp(COLOR.b - jung + (g1 - 0.5) * wolken + (g2 - 0.5) * wolken * 0.6 + (h.x - 0.5) * ton * 2.0 * fein + (0.5 - fl) * 0.30, 0.0, 1.0);
	vec3 col = t < 0.5 ? mix(c_hell, c_mittel, t * 2.0) : mix(c_mittel, c_dunkel, (t - 0.5) * 2.0);
	// einzelne Steine rötlich oder grau
	vec3 stich = h.y > 0.74 ? vec3(1.12, 0.92, 0.82) : (h.y < 0.24 ? vec3(0.88, 0.97, 1.06) : vec3(1.0));
	col *= mix(vec3(1.0), stich * (0.86 + 0.28 * h3), fein);
	col *= 0.80 + 0.40 * fl;
	col = mix(col, moertel * (0.82 + 0.36 * fl), joint);
	// Schlagregen und Ablauf unter Gesimsen: dort steht im Netz ein höheres Alter
	float nass = clamp(wetness * 0.55, 0.0, 1.0);
	ALBEDO = col * mix(1.0, 0.58, nass);
	ROUGHNESS = mix(0.92, 0.42, nass * 0.85);
	SPECULAR = mix(0.30, 0.5, nass);
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.25;
	vec2 g = en * (1.0 - smoothstep(0.0, 0.045, e - fuge)) * woelbung * COLOR.g + (h - 0.5) * 0.16;
	g = (g + kn * 0.55) * fein;
	// Richtungen von u und v aus den Bildschirmableitungen, die Netze tragen keine Tangenten
	vec3 n = normalize(FRONT_FACING ? wnorm : -wnorm);
	vec3 dpx = dFdx(wpos);
	vec3 dpy = dFdy(wpos);
	vec3 cx = cross(dpy, n);
	vec3 cy = cross(n, dpx);
	vec3 tu = cx * dx.x + cy * dy.x;
	vec3 tv = cx * dx.y + cy * dy.y;
	vec3 wn = normalize(n + (tu * g.x + tv * g.y) * inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-20)));
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	// Anstrahlung wie in landmark_stone.gdshader: In der Farbe liegt die Wurzel von 1 - exp(-1,6 x)
	if (flut > 0.001) {
		vec3 l = normalize(vec3(n.x, 0.0, n.z) * 0.55 + vec3(0.0, -0.85, 0.0) + n * 0.45);
		float rel = clamp(max(dot(wn, l), 0.0) / max(dot(n, l), 0.25), 0.25, 1.8);
		float hell = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
		EMISSION = col * flut_farbe * (hell * rel * flut * flut_kraft * 14.0);
	}
}
