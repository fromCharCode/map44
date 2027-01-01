shader_type spatial;
render_mode ambient_light_disabled, cull_back;
// Innenräume der Sporthallen (Eisarena, Ballsporthalle) in einem Werkstoff. Das Lampenlicht steckt vorausgerechnet in UV2.x, der offene Himmel zählt innen
// nicht mit, sonst leuchteten die Ränge am Tag blau. Nur die Sonne fällt durch offene Türen herein.
//   COLOR.rgb Farbe (sRGB), COLOR.a Bauart/31, UV in Metern
//   0 Lack, 1 Eis, 2 Hallenboden aus Glas, 3 Beton, 4 Trapezblech, 5 waagerecht profiliertes Blech, 6 Leuchte, 7 Anzeigetafel, 8 Holz, 9 Gummiboden,
//   10 Lochplatten, 11 Leuchtband, 12 verglaste Loge, 13 Putzwand, 14 Kunststoff, 15 Metall
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float raum = 0.5;            // Helligkeit der Lampen nach Tageszeit (sporthallen.gd)

varying vec3 ort;                    // Lage und Blick in Hallenachsen, für Spiegelungen der Deckenlampen
varying vec3 auge;
varying vec3 nor;

void vertex() {
	ort = VERTEX;
	nor = NORMAL;
	auge = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
}

float strich(float d, float halb, float fw) {      // Linie der halben Breite, bei großer Entfernung dünner statt treppig
	return clamp((halb - abs(d)) / fw + 0.5, 0.0, 1.0) * min(1.0, 2.0 * halb / fw);
}

float ring(vec2 p, float r, float halb, float fw) {
	return strich(length(p) - r, halb, fw);
}

float scheibe(vec2 p, float r, float fw) {
	return clamp((r - length(p)) / fw + 0.5, 0.0, 1.0);
}

vec4 eis_linien(vec2 p, float fw) {      // Maße nach den Regeln der IIHF, p.x quer, p.y längs ab Feldmitte
	vec3 rot = vec3(0.42, 0.035, 0.05);
	vec3 blau = vec3(0.03, 0.10, 0.42);
	vec4 a = vec4(0.0);
	vec2 q = abs(p);
	float l = strich(q.y - 7.5, 0.15, fw);
	a = mix(a, vec4(blau, 1.0), l);
	l = strich(p.y, 0.15, fw);
	a = mix(a, vec4(rot, 1.0), l);
	l = strich(q.y - 26.0, 0.025, fw);
	a = mix(a, vec4(rot, 1.0), l * step(q.x, 14.9));
	a = mix(a, vec4(blau, 1.0), ring(p, 4.5, 0.025, fw));
	a = mix(a, vec4(blau, 1.0), scheibe(p, 0.15, fw));
	vec2 e = vec2(q.x - 7.0, q.y - 20.0);
	a = mix(a, vec4(rot, 1.0), ring(e, 4.5, 0.025, fw));
	a = mix(a, vec4(rot, 1.0), scheibe(e, 0.30, fw));
	a = mix(a, vec4(rot, 1.0), scheibe(vec2(q.x - 7.0, q.y - 6.0), 0.30, fw));
	// Torraum hellblau mit rotem Rand
	vec2 t = vec2(p.x, 26.0 - q.y);
	float drin = scheibe(t, 1.80, fw) * step(0.0, t.y);
	a = mix(a, vec4(0.20, 0.45, 0.78, 1.0), drin * 0.85);
	a = mix(a, vec4(rot, 1.0), ring(t, 1.80, 0.025, fw) * step(0.0, t.y));
	return a;
}

float hand_linien(vec2 p, float fw, out float gestrichelt) {      // Handballfeld 40 x 20 m, p.x quer, p.y längs ab Feldmitte
	vec2 q = abs(p);
	float l = strich(q.x - 9.975, 0.025, fw) * step(q.y, 20.0);
	l = max(l, strich(q.y - 19.975, 0.025, fw) * step(q.x, 10.0));
	l = max(l, strich(p.y, 0.025, fw) * step(q.x, 10.0));
	// Torraumlinie 6 m und Freiwurflinie 9 m: Viertelkreise um die Pfosten, dazwischen 3 m gerade
	vec2 t = vec2(max(q.x - 1.5, 0.0), 20.0 - q.y);
	float w = step(0.0, t.y);
	l = max(l, strich(length(t) - 5.975, 0.025, fw) * w);
	l = max(l, strich(t.y - 7.0, 0.025, fw) * step(q.x, 0.5));
	l = max(l, strich(t.y - 4.0, 0.025, fw) * step(q.x, 0.075));
	float weg = q.x < 1.5 ? q.x : 1.5 + atan(t.x, max(t.y, 1e-3)) * 9.0;
	gestrichelt = strich(length(t) - 8.975, 0.025, fw) * w * step(fract(weg / 0.30), 0.5) * step(q.x, 9.95);
	return l;
}

float ziffer(vec2 p, int z) {      // Siebensegmentanzeige, p 0..1
	int an[10] = int[10](119, 36, 93, 109, 46, 107, 123, 37, 127, 111);
	int b = an[clamp(z, 0, 9)];
	vec2 q = vec2(p.x, p.y);
	float d = 0.075;
	float aus = 0.0;
	bool w = q.x > 0.16 && q.x < 0.84;
	if ((b & 1) != 0 && w && abs(q.y - 0.92) < d) { aus = 1.0; }
	if ((b & 8) != 0 && w && abs(q.y - 0.50) < d) { aus = 1.0; }
	if ((b & 64) != 0 && w && abs(q.y - 0.08) < d) { aus = 1.0; }
	bool o = q.y > 0.56 && q.y < 0.90;
	bool u = q.y > 0.10 && q.y < 0.44;
	if ((b & 2) != 0 && o && abs(q.x - 0.10) < d * 1.3) { aus = 1.0; }
	if ((b & 4) != 0 && o && abs(q.x - 0.90) < d * 1.3) { aus = 1.0; }
	if ((b & 16) != 0 && u && abs(q.x - 0.10) < d * 1.3) { aus = 1.0; }
	if ((b & 32) != 0 && u && abs(q.x - 0.90) < d * 1.3) { aus = 1.0; }
	return aus;
}

float zelle(vec2 uv, vec2 ecke, vec2 groesse, int z) {
	vec2 p = (uv - ecke) / groesse;
	return (p.x > 0.0 && p.x < 1.0 && p.y > 0.0 && p.y < 1.0) ? ziffer(p, z) : 0.0;
}

vec3 tafel(vec2 uv) {      // Anzeige vor dem Anpfiff: Uhr 20:00, Stand 0 : 0
	vec3 c = mix(vec3(0.004, 0.012, 0.05), vec3(0.01, 0.05, 0.19), uv.y);
	vec2 g = vec2(0.075, 0.26);
	float uhr = zelle(uv, vec2(0.30, 0.62), g, 2) + zelle(uv, vec2(0.40, 0.62), g, 0) + zelle(uv, vec2(0.53, 0.62), g, 0) + zelle(uv, vec2(0.63, 0.62), g, 0);
	uhr += (abs(uv.x - 0.5025) < 0.007 && (abs(uv.y - 0.69) < 0.016 || abs(uv.y - 0.81) < 0.016)) ? 1.0 : 0.0;
	vec2 h = vec2(0.11, 0.34);
	float stand = zelle(uv, vec2(0.17, 0.14), h, 0) + zelle(uv, vec2(0.72, 0.14), h, 0);
	float dritt = zelle(uv, vec2(0.475, 0.20), vec2(0.05, 0.18), 1);
	c = mix(c, vec3(0.95, 0.70, 0.12), min(uhr, 1.0));
	c = mix(c, vec3(0.90, 0.93, 1.0), min(stand, 1.0));
	c = mix(c, vec3(0.15, 0.75, 0.35), dritt);
	c = mix(c, vec3(0.10, 0.22, 0.55), step(abs(uv.y - 0.555), 0.006));
	return c;
}

float lampen(vec3 o, vec3 r, float hoehe, vec2 raster, vec2 mitte, vec2 halb, vec2 grenze, float weich) {
	// Spiegelbild der Deckenlampen: Schnitt des gespiegelten Blicks mit der Lampenebene
	float t = (hoehe - o.y) / max(r.y, 0.02);
	vec2 p = o.xz + r.xz * t - mitte;
	vec2 z = floor(p / raster + 0.5);
	vec2 d = abs(p - z * raster) - halb;
	// Auf fast glattem Boden zieht sich ein Spiegelbild zum Betrachter hin in die Länge
	vec2 w = weich * t * (1.0 + 5.0 * abs(normalize(r.xz + vec2(1e-4)))) + 0.02;
	float f = (1.0 - smoothstep(-w.x, w.x, d.x)) * (1.0 - smoothstep(-w.y, w.y, d.y));
	vec2 an = 1.0 - smoothstep(-w - 1.0, w, abs(p) - grenze);      // weicher Rand, sonst endet das Lampenfeld im Boden mit einer Kante
	float klein = min(1.0, (halb.x + w.x) / w.x * 0.5) * min(1.0, (halb.y + w.y) / w.y * 0.5);      // unscharfe Lampen verteilen ihr Licht
	return f * an.x * an.y * clamp(klein, 0.0, 1.0);
}

void fragment() {
	int art = int(COLOR.a * 31.0 + 0.5);
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	float l = UV2.x;
	vec2 fw = max(fwidth(UV), vec2(1e-5));
	float f1 = max(fw.x, fw.y);
	float nah = 1.0 - smoothstep(0.004, 0.02, f1);
	float gross = texture(noise_tex, UV * 0.021).r;
	float fein = texture(noise_tex, UV * 0.31 + 0.37).r;
	float rau = 0.55;
	float metall = 0.0;
	float glanz = 0.5;
	vec3 selbst = vec3(0.0);
	vec3 v = normalize(ort - auge);
	if (art == 1) {
		float kratz = texture(noise_tex, vec2(UV.x * 0.9 + UV.y * 0.35, UV.y * 0.06)).r + texture(noise_tex, vec2(UV.x * 0.05, UV.y * 0.8 - UV.x * 0.3)).r;
		vec4 li = eis_linien(UV, f1);
		c = mix(c * (0.90 + 0.10 * gross), li.rgb, li.a * 0.86);
		c *= 0.965 + 0.05 * kratz;
		rau = 0.10 + 0.10 * smoothstep(0.7, 1.4, kratz);
		vec3 r = vec3(v.x, -v.y, v.z);
		r.xz += (vec2(fein, texture(noise_tex, UV * 0.27).r) - 0.5) * 0.02;
		float fres = 0.022 + 0.978 * pow(clamp(1.0 + v.y, 0.0, 1.0), 5.0);
		selbst = vec3(1.0, 0.985, 0.96) * (lampen(ort, normalize(r), 13.0, vec2(6.4, 6.93), vec2(3.2, 26.0), vec2(0.6, 0.19), vec2(16.5, 29.0), rau * 0.32) * 5.0 + 0.10) * fres;
	} else if (art == 2) {
		float strichel;
		float li = hand_linien(UV, f1, strichel);
		c *= 0.92 + 0.16 * gross;
		rau = 0.16;
		vec3 r = vec3(v.x, -v.y, v.z);
		float fres = 0.04 + 0.96 * pow(clamp(1.0 + v.y, 0.0, 1.0), 5.0);
		selbst = vec3(1.0, 0.985, 0.96) * (lampen(ort, normalize(r), 10.6, vec2(6.15, 4.4), vec2(10.8, -13.5), vec2(0.7, 0.16), vec2(17.0, 20.0), 0.055) * 2.4 + 0.05) * fres;
		selbst += vec3(0.92, 0.97, 1.0) * max(li, strichel) * 0.75;
	} else if (art == 3) {
		c *= mix(1.0, 0.80 + 0.40 * gross, 0.55) * (0.95 + 0.10 * fein);
		rau = 0.80;
		if (abs(nor.y) < 0.5 && COLOR.r > 0.565) {
			// Sichtbeton der Wände: Schaltafeln 2,5 x 1,25 m mit Fugen und Ankerlöchern, jede Tafel etwas anders im Ton. Stufen und Stützen sind
			// im Modell etwas dunkler und bleiben glatt, sonst sähen die Fugen dort wie Risse aus
			vec2 mass = vec2(2.5, 1.25);
			vec2 p = vec2(dot(ort, normalize(vec3(-nor.z, 0.0, nor.x))), ort.y);
			float fp = max(max(fwidth(p.x), fwidth(p.y)), 1e-4);
			vec2 m = fract(p / mass) - 0.5;
			vec2 rand = (0.5 - abs(m)) * mass;
			float fuge = max(strich(rand.x, 0.008, fp), strich(rand.y, 0.008, fp));
			vec2 nr = floor(p / mass);
			c *= 0.94 + 0.12 * fract(sin(dot(nr, vec2(12.99, 78.23))) * 437.58);
			fuge = max(fuge, scheibe(abs(m) * mass - vec2(0.85, 0.32), 0.016, fp) * (1.0 - smoothstep(0.01, 0.03, fp)));
			c *= 1.0 - 0.42 * fuge;
		}
	} else if (art == 4 || art == 5) {
		// Profilblech: Sicken senkrecht zur Laufrichtung, die Flanken drehen die Normale
		float x = art == 4 ? UV.y / 0.28 : UV.y / 0.20;
		float w = art == 4 ? fw.y / 0.28 : fw.y / 0.20;
		float s = fract(x);
		float an = 1.0 - smoothstep(0.12, 0.45, w);
		float hell = smoothstep(0.05, 0.16, s) * (1.0 - smoothstep(0.50, 0.62, s));
		c *= mix(0.86, mix(0.66, 1.04, hell), an);
		rau = 0.45;
		c *= 0.93 + 0.14 * gross;
	} else if (art == 6) {
		selbst = c * l * 1.7;
		c = vec3(0.0);
		l = 0.0;
	} else if (art == 7) {
		vec2 pix = fract(UV * vec2(240.0, 135.0));
		selbst = tafel(UV) * 0.75 * mix(1.0, 0.7 + 0.6 * step(0.2, pix.x) * step(0.2, pix.y), 1.0 - smoothstep(0.0015, 0.004, f1));
		c = vec3(0.01);
		rau = 0.35;
	} else if (art == 8) {
		float m = texture(noise_tex, vec2(UV.x * 0.05, UV.y * 1.4)).r;
		c *= 0.80 + 0.34 * m;
		rau = 0.42;
	} else if (art == 9) {
		float k = texture(noise_tex, UV * 3.1).r;
		c *= 0.90 + 0.12 * gross + 0.35 * nah * smoothstep(0.62, 0.70, k);
		rau = 0.62;
	} else if (art == 10) {
		vec2 g = fract(UV / 0.6);
		vec2 e = (0.5 - abs(g - 0.5)) * 0.6;
		c *= 1.0 - 0.35 * (1.0 - smoothstep(0.004, 0.004 + f1, min(e.x, e.y))) * min(1.0, 0.012 / f1);
		vec2 p = fract(UV / 0.05) - 0.5;
		c *= 1.0 - 0.45 * nah * (1.0 - smoothstep(0.16, 0.24, length(p)));
		rau = 0.85;
	} else if (art == 11) {
		float s = 0.55 + 0.45 * sin(UV.x * 0.55) * sin(UV.x * 0.23 + 1.3);
		selbst = c * (0.8 + 1.4 * s) * 0.7;
		c = vec3(0.01);
		rau = 0.4;
	} else if (art == 12) {
		// Loge: dunkle Scheibe, dahinter warm beleuchteter Raum mit heller Decke
		vec2 d = v.x > 0.05 ? vec2(v.z, v.y) / v.x : vec2(0.0);
		vec2 h = UV + d * 1.6;
		float decke = smoothstep(2.4, 2.9, h.y);
		float wand = smoothstep(0.2, 1.2, h.y);
		selbst = c * (0.10 + 0.22 * wand + 0.9 * decke * step(0.6, fract(h.x / 1.75))) * l * 0.55;
		c = vec3(0.015);
		rau = 0.08;
	} else if (art == 13) {
		c *= 0.95 + 0.08 * gross;
		rau = 0.75;
	} else if (art == 14) {
		rau = 0.34;
	} else if (art == 15) {
		rau = 0.38;
		c *= 0.92 + 0.12 * fein;
	}
	ALBEDO = c;
	ROUGHNESS = rau;
	METALLIC = metall;
	SPECULAR = glanz;
	EMISSION = (c * l + selbst) * raum;
	// einfacher Glanz der Strahler auf Kunststoff und Metall
	if (art == 14 || art == 15 || art == 0) {
		vec3 nn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		vec3 vv = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
		float hh = max(dot(normalize(vv + vec3(0.0, 1.0, 0.0)), nn), 0.0);
		EMISSION += vec3(0.9, 0.89, 0.87) * (art == 0 ? 0.10 : 0.30) * pow(hh, 24.0) * l * raum;
	}
}

void light() {
	// Nur die Sonne: Die Lampen stecken schon in UV2, Punktlichter in der Halle gelten der Figur
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI;
	}
}
