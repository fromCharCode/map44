shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Stahl, Putz, Beläge und Blechtafeln, zuerst für den Hauptbahnhof gebaut. Unter dem Membrandach ist es tags hell, obwohl keine Sonne hineinfällt: Das Licht kommt
// gestreut durch die Haut. Dieser Anteil hängt nur von der Lage in der Halle und der Neigung der Fläche ab und wird hier gerechnet;
// die globale Beleuchtung kennt das durchscheinende Dach nicht. Nachts zählt das gebackene Lampenlicht (COLOR.a).
//   art: 0 Anstrich oder Putz, 1 Platten, 2 Schotter, 3 Leitstreifen mit Rippen, 4 Nietreihe, 5 Sandsteinquader, 6 Streckmetall,
//        7 Natursteinplatten mit Adern, 8 Holzbretter, 9 Tafeln aus Lochblech mit Nieten (u = 0 an einem Stoß),
//        10 Sichtbeton mit Schaltafeln und Ankerlöchern, COLOR.b = Nähe zur Mauerkrone,
//        11 Ziegeldach: v = 0 an der Traufe, platte = sichtbare Breite und Höhe eines Ziegels, farbe2 dunkle und farbe3 helle Ziegel,
//           ableiter = Abstand der Blitzableiter, die vom First zur Traufe laufen
//   UV in Metern, bei Nietreihen u entlang der Reihe und v = 0 in ihrer Mitte; COLOR.g = 1: doppelte Reihe

global uniform float wetness;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D belag_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 farbe = vec3(0.3);                       // linear
uniform float rau = 0.6;
uniform float metall = 0.0;
uniform float fleck = 0.5;                            // Stärke von Schmutz und Wetterspuren
uniform int art = 0;
uniform vec2 platte = vec2(0.8, 0.4);
uniform float fuge = 0.0035;                          // Fugenbreite der Platten
uniform float versatz = 0.5;                          // Verschub jeder zweiten Reihe
uniform float wechsel = 0.09;                         // Helligkeitsunterschied von Platte zu Platte
uniform vec3 farbe2 = vec3(0.46, 0.29, 0.12);         // Muster 7: Ocker der Adern, Muster 8: dunkle Maserung
uniform vec3 farbe3 = vec3(0.36, 0.33, 0.28);         // Muster 7: graue Platten
uniform vec2 ader = vec2(0.35, 1.9);                  // Lauf der Adern je Meter, waagerecht und senkrecht
uniform float ocker = 0.5;                            // Anteil der gefärbten Flächen
uniform float unregel = 0.0;                          // 0 gleich lange Platten, darüber wilder Verband
uniform float fugenton = -0.55;                       // Muster 1 und 5: Helligkeit der Fuge gegen die Platte, über 0 heller (Bahnen auf Flachdächern)
uniform float granit = 0.0;                           // Stärke des Granitkorns: helle Feldspäte und dunkle Glimmer, nur aus der Nähe
uniform float ableiter = 0.0;                         // Muster 11: Abstand der Blitzableiter in Metern, 0 = keine
uniform float offen = 0.30;                           // Muster 9: offener Anteil des Blechs, 0 für glatte Tafeln
uniform vec4 halle = vec4(66.35, 1117.64, 0.879983, 0.475004);      // Mitte (x, z), Richtung der Halle (cos, sin)
// setzt moderne.gd mit der Uhrzeit
uniform float pfuetzen = 0.0;                         // 1 = offener Belag, auf dem bei Regen ein Wasserfilm und Pfützen stehen
uniform float ao_frei = 0.0;                          // 1 = Boden aus der gebackenen Verdeckung herausrechnen (niedrige Dinge auf hellem Pflaster)
uniform vec3 tageslicht = vec3(0.5);                  // Leuchtdichte der Dachhaut von innen
uniform float lampen = 0.0;
uniform vec3 lampe = vec3(1.0, 0.93, 0.80);

varying vec3 v_w;
varying vec3 v_n;

float h21(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float zwischen(float x, float a, float b) {
	return smoothstep(a - 0.4, a + 0.4, x) * (1.0 - smoothstep(b - 0.4, b + 0.4, x));
}

// wie viel Dachhaut über einer Fläche steht (0 im Freien). Der Punkt rückt entlang der Normale vor, damit die Außenseite einer Wand
// draußen bleibt
float drinnen(vec3 w, vec3 n) {
	vec3 p = w + n * 0.7;
	vec2 d = p.xz - halle.xy;
	float s = dot(d, halle.zw);
	float v = dot(d, vec2(-halle.w, halle.z));
	float nord = 1.0 - smoothstep(0.9, 1.0, abs(v + 49.5) / 17.5);
	float sued = 1.0 - smoothstep(0.9, 1.0, abs(v - 41.5) / 16.6);
	float mitte = zwischen(v, -34.0, 27.0);
	// Unterkante der Haut: Bogen über jeder Halle, sonst leuchteten Laufstege und Rinnen auf dem Dach mit
	float hs = 17.0 + 8.2 * (1.0 - pow(abs(min(abs(v < -3.5 ? v + 49.5 : v - 41.5), 16.0) / 16.0), 2.0));
	float hm = 17.0 + 16.4 * (1.0 - pow(abs(min(abs(v + 3.5), 29.5) / 29.5), 2.0));
	float seite = max(nord, sued) * zwischen(s, -130.0, 130.0) * (1.0 - smoothstep(hs - 0.4, hs + 0.4, p.y));
	float haupt = mitte * zwischen(s, -121.0, 65.2) * (1.0 - smoothstep(hm - 0.4, hm + 0.4, p.y));
	// Empfangsgebäude: Kuppel und Bogenfenster geben etwas weniger Licht
	float saal = 0.6 * zwischen(v, -30.6, 23.6) * zwischen(s, 65.6, 123.9) * (1.0 - smoothstep(17.0, 17.6, p.y));
	return max(max(seite, haupt), saal);
}

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(v_n) * (FRONT_FACING ? 1.0 : -1.0);
	float dist = length(v_w - CAMERA_POSITION_WORLD);
	vec2 f = max(fwidth(UV), vec2(0.0003));
	float px = max(f.x, f.y);
	float ao = COLOR.r;
	float innen = drinnen(v_w, n);
	vec3 col = farbe;
	float r = rau;
	vec2 hang = vec2(0.0);                              // Neigung der Oberfläche in Richtung u und v

	// Wetterspuren: Wolken und senkrechte Fahnen an Wänden, unter dem Dach nur halb so stark
	vec3 an = abs(n);
	vec2 p = an.y > 0.7 ? v_w.xz : vec2(an.x > an.z ? v_w.z : v_w.x, v_w.y);
	float w1 = texture(noise_tex, p * 0.09).r;
	float w2 = texture(noise_tex, p * (an.y > 0.7 ? vec2(0.31) : vec2(0.42, 0.045)) + 0.37).r;
	float st = fleck * mix(1.0, 0.55, innen);
	if (art == 11) {
		// Auf dem Ziegeldach läuft das Wasser die Fallrichtung hinab. In Weltachsen lägen die Fahnen schräg über den Reihen, und aus der
		// Ferne bliebe ein wolkiges Muster statt eines Daches
		w1 = texture(noise_tex, UV * vec2(0.11, 0.05)).r;
		w2 = texture(noise_tex, UV * vec2(0.60, 0.040) + 0.37).r;
		st *= 0.40;
	}
	col *= 1.0 + st * ((w1 - 0.5) * 0.45 - 0.42 * smoothstep(0.50, 0.78, w2));
	col *= mix(1.0 - 0.35 * fleck, 1.0, smoothstep(0.1, 0.7, ao));
	r = clamp(r + st * (w1 - 0.5) * 0.25, 0.1, 1.0);

	if (art == 1 || art == 5) {
		float mit = art == 5 ? COLOR.g : 1.0;               // glatte Gesimse und Gewände tragen keine Fugen
		vec2 z = UV / platte;
		z.x += versatz * mod(floor(z.y), 2.0);
		vec2 q = (0.5 - abs(fract(z) - 0.5)) * platte;
		vec2 br = max(vec2(fuge), f * 0.6);
		vec2 k = (1.0 - smoothstep(br * 0.6, br * 1.5, q)) * (fuge / br);
		float nah = 1.0 - smoothstep(0.05, 0.25, px / platte.y);
		col *= mix(1.0, 1.0 + wechsel * (2.0 * h21(floor(z)) - 1.1), nah * mit);
		col *= 1.0 + fugenton * max(k.x, k.y) * mit;
		// Laufspuren und Kaugummiflecken
		float g = h21(floor(UV * 1.7));
		vec2 gp = fract(UV * 1.7) - 0.2 - 0.6 * vec2(h21(floor(UV * 1.7) + 3.0), h21(floor(UV * 1.7) + 9.0));
		col *= 1.0 - 0.35 * fleck * step(0.72, g) * (art == 1 ? 1.0 : 0.0) * (1.0 - smoothstep(0.022, 0.03, length(gp))) * (1.0 - smoothstep(0.004, 0.02, px));
	} else if (art == 7) {
		// Jede Platte stammt aus einer anderen Bank: eigener Grundton, die ockernen Adern folgen dem Lager und brechen an der Fuge ab
		vec2 z = UV / platte;
		float reihe = floor(z.y);
		z.x += versatz * 3.0 * h21(vec2(reihe, 5.0));
		float i = floor(z.x);
		float j0 = i + unregel * (h21(vec2(i, reihe)) - 0.5);
		float j1 = i + 1.0 + unregel * (h21(vec2(i + 1.0, reihe)) - 0.5);
		if (z.x < j0) {
			i -= 1.0;
			j1 = j0;
			j0 = i + unregel * (h21(vec2(i, reihe)) - 0.5);
		} else if (z.x > j1) {
			i += 1.0;
			j0 = j1;
			j1 = i + 1.0 + unregel * (h21(vec2(i + 1.0, reihe)) - 0.5);
		}
		vec2 q = vec2(min(z.x - j0, j1 - z.x), 0.5 - abs(fract(z.y) - 0.5)) * platte;
		vec2 br = max(vec2(fuge), f * 0.6);
		vec2 k = (1.0 - smoothstep(br * 0.6, br * 1.5, q)) * (fuge / br);
		float nah = 1.0 - smoothstep(0.08, 0.40, px / platte.y);
		float h = h21(vec2(i, reihe) + 17.0);
		float h2 = h21(vec2(i, reihe) + 41.0);
		// Ableitungen aus der glatten Lage, sonst springt an jeder Fuge die Mipmap
		vec2 a = p * ader + vec2(h * 7.3, h2 * 5.1);
		vec2 ax = dFdx(p) * ader;
		vec2 ay = dFdy(p) * ader;
		float grob = textureGrad(noise_tex, a, ax, ay).r;
		float fein = textureGrad(noise_tex, a * vec2(2.3, 3.1) + 0.3, ax * vec2(2.3, 3.1), ay * vec2(2.3, 3.1)).r;
		float o = smoothstep(0.62 - 0.30 * ocker, 0.86 - 0.30 * ocker, 0.62 * grob + 0.38 * fein + (h - 0.5) * 0.42);
		vec3 bank = mix(farbe, farbe3, smoothstep(0.45, 0.95, h2) * 0.85);
		bank = mix(bank, farbe2, o * 0.80) * (1.0 + wechsel * (2.0 * h21(vec2(i, reihe) + 73.0) - 1.0));
		vec3 fern = mix(mix(farbe, farbe3, 0.30), farbe2, 0.42 * ocker);
		col *= mix(fern, bank, nah) / max(farbe, vec3(0.01));
		col *= 1.0 - 0.60 * max(k.x, k.y);
		// feine Körnung der gesägten Fläche
		float korn = texture(noise_tex, p * 7.0).r - 0.5;
		col *= 1.0 + 0.10 * korn * (1.0 - smoothstep(0.004, 0.02, px));
	} else if (art == 8) {
		// Maserung in Brettrichtung, UV ist je Brett versetzt
		float m1 = texture(noise_tex, UV * vec2(3.1, 0.16)).r;
		float m2 = texture(noise_tex, UV * vec2(17.0, 0.45) + 0.41).r;
		float nah = 1.0 - smoothstep(0.01, 0.05, px);
		col *= mix(vec3(1.0), farbe2 / max(farbe, vec3(0.01)), clamp(smoothstep(0.42, 0.75, m1) * 0.6 + (m2 - 0.4) * 0.9 * nah, 0.0, 1.0));
	} else if (art == 9) {
		// Tafeln von Stoß zu Stoß. Die Farbe ist die der ganzen Fläche von weitem, das Blech zwischen den Löchern also heller
		float t = UV.x / platte.x;
		float mitte = (fract(t) - 0.5) * platte.x;
		float stoss = 0.5 * platte.x - abs(mitte);
		float br = max(fuge, f.x * 0.6);
		col *= 1.0 + wechsel * (2.0 * h21(vec2(floor(t) + 40.0, 3.0)) - 1.0);
		float nah = (1.0 - smoothstep(0.0012, 0.0042, px)) * step(0.001, offen);
		if (nah > 0.0) {
			// versetzte Rundlochung, 10 mm Teilung
			vec2 q = UV / vec2(0.010, 0.0174);
			vec2 q1 = (fract(q) - 0.5) * vec2(0.010, 0.0174);
			vec2 q2 = (fract(q + 0.5) - 0.5) * vec2(0.010, 0.0174);
			float l = min(length(q1), length(q2));
			float ra = sqrt(offen * 0.010 * 0.0087 / 3.14159);
			float rand = smoothstep(0.035, 0.022, stoss) + smoothstep(0.016, 0.008, abs(mitte));    // Ränder und Mittelsteg bleiben geschlossen
			float o = (1.0 - smoothstep(ra - px * 0.6, ra + px * 0.6, l)) * (1.0 - clamp(rand, 0.0, 1.0));
			col *= mix(1.0, mix(1.0 / (1.0 - offen * 0.85), 0.12, o), nah);
			r = mix(r, min(r + 0.4, 1.0), o * nah);
		}
		// Niete: am Stoß beiderseits, dazu eine Reihe in der Tafelmitte
		float niet = 1.0 - smoothstep(0.004, 0.011, px);
		vec2 d = vec2(min(abs(stoss - 0.026), abs(mitte)), (fract(UV.y / platte.y) - 0.5) * platte.y);
		float seite = abs(mitte) < 0.02 ? sign(mitte) : -sign(mitte) * sign(stoss - 0.026);
		float l = length(d) / 0.0085;
		if (l < 1.0) {
			hang = vec2(d.x * seite, d.y) / 0.0085 * 0.9 * niet;
		}
		col *= 1.0 - 0.40 * niet * smoothstep(1.0, 1.08, l) * (1.0 - smoothstep(1.1, 1.6, l));
		col *= 1.0 - 0.80 * (1.0 - smoothstep(br * 0.6, br * 1.5, stoss)) * (fuge / br);
	} else if (art == 2) {
		vec3 t = mix(texture(belag_tex, UV / 1.1).rgb, texture(belag_tex, UV.yx / 1.37 + 0.3).rgb, 0.45);
		col *= t * 2.6;
		// Bremsstaub und Rost zwischen den Schienen
		r = 0.95;
	} else if (art == 3) {
		float nah = 1.0 - smoothstep(0.006, 0.018, f.y);
		float q = sin(UV.y / 0.034 * 6.2831853);
		hang.y = -cos(UV.y / 0.034 * 6.2831853) * 0.45 * nah;
		col *= mix(1.0, 0.86 + 0.2 * smoothstep(-0.2, 0.5, q), nah);
	} else if (art == 4) {
		float reihe = COLOR.g > 0.5 ? 0.034 : 0.0;
		float seite = UV.y >= 0.0 ? 1.0 : -1.0;
		vec2 q = vec2((fract(UV.x / 0.085 + (reihe > 0.0 ? 0.25 * seite : 0.0)) - 0.5) * 0.085, UV.y - reihe * seite);
		float l = length(q) / 0.0145;
		float nah = 1.0 - smoothstep(0.005, 0.014, px);
		if (l < 1.0) {
			hang = q / 0.0145 * 1.1 * nah;
		}
		col *= 1.0 - 0.45 * nah * smoothstep(1.0, 1.08, l) * (1.0 - smoothstep(1.1, 1.6, l));
	}
	if (art == 10) {
		// Schaltafeln: haarfeine Stöße, jede Tafel etwas anders, vier Ankerlöcher. Unter der Krone laufen dunkle Wasserfahnen herab
		vec2 z = UV / platte;
		z.x += versatz * mod(floor(z.y), 2.0);
		vec2 q = (0.5 - abs(fract(z) - 0.5)) * platte;
		vec2 br = max(vec2(fuge), f * 0.6);
		vec2 k = (1.0 - smoothstep(br * 0.6, br * 1.5, q)) * (fuge / br);
		float nah = 1.0 - smoothstep(0.05, 0.25, px / platte.y);
		col *= 1.0 + wechsel * (2.0 * h21(floor(z) + 5.0) - 1.0) * nah;
		col *= 1.0 - 0.42 * max(k.x, k.y);
		vec2 a = (fract(z * 2.0) - 0.5) * platte * 0.5;
		float loch = max(0.013, px * 0.7);
		col *= 1.0 - 0.75 * (1.0 - smoothstep(loch * 0.7, loch * 1.3, length(a))) * (0.013 / loch) * (0.013 / loch);
		float fahne = texture(noise_tex, vec2(p.x * 0.47, p.y * 0.030)).r;
		float duenn = texture(noise_tex, vec2(p.x * 1.90, p.y * 0.055) + 0.21).r;
		col *= 1.0 - 0.70 * smoothstep(0.22, 0.75, COLOR.b * COLOR.b * (0.35 + 0.75 * fahne + 0.55 * duenn));
		col *= 1.0 - 0.16 * smoothstep(0.52, 0.80, duenn);
		// Poren und Kalkschleier, nur aus der Nähe
		float pore = texture(noise_tex, p * 5.3).r;
		col *= 1.0 - 0.35 * smoothstep(0.70, 0.82, pore) * (1.0 - smoothstep(0.003, 0.012, px));
		r = clamp(r + 0.10 * (pore - 0.5), 0.1, 1.0);
	}
	if (art == 11) {
		// Jeder Ziegel hat seinen eigenen Brand. Unter der Vorderkante der nächsten Reihe liegt ein Schattenstreifen, er zeichnet das Dach
		// noch aus fünfzig Metern; weiter weg bleibt nur sein Mittelwert, damit nichts flimmert
		vec2 z = UV / platte;
		z.x += versatz * mod(floor(z.y), 2.0);
		vec2 i = floor(z);
		vec2 q = fract(z) * platte;
		float nah = 1.0 - smoothstep(0.10, 0.50, px / platte.y);
		float h = h21(i + 11.0);
		vec3 ton = mix(farbe, farbe3, 0.85 * smoothstep(0.62, 0.95, h));
		ton = mix(ton, farbe2, 0.85 * smoothstep(0.30, 0.04, h)) * (1.0 + wechsel * (2.0 * h21(i + 47.0) - 1.0));
		vec3 fern = farbe * 0.68 + farbe3 * 0.17 + farbe2 * 0.15;
		// Von weitem tragen die Reihen das Bild: Jede liegt etwas anders im Licht, und wo umgedeckt wurde, liegen Felder aus einem anderen Brand
		float reihen = (2.0 * h21(vec2(i.y, 91.0)) - 1.0) * (1.0 - smoothstep(0.5, 1.4, px / platte.y));
		float r3 = floor(z.y / 3.0);
		float feld = 2.0 * h21(vec2(floor(UV.x / 1.35 + 7.0 * h21(vec2(r3, 5.0))), r3)) - 1.0;
		feld *= 1.0 - smoothstep(0.35, 1.0, px / (3.0 * platte.y));
		float bahn = texture(noise_tex, vec2(UV.x * 0.22, UV.y * 0.035) + 0.53).r;
		float gross = 1.0 + 0.16 * fleck * (bahn - 0.5) * 2.0 + 0.055 * reihen + 0.045 * feld;
		col *= mix(fern, ton, nah) * gross / max(farbe, vec3(0.01));
		float kante = 0.024;
		float br = max(kante, f.y * 0.7);
		col *= 1.0 - 0.62 * smoothstep(platte.y - br * 1.4, platte.y - br * 0.5, q.y) * (kante / br);
		float stoss = min(q.x, platte.x - q.x);
		float bx = max(fuge, f.x * 0.6);
		col *= 1.0 - 0.50 * (1.0 - smoothstep(bx * 0.6, bx * 1.5, stoss)) * (fuge / bx);
		if (ableiter > 0.0) {
			// 8 mm Draht auf Haltern, in der Ferne nur noch ein heller Hauch auf den Ziegeln; daneben sein Schatten
			float ab = (fract(UV.x / ableiter) - 0.5) * ableiter;
			float bl = max(0.004, f.x * 0.6);
			col *= 1.0 - 0.45 * (1.0 - smoothstep(bl * 0.7, bl * 1.4, abs(ab - 0.035))) * (0.004 / bl);
			col = mix(col, vec3(0.62, 0.62, 0.61), (1.0 - smoothstep(bl * 0.7, bl * 1.4, abs(ab))) * (0.004 / bl));
		}
		// flache Wölbung quer, die Vorderkante steht etwas hoch
		hang.x = (q.x / platte.x - 0.5) * 0.35 * nah;
		hang.y = -0.10 * nah;
	}
	if (art == 6) {
		// Streckmetall: versetzte Rauten, die Stege stehen schräg und fangen das Licht von oben, in den Maschen ist es dunkel
		vec2 ma = vec2(0.026, 0.011);
		vec2 q = UV / ma;
		vec2 zelle = fract(q) - 0.5;
		float raute = 1.0 - abs(zelle.x) - abs(zelle.y);            // 1 in der Mitte, 0 an den Ecken; Nachbarn versetzt
		float loch = smoothstep(0.62, 0.70, raute) + smoothstep(0.38, 0.30, raute);
		float nah = 1.0 - smoothstep(0.0016, 0.0055, px);
		col *= mix(0.80, mix(1.12, 0.10, clamp(loch, 0.0, 1.0)), nah);
		hang.y = (zelle.y > 0.0 ? 0.5 : -0.35) * nah * (1.0 - loch);
		// aus der Ferne bleibt ein leiser Wechsel von Tafel zu Tafel
		r = mix(r + 0.12, r, nah);
	}
	if (granit > 0.0) {
		// Das Korn braucht keine Fuge: Jeder halbe Meter liegt woanders in der Textur, sonst wiederholte es sich sichtbar
		float da = 1.0 - smoothstep(0.0025, 0.014, px);
		vec2 gx = dFdx(UV) * 4.1;
		vec2 gy = dFdy(UV) * 4.1;
		vec2 gz = UV / platte;
		vec2 ab = art == 1 ? vec2(h21(floor(gz) + 3.0), h21(floor(gz) + 29.0)) : vec2(0.0);
		float k1 = textureGrad(noise_tex, UV * 4.1 + ab, gx, gy).r;
		float k2 = textureGrad(noise_tex, UV.yx * 5.3 + ab.yx + 0.4, gx.yx * 1.3, gy.yx * 1.3).r;
		col *= 1.0 + granit * da * (0.42 * smoothstep(0.56, 0.74, k1) - 0.38 * smoothstep(0.55, 0.72, k2));
	}
	float nass = wetness * (1.0 - min(innen / 0.6, 1.0))         /* der Saal unter der Kuppel zählt nur zu 0,6, bleibt aber trocken */;
	ALBEDO = clamp(col, 0.0, 0.9) * mix(1.0, 0.72, nass * (1.0 - metall));
	ROUGHNESS = clamp(r * mix(1.0, 0.55, nass), 0.1, 1.0);
	METALLIC = metall;
	SPECULAR = 0.4;
	if (pfuetzen > 0.0 && nass > 0.01 && n.y > 0.9) {
		// Gleicher Pegel aus denselben Rauschkacheln wie in terrain.gdshader, damit Pfützen über den Rand des Belags weiterlaufen.
		// In den Fugen steht das Wasser zuerst
		float n21 = texture(noise_tex, v_w.xz * 0.047 + 0.3).r;
		float n4 = texture(noise_tex, v_w.xz * 0.23 + 0.71).r;
		float film = smoothstep(0.05, 0.60, nass * 1.15 - 0.5 * (n4 - 0.5) - 0.4 * (n21 - 0.5)) * pfuetzen;
		float pegel = (n21 - 0.5) * 1.3 + (n4 - 0.5) * 0.22;
		float ab = mix(0.60, 0.27, smoothstep(0.25, 1.0, wetness));
		float saum = smoothstep(ab - 0.20, ab + 0.01, pegel) * pfuetzen;
		float weich = fwidth(pegel);
		float lache = smoothstep(ab - max(0.012, weich), ab + max(0.03, weich), pegel) * pfuetzen;
		ALBEDO *= (1.0 - 0.12 * film) * (1.0 - 0.14 * saum) * (1.0 - 0.10 * lache);
		ROUGHNESS = mix(mix(mix(ROUGHNESS, 0.30, film), 0.17, saum * saum * 0.85), 0.03, lache);
		SPECULAR = mix(SPECULAR, 0.27, film);
		hang *= 1.0 - lache;
	}
	// Der Boden zählt beim Backen als Hindernis, eine freie Wand dicht über dem Pflaster käme so nur auf die Hälfte. Er wirft aber Licht zurück
	AO = mix(ao, clamp(ao / (0.52 + 0.48 * max(n.y, 0.0)), 0.0, 1.0), ao_frei);
	AO_LIGHT_AFFECT = 0.12;

	vec3 wn = n;
	if (dot(hang, hang) > 1e-6) {
		vec3 dx = dFdx(v_w);
		vec3 dy = dFdy(v_w);
		vec3 cx = cross(dy, n);
		vec3 cy = cross(n, dx);
		vec3 tu = cx * dFdx(UV.x) + cy * dFdy(UV.x);
		vec3 tv = cx * dFdx(UV.y) + cy * dFdy(UV.y);
		float im = inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-20));
		wn = normalize(n + (tu * hang.x + tv * hang.y) * im);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);

	// Tageslicht unter dem Dach: von oben voll, an Wänden zur Hälfte und mit Rücklicht des Bodens, von unten nur das Rücklicht
	float auf = 0.62 + 0.36 * wn.y;
	float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
	EMISSION = ALBEDO * (1.0 - metall) * (tageslicht * (innen * auf * mix(0.35, 1.0, ao)) + lampe * (e * lampen * mix(0.7, 1.0, ao)));
}
