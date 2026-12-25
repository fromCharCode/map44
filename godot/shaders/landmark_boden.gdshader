shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Bodenflächen im Zwingerhof und im Großen Schlosshof: Splitt, Sandsteinplatten, Rasengrund. Die Textur liefert nur die Struktur, der Farbton ist
// vorgegeben (roter Splitt gibt es in den freien Texturen nicht). UV in Metern, waagerechte Flächen.
// Eckpunktfarbe B: Anteil der angestrahlten Wände am Blickfeld des Bodens (schloss_hof.py, hofboden), nur mit streulicht > 0 benutzt.

global uniform float wetness;

uniform sampler2D struktur : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normalen : filter_linear_mipmap_anisotropic, repeat_enable;                   // nur XY (BC5)
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.24, 0.15, 0.11);          // linear
uniform float mittel = 0.21;                          // mittlere Leuchtdichte der Textur
uniform float kachel = 1.6;                           // Meter je Texturkachel
uniform float buntheit = 0.35;                        // Anteil der eigenen Farbe der Textur
uniform float relief = 1.0;
uniform float rau = 0.95;
uniform float zweit = 0.5;                            // zweite, gedrehte Lage gegen sichtbare Wiederholung (0 bei Platten)
uniform float hart = 1.0;                             // 1 fester Belag mit Pfützen, 0 Erde und Rasen
uniform float streulicht = 0.0;                       // nachts von den angestrahlten Wänden zurückgeworfenes Licht
uniform float flut = 0.0;                             // Anstrahlung 0..1 (Landmarks.set_night)
uniform vec3 flut_farbe : source_color = vec3(1.0, 0.69, 0.39);      // wie landmark_stone.gdshader

float zufall(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Tropfenringe in Pfützen, gleiche Formel wie in terrain.gdshader
vec2 ringe(vec2 p, float t) {
	vec2 g = vec2(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 q = p * (k == 0 ? 3.1 : 4.7) + float(k) * 17.3;
		vec2 c = floor(q);
		float r0 = zufall(c + float(k) * 7.0);
		float ph = t * (1.1 + 0.5 * r0) + r0 * 7.0;
		vec2 m = 0.3 + 0.4 * vec2(zufall(c + floor(ph)), zufall(c.yx + floor(ph) + 3.0));
		vec2 d = fract(q) - m;
		float l = length(d);
		float a = fract(ph);
		float w = l - a * 0.42;
		g += d / max(l, 0.01) * sin(w * 62.0) * exp(-w * w * 320.0) * (1.0 - a) * step(l, 0.5);
	}
	return g;
}

void fragment() {
	vec2 p = UV / kachel;
	vec3 t = texture(struktur, p).rgb;
	vec2 q = mat2(vec2(0.819, 0.574), vec2(-0.574, 0.819)) * p * 0.73 + 0.31;
	float w1 = texture(noise_tex, UV * 0.031).r;
	float w2 = texture(noise_tex, UV * 0.19 + 0.4).r;
	if (zweit > 0.0) {
		t = mix(t, texture(struktur, q).rgb, smoothstep(0.35, 0.65, w2) * zweit * 2.0 * 0.5);
	}
	float l = dot(t, vec3(0.2126, 0.7152, 0.0722));
	vec3 c = mix(farbe * (l / mittel), t * (dot(farbe, vec3(0.2126, 0.7152, 0.0722)) / mittel), buntheit);
	// begangene und ausgewaschene Stellen
	c *= 0.84 + 0.34 * w1 + 0.16 * (w2 - 0.5);
	vec2 n = (texture(normalen, p).xy * 2.0 - 1.0) * relief;
	float r = rau;
	// Nässe wie auf den Belägen der Stadt (terrain.gdshader): Film dunkelt ab und glättet, Pfützen stehen in den Senken und ziehen
	// sich beim Abtrocknen dorthin zurück. Sonst fiele der Hof bei Regen aus dem Bild
	if (wetness > 0.01) {
		float n21 = texture(noise_tex, UV / 21.0).r;
		float n4 = texture(noise_tex, UV / 4.3 + 0.27).r;
		float korn = clamp(l / mittel - 0.5, 0.0, 1.0);
		float trocken = 0.35 + 0.35 * (korn - 0.5) + 0.5 * (n4 - 0.5) + 0.4 * (n21 - 0.5);
		float film = smoothstep(trocken - 0.3, trocken + 0.25, wetness * 1.15) * mix(0.75, 1.0, hart);
		c *= 1.0 - mix(0.38, 0.70, clamp(rau * 1.3 - 0.25, 0.0, 1.0)) * film;
		r = mix(r, mix(0.62, 0.36, hart), film);
		float pegel = (n21 - 0.5) * 1.3 + (n4 - 0.5) * 0.22 - 0.02 + (0.5 - korn) * 0.035;
		float ab = mix(0.60, 0.27, smoothstep(0.25, 1.0, wetness));
		float saum = smoothstep(ab - 0.20, ab + 0.01, pegel) * hart;
		float weich = fwidth(pegel);
		float pf = smoothstep(ab - max(0.012, weich), ab + max(0.03, weich), pegel) * hart;
		c *= (1.0 - 0.14 * saum) * (1.0 - 0.10 * pf);
		r = mix(mix(r, 0.17, saum * saum * 0.85), 0.02, pf);
		n *= (1.0 - 0.65 * saum) * (1.0 - pf);
		float dist = length(VERTEX);
		if (dist < 22.0 && wetness > 0.85) {
			n += ringe(UV, TIME) * smoothstep(0.85, 1.0, wetness) * (1.0 - smoothstep(10.0, 22.0, dist)) * (0.05 + 0.20 * pf) * hart;
		}
	}
	ALBEDO = c;
	ROUGHNESS = clamp(r, 0.02, 1.0);
	SPECULAR = 0.27;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x, 1.0, -n.y)), 0.0)).xyz);
	if (streulicht > 0.0 && flut > 0.001) {
		EMISSION = c * flut_farbe * (COLOR.b * streulicht * flut);
	}
}
