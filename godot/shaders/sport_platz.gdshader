shader_type spatial;
render_mode cull_back;
// Beläge der Sportplätze mit Linien (sport_feld.gd). Naturrasen nimmt dieselbe Rasenschicht wie die Wiesen, damit der Platz zur Umgebung gehört.
//   UV   Lage im Feld in Metern ab Mitte (x längs, y quer), UV2 halbe Länge und Breite zwischen den Linien
//   COLOR.rgb Farbe (sRGB) für Kunststoff und Asphalt, COLOR.a = (Belag + 8 * Linienart) / 63
//   Belag 0 Naturrasen, 1 Kunstrasen, 2 rote Asche, 3 Schotter und Splitt, 4 Kunststoff, 5 Asphalt und Beton, 6 Sand
//   Linien 0 keine, 1 Großfeld, 2 Kleinfeld, 3 Rundbahn (UV = Strecke und Abstand vom Innenrand, UV2.x = Zahl der Bahnen), 4 Basketball, 5 außen und Mitte,
//          6 Handball
global uniform float wetness;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 v_w;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float strich(float d, float halb, float fw) {
	return clamp((halb - abs(d)) / fw + 0.5, 0.0, 1.0) * min(1.0, 2.0 * halb / fw);
}

float linien(vec2 p, vec2 h, int art, float fw) {
	if (art == 3) {
		float k = clamp(round(p.y / 1.22), 0.0, h.x);
		return strich(p.y - k * 1.22, 0.025, fw);
	}
	vec2 q = abs(p);
	if (art == 4 || art == 5) { h -= 0.45; }           // Der Belag reicht über die Linien hinaus
	float b = art == 1 ? 0.06 : 0.045;
	float in_x = step(q.x, h.x + b);
	float in_y = step(q.y, h.y + b);
	float l = max(strich(q.x - h.x, b, fw) * in_y, strich(q.y - h.y, b, fw) * in_x);
	if (art == 5) { return max(l, strich(p.x, b, fw) * in_y); }
	l = max(l, strich(p.x, b, fw) * in_y);
	float x = h.x - q.x;                  // Abstand von der Torlinie ins Feld
	if (art == 1) {
		l = max(l, strich(length(p) - 9.15, b, fw));
		l = max(l, clamp((0.15 - length(p)) / fw + 0.5, 0.0, 1.0));
		float r = max(strich(x - 16.5, b, fw) * step(q.y, 20.16 + b), strich(q.y - 20.16, b, fw) * step(x, 16.5 + b) * step(0.0, x));
		r = max(r, max(strich(x - 5.5, b, fw) * step(q.y, 9.16 + b), strich(q.y - 9.16, b, fw) * step(x, 5.5 + b) * step(0.0, x)));
		vec2 e = vec2(x - 11.0, q.y);
		r = max(r, clamp((0.12 - length(e)) / fw + 0.5, 0.0, 1.0));
		r = max(r, strich(length(e) - 9.15, b, fw) * step(16.5, x));
		vec2 k = h - q;
		r = max(r, strich(length(k) - 1.0, b, fw) * step(0.0, k.x) * step(0.0, k.y));
		l = max(l, r);
	} else if (art == 6) {
		// Torraum 6 m und Freiwurflinie 9 m: Bögen um die Pfosten, dazwischen 3 m gerade. Siebenmeterstrich
		vec2 e = vec2(x, max(q.y - 1.5, 0.0));
		float weit = length(e);
		float lauf = q.y < 1.5 ? q.y : 1.5 + atan(e.y, max(e.x, 1e-3)) * 9.0;
		float k = strich(weit - 6.0, b, fw);
		k = max(k, strich(weit - 9.0, b, fw) * mix(step(fract(lauf / 0.3), 0.5), 0.5, smoothstep(0.05, 0.2, fw)));
		k = max(k, strich(x - 7.0, b, fw) * step(q.y, 0.5));
		l = max(l, k * step(0.0, x) * in_y);
	} else if (art == 4) {
		// Regelmaße, auf kleinen Plätzen im Verhältnis kleiner
		float m = min(1.0, min(h.x / 14.0, h.y / 7.5));
		l = max(l, strich(length(p) - 1.8 * m, b, fw));
		float k = max(strich(x - 5.8 * m, b, fw) * step(q.y, 2.45 * m + b), strich(q.y - 2.45 * m, b, fw) * step(x, 5.8 * m + b) * step(0.0, x));
		k = max(k, strich(length(vec2(x - 5.8 * m, q.y)) - 1.8 * m, b, fw) * step(5.8 * m, x));
		float g = x - 1.575 * m;
		k = max(k, strich(length(vec2(g, q.y)) - 6.75 * m, b, fw) * step(1.41 * m, g));
		k = max(k, strich(q.y - 6.6 * m, b, fw) * step(g, 1.41 * m) * step(0.0, x));
		l = max(l, k);
	} else {
		float m = clamp(h.y * 0.30, 3.0, 7.0);
		float t = clamp(h.x * 0.32, 6.0, 12.0);
		float w = min(t + 4.0, h.y * 0.75);
		l = max(l, strich(length(p) - m, b, fw));
		l = max(l, max(strich(x - t, b, fw) * step(q.y, w + b), strich(q.y - w, b, fw) * step(x, t + b) * step(0.0, x)));
		l = max(l, clamp((0.10 - length(vec2(x - t * 0.75, q.y))) / fw + 0.5, 0.0, 1.0));
	}
	return l;
}

void fragment() {
	int z = int(COLOR.a * 63.0 + 0.5);
	int art = z % 8;
	int li = z / 8;
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	float d = distance(v_w, CAMERA_POSITION_WORLD);
	float fw = max(max(fwidth(UV.x), fwidth(UV.y)), 1e-4);
	float n4 = texture(noise_tex, v_w.xz * 0.23 + 0.71).r;
	float n21 = texture(noise_tex, v_w.xz * 0.047 + 0.3).r;
	float korn = texture(noise_tex, v_w.xz * 2.7).r;
	vec2 q = abs(UV);
	vec2 h = UV2;
	float rau = 0.95;
	float deck = 0.0;
	float glanz = 0.2;
	// Abnutzung: vor den Toren, am Strafstoßpunkt, im Mittelkreis und längs der Seitenlinie des Schiedsrichterassistenten
	float x = h.x - q.x;
	float tor = exp(-pow(max(x - 0.5, 0.0) / 3.2, 2.0) - pow(q.y / 3.6, 2.0));
	float punkt = exp(-dot(vec2(x - 11.0, q.y), vec2(x - 11.0, q.y)) / 2.2);
	float mitte = exp(-dot(UV, UV) / 9.0);
	float trag = clamp(tor + 0.6 * punkt * step(30.0, h.x) + 0.45 * mitte, 0.0, 1.0);
	trag *= li < 3 ? 1.0 : 0.0;
	if (art == 0) {
		vec3 at = vec3(v_w.xz / 2.0, 6.0);
		vec3 a = texture(albedo_arr, at).rgb;
		float hh = texture(rh_arr, at).g;
		a = mix(a, textureLod(albedo_arr, vec3(0.5, 0.5, 6.0), 12.0).rgb, smoothstep(10.0, 45.0, d));
		a *= mix(mix(0.42, 1.34, smoothstep(0.15, 0.85, hh)), 0.92, smoothstep(8.0, 35.0, d));
		a *= mix(0.84, 1.0, n4) * mix(0.88, 1.03, n21);
		c = a * vec3(0.95, 1.11, 1.58);              // Farbton wie die Wiesen daneben, im Bild abgeglichen
		// Mähstreifen 5,5 m: Die gewalzten Halme werfen das Licht je nach Fahrtrichtung verschieden zurück, bei hellen Platzwarten deutlicher
		if (h.x > 40.0) {
			float s = UV.x / 5.5;
			float streif = smoothstep(-0.06, 0.06, abs(fract(s * 0.5) - 0.5) - 0.25);
			float drin = step(q.x, h.x + 2.0) * step(q.y, h.y + 2.0);
			c *= 1.0 + (streif - 0.5) * 0.26 * drin;
		}
		// kahle Stellen: Erde mit Resten von Gras
		float kahl = smoothstep(0.62, 0.95, trag * 0.95 + (n4 - 0.5) * 0.55 + (korn - 0.5) * 0.25);
		c = mix(c, vec3(0.135, 0.098, 0.062) * (0.8 + 0.4 * korn), kahl * 0.85);
		c = mix(c, c * vec3(1.18, 1.08, 0.85), smoothstep(0.25, 0.7, trag) * 0.5);
		deck = 0.72 * (0.55 + 0.45 * smoothstep(0.25, 0.6, korn)) * (1.0 - 0.7 * kahl);      // Kreide liegt auf den Halmen, dazwischen scheint Grün
	} else if (art == 1) {
		// Kunstrasen: 4 m breite Bahnen, feine Halme mit etwas Glanz, Gummigranulat als dunkle Körnung
		float bahn = fract(sin(floor(UV.x / 4.0) * 12.9898) * 43758.5453);
		float nah = 1.0 - smoothstep(0.004, 0.03, fw);
		c = vec3(0.029, 0.063, 0.025) * (0.93 + 0.14 * bahn) * (0.84 + 0.30 * n21);
		c *= mix(1.0, 0.62 + 0.76 * korn, nah * 0.8);
		c = mix(c, vec3(0.052, 0.072, 0.040), trag * 0.45);
		rau = 0.78;
		glanz = 0.3;
		deck = 0.92;
	} else if (art == 2) {
		c = vec3(0.33, 0.135, 0.085) * (0.84 + 0.26 * n21) * (0.88 + 0.24 * korn);
		c = mix(c, c * 0.78, trag * 0.5);
		deck = 0.55 * (0.4 + 0.6 * smoothstep(0.3, 0.6, n4));
	} else if (art == 3) {
		c = vec3(0.30, 0.275, 0.235) * (0.82 + 0.30 * n21) * (0.80 + 0.40 * korn);
		deck = 0.35 * smoothstep(0.3, 0.6, n4);
	} else if (art == 4) {
		// Die Farben stammen aus dem Luftbild, dort ist besonnter Belag heller als sein Rückstrahlwert
		c *= 0.58 * (0.90 + 0.16 * n21) * (0.90 + 0.20 * korn);
		c = mix(c, c * 0.86 + 0.012, trag * 0.5);
		rau = 0.82;
		deck = 0.9;
	} else if (art == 5) {
		c *= (0.86 + 0.24 * n21) * (0.86 + 0.28 * korn);
		rau = 0.88;
		deck = 0.75;
	} else {
		c = vec3(0.36, 0.30, 0.205) * (0.88 + 0.20 * n21) * (0.90 + 0.20 * korn);
	}
	if (li > 0) {
		float l = linien(UV, h, li, fw);
		c = mix(c, vec3(0.62, 0.62, 0.60), l * deck);
	}
	float nass = wetness;
	ALBEDO = c * mix(1.0, art < 2 ? 0.82 : (art == 4 ? 0.72 : 0.62), nass);
	// Auf Asphalt stehen bei Regen flache Pfützen. Kunststoffbelag lässt das Wasser durch und glänzt nur matt
	float pfuetze = art == 5 ? smoothstep(0.58, 0.72, n21 * 0.8 + n4 * 0.2) : 0.0;
	ROUGHNESS = mix(rau, mix(art < 2 ? 0.6 : 0.42, 0.06, pfuetze), nass);
	SPECULAR = mix(glanz, 0.5, nass * pfuetze);
}
