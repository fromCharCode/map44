shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Kaikante am Terrassenufer (scripts/landings.gd): breite, quer verlegte Kantensteine aus Elbsandstein (COLOR.b > 0,4), dahinter
// Wildpflaster aus unregelmäßigen Bruchsteinen mit erdigen, stellenweise begrünten Fugen (Bild für die Steinflächen: stone_face). UV in Metern, x entlang der Kante, y landwärts.

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D stein_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D stein_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool flaeche = false;       // Belag bis zum Gehweg: COLOR.g = Abstand zum Rand der Fläche, 0,5 je Meter
uniform float stein_m = 2.0;

const vec2 ZELLE = vec2(0.34, 0.20);      // mittleres Steinmaß, die lange Seite liegt am Kai entlang

varying float hoehe;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	hoehe = w.y - (0.00028535 * w.x + 0.00010877 * w.z - 8.4254);      // über dem Elbspiegel
}

vec2 hash22(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash22(i).x, hash22(i + vec2(1.0, 0.0)).x, f.x), mix(hash22(i + vec2(0.0, 1.0)).x, hash22(i + vec2(1.0, 1.0)).x, f.x), f.y);
}

// Lage des Steins in seiner Zelle: grobe Reihen, jede zweite um einen halben Stein versetzt, darin unruhig gesetzt
vec2 kopf(vec2 i) {
	return vec2(0.26 + 0.48 * abs(mod(i.y, 2.0)), 0.5) + (hash22(i) - 0.5) * vec2(0.50, 0.62);
}

void fragment() {
	vec2 uv = UV;
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	bool kante = COLOR.b > 0.2;
	float gross = texture(noise_tex, uv * 0.031).r;
	float mittel = texture(noise_tex, uv * 0.17 + 0.3).r;
	float nah = clamp(0.012 / px, 0.0, 1.0);
	vec3 col;
	vec3 n;
	float rau;
	float ao;
	float gras;
	if (kante) {
		// Kantensteine 0,45 bis 0,9 m breit, dicht gestoßen; ausgetretener Sandstein mit Körnung, kleinen Löchern und Flechten,
		// stellenweise liegt Erde darauf (Foto vom 12. Juli 2026)
		float x = uv.x + (vnoise(uv * 9.0) - 0.5) * 0.010;
		float i = floor(x / 0.68);
		float a = (i + 0.22 * hash22(vec2(i, 3.0)).x) * 0.68;
		float b = (i + 1.0 + 0.22 * hash22(vec2(i + 1.0, 3.0)).x) * 0.68;
		if (x < a) {
			i -= 1.0;
			b = a;
			a = (i + 0.22 * hash22(vec2(i, 3.0)).x) * 0.68;
		}
		vec2 z = hash22(vec2(i, 9.0));
		float d = min(x - a, b - x);
		// ausgebrochene Kanten: Die Fuge ist nur stellenweise offen
		float breite = 0.003 + 0.011 * smoothstep(0.45, 0.8, vnoise(vec2(x * 5.0 + i * 3.0, uv.y * 11.0)));
		float stein = mix(0.95, smoothstep(breite - px * 0.5, breite + 0.006 + px * 0.5, d), clamp(0.05 / px, 0.0, 1.0));
		vec2 q = uv / (stein_m * 0.7) + z * 7.0;                          // jeder Stein zeigt einen anderen Ausschnitt
		vec2 q2 = uv.yx / (stein_m * 0.19) + z.yx * 3.0;                  // dieselbe Fläche noch einmal fein: Korn aus 1,5 m Augenhöhe
		float h = dot(texture(stein_albedo, q).rgb, vec3(0.35, 0.5, 0.15));
		float h2 = dot(texture(stein_albedo, q2).rgb, vec3(0.35, 0.5, 0.15));
		float korn = mix(0.5, vnoise(uv * 210.0) * 0.6 + vnoise(uv * 90.0 + 5.0) * 0.4, clamp(0.004 / px, 0.0, 1.0));
		float loch = smoothstep(0.76, 0.86, vnoise(uv * 41.0) * 0.7 + vnoise(uv * 13.0 + 9.0) * 0.3) * nah;
		col = mix(vec3(0.118, 0.102, 0.078), vec3(0.099, 0.092, 0.079), z.y) * mix(0.60, 1.42, clamp(h * 1.9, 0.0, 1.0)) * mix(1.0, mix(0.72, 1.30, clamp(h2 * 1.9, 0.0, 1.0)), nah)
			* mix(0.84, 1.16, z.x) * mix(0.80, 1.20, korn) * (1.0 - 0.55 * loch);
		float flechte = smoothstep(0.60, 0.68, vnoise(uv * 9.0) * 0.45 + vnoise(uv * 27.0) * 0.30 + mittel * 0.25) * mix(1.0, smoothstep(0.3, 0.6, vnoise(uv * 75.0)), nah);
		col = mix(col, vec3(0.165, 0.163, 0.124), flechte * 0.5);
		float erdig = smoothstep(0.50, 0.66, vnoise(uv * vec2(1.3, 3.1) + 11.0) * 0.55 + vnoise(uv * 8.0 + 3.0) * 0.25 + smoothstep(0.35, 1.1, uv.y) * 0.25) * smoothstep(0.25, 0.55, vnoise(uv * 33.0) * 0.6 + korn * 0.4 + 0.1);
		vec3 erde = mix(vec3(0.070, 0.052, 0.036), vec3(0.115, 0.082, 0.056), korn);
		col = mix(col, erde, erdig * 0.75);
		n = texture(stein_normal, q).xyz * 2.0 - 1.0;
		vec2 fein = texture(stein_normal, q2).yx * 2.0 - 1.0;
		n.xy = (n.xy * 0.8 + fein * 0.75 * nah) * (1.0 - 0.6 * erdig);
		n.xy += (vec2(korn, vnoise(uv * 210.0 + 60.0)) - 0.5) * 0.35 * clamp(0.004 / px, 0.0, 1.0);
		n.xy += vec2(x - a < b - x ? -1.0 : 1.0, 0.0) * (1.0 - smoothstep(breite, breite + 0.018, d)) * 0.5 * nah;
		rau = 0.90;
		ao = mix(0.55, 1.0, stein) * (1.0 - 0.3 * loch);
		col = mix(vec3(0.050, 0.039, 0.027), col, stein);
		// Büschel in Fugen und am Übergang zum Pflaster
		float horst = smoothstep(0.70, 0.80, vnoise(uv * 5.3 + 21.0) * 0.55 + vnoise(uv * 15.0) * 0.25 + smoothstep(0.55, 1.15, uv.y) * 0.22);
		gras = (1.0 - stein) * smoothstep(0.50, 0.62, vnoise(uv * vec2(3.0, 6.0) + 2.0)) + horst;
	} else {
		// Bruchsteine aus Granit und rötlichem Porphyr, vieleckig behauen und mit breiten erdigen Fugen gesetzt (Fotos vom Juli 2026):
		// jede Zelle ist ein Stein, der Abstand zur Fuge ist in Metern gerechnet
		vec2 p = (uv + (vec2(vnoise(uv * 7.0), vnoise(uv * 7.0 + 40.0)) - 0.5) * 0.06) / ZELLE;
		vec2 i0 = floor(p);
		vec2 f0 = p - i0;
		vec2 mg = vec2(0.0);
		vec2 mr = vec2(0.0);
		float best = 9.0;
		for (int y = -1; y <= 1; y++) {
			for (int x = -1; x <= 1; x++) {
				vec2 g = vec2(float(x), float(y));
				vec2 r = g + kopf(i0 + g) - f0;
				float d = dot(r, r);
				if (d < best) {
					best = d;
					mg = g;
					mr = r;
				}
			}
		}
		float weich = 0.0;                                                 // weiches Minimum der Kantenabstände: gerundete Ecken, dort klaffen die Fugen
		vec2 rn = vec2(0.0);                                               // Richtung zum Rand, zwischen den Kanten fließend
		for (int y = -1; y <= 1; y++) {
			for (int x = -1; x <= 1; x++) {
				vec2 g = mg + vec2(float(x), float(y));
				vec2 d = g + kopf(i0 + g) - f0 - mr;
				if (dot(d, d) > 1e-4) {
					vec2 m = normalize(d) / ZELLE;
					float a = dot(mr + 0.5 * d, normalize(d)) / length(m);
					float g2 = exp(-48.0 * a);
					weich += g2;
					rn += normalize(m) * g2;
				}
			}
		}
		float rand = -log(max(weich, 1e-6)) / 48.0 + 0.004;
		rn /= max(weich, 1e-6);
		vec2 z = hash22(i0 + mg + 17.0);
		vec2 z2 = hash22(i0 + mg + 91.0);
		// zum Gelände hin endet das Pflaster mit ganzen Steinen statt an einer geraden Linie
		float mitte_y = uv.y + mr.y * ZELLE.y;
		if (flaeche ? COLOR.g - mr.y * ZELLE.y * 0.5 < 0.05 + 0.13 * z.y : mitte_y > 2.62 + 0.30 * z.y) {
			discard;
		}
		// Fugen von knapp einem bis gut vier Zentimetern, dazu Stellen, an denen Erde über den Steinen liegt (Foto vom 12. Juli 2026)
		float fuge = 0.002 + 0.010 * mittel + 0.016 * z2.x * z2.x + 0.010 * vnoise(uv * 8.0 + 31.0) + 0.05 * smoothstep(0.66, 0.84, vnoise(uv * 1.7 + 70.0) * 0.6 + vnoise(uv * 6.0) * 0.4);
		float schaerfe = clamp(0.05 / px, 0.0, 1.0);
		float stein = mix(0.78, smoothstep(fuge - px * 0.5, fuge + 0.008 + px * 0.5, rand), schaerfe);
		vec2 q = uv / (stein_m * 0.6) + z * 7.0;                            // jeder Stein zeigt einen anderen Ausschnitt
		float h = dot(texture(stein_albedo, q).rgb, vec3(0.35, 0.5, 0.15));
		vec3 grau = mix(vec3(0.150, 0.144, 0.132), vec3(0.176, 0.160, 0.136), z2.y);
		col = mix(grau, vec3(0.142, 0.115, 0.103), smoothstep(0.70, 0.82, z.x) * schaerfe + 0.24 * (1.0 - schaerfe));
		col *= mix(0.62, 1.38, clamp(h * 1.9, 0.0, 1.0)) * mix(1.0, mix(0.74, 1.22, z.y), schaerfe) * mix(1.06, 0.84, smoothstep(0.4, 0.7, gross));
		// Fuge: Erde mit Splitt, dicht am Stein dunkler
		vec3 erde = vec3(0.046, 0.032, 0.023) * (0.7 + 0.7 * mix(0.5, vnoise(uv * 60.0), clamp(0.008 / px, 0.0, 1.0))) * mix(1.15, 0.8, mittel);
		col = mix(erde, col, stein);
		n = texture(stein_normal, q).xyz * 2.0 - 1.0;
		n.xy = vec2(n.x, flaeche ? n.y : -n.y) * mix(0.35, 1.0, stein);
		n.xy += rn * vec2(1.0, flaeche ? -1.0 : 1.0) * (1.0 - smoothstep(fuge, fuge + 0.055, rand)) * smoothstep(fuge - 0.004, fuge + 0.010, rand) * 0.60 * nah;      // runde Kopfkanten, in der Fuge eben
		float grob = mix(0.5, vnoise(uv * 34.0) * 0.6 + vnoise(uv * 88.0 + 5.0) * 0.4, nah);      // grob gespaltene Köpfe
		col *= mix(1.0, mix(0.80, 1.18, grob), stein);
		n.xy += (vec2(grob, vnoise(uv * 34.0 + 60.0) * 0.6 + vnoise(uv * 88.0 + 65.0) * 0.4) - 0.5) * 0.50 * stein * nah;
		n.xy += (z2 - 0.5) * 0.12 * stein * nah;                                    // jeder Stein sitzt etwas schief
		rau = mix(0.95, 0.80, stein);
		ao = mix(0.45, 1.0, stein);
		float saum = 1.0 - smoothstep(1.2, 2.0, uv.y);                      // Bewuchs am Übergang zu den Kantensteinen
		float moos = smoothstep(0.44, 0.60, mittel * 0.7 + gross * 0.3);
		float horst = smoothstep(0.66, 0.78, vnoise(uv * 4.6 + 3.0) * 0.55 + vnoise(uv * 13.0) * 0.25 + mittel * 0.25);          // einzelne Büschel, auch über die Steinkante
		gras = (1.0 - stein) * mix(0.15, 0.85, moos) * smoothstep(0.35, 0.6, vnoise(uv * 5.0 + 60.0)) + horst * (1.0 - 0.7 * stein * nah)
			+ saum * smoothstep(0.60, 0.74, vnoise(uv * 5.0) * 0.5 + mittel * 0.55);
	}
	// feine Muster blenden aus, bevor sie kleiner als ein Bildpunkt werden
	float halme = mix(0.5, vnoise(uv * vec2(70.0, 48.0)) * 0.55 + vnoise(uv * vec2(150.0, 95.0) + 7.0) * 0.45, clamp(0.007 / px, 0.0, 1.0));
	gras = mix(kante ? 0.05 : 0.07, clamp(gras * mix(smoothstep(0.10, 0.45, halme), smoothstep(0.42, 0.56, halme), nah), 0.0, 1.0), clamp(0.10 / px, 0.0, 1.0)) * smoothstep(1.2, 2.0, hoehe);
	col = mix(col, mix(vec3(0.030, 0.052, 0.012), vec3(0.085, 0.120, 0.030), halme) * mix(0.8, 1.2, gross), gras * 0.9);
	// Hochwassersaum: Schlick und Algen dicht über dem Wasserspiegel
	float saum = 1.0 - smoothstep(0.5, 2.2, hoehe + (mittel - 0.5) * 0.9);
	col = mix(col, vec3(0.13, 0.115, 0.085), saum * 0.35);
	float alge = 1.0 - smoothstep(0.15, 0.9, hoehe + (mittel - 0.5) * 0.5);
	col = mix(col, vec3(0.034, 0.048, 0.018), alge * 0.75);
	float w = wetness;
	float lache = smoothstep(0.55, 0.66, gross + (0.8 - ao) * 0.25) * w * (1.0 - gras);
	col *= mix(1.0, 0.58, w * (1.0 - gras * 0.5));
	ALBEDO = col;
	ROUGHNESS = mix(mix(rau, 0.30, w * 0.75), 0.05, lache);
	SPECULAR = mix(0.35, 0.2, gras);
	n.xy += (vec2(halme, vnoise(uv * vec2(90.0, 60.0) + 20.0)) - 0.5) * gras * nah;
	n.xy *= mix(1.0, 0.12, lache) * min(1.0, 0.72 / max(length(n.xy), 1e-3));      // steiler als 45 Grad würde schwarz
	NORMAL_MAP = vec3(clamp(n.xy * 0.5 + 0.5, 0.0, 1.0), 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	AO = mix(ao, 1.0, 0.2) * COLOR.r;
}
