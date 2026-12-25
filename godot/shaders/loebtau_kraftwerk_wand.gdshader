shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Glatte Industrieflächen des Heizkraftwerks: Blechpaneele in Reihen, das große Kreisbild an der Südwestseite, Schornsteine, Kühlturm,
// Tank und der Sockel aus Betonsteinen. Alles entsteht aus Maßen (UV in Metern, v = Höhe über BASE_HEIGHT), Fugen und Reihen werden
// flächengenau gemittelt: Die Fassade ist 80 m lang und aus drei Kilometern zu sehen, jedes nicht gemittelte Muster würde dort flimmern.
//   COLOR.r Verdeckung, COLOR.b Verschmutzung

global uniform float wetness;
global uniform float night;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform int art = 0;                                  // 11 gemusterte Klinkermauer, v zählt von der Krone abwärts; 0 Paneele, 1 Paneele mit Kreisbild, 2 Schornstein, 3 Kühlturm, 4 Betonsteine, 5 Trapezblech, 6 schräge Farbstreifen, 7 Lärmschutzwand, 8 bunter Klinker
uniform vec3 c_a = vec3(0.60, 0.61, 0.59);            // helle Reihe (linear)
uniform vec3 c_b = vec3(0.47, 0.47, 0.42);            // dunkle Reihe
uniform vec2 reihe = vec2(1.28, 25.70);               // Reihenhöhe, Unterkante der ersten Reihe
uniform vec2 stoss = vec2(4.56, 4.42);                 // Abstand und Lage der senkrechten Stöße, 0 = keine
uniform vec2 fuge = vec2(0.016, 0.006);               // halbe Breite der waagerechten und senkrechten Fugen
uniform float verband = 0.5;                          // Versatz der Betonsteine von Reihe zu Reihe, 0 = Kreuzfugen
uniform float fuge_dunkel = 0.80;
uniform vec3 moertel = vec3(-1.0);                    // Klinker: Farbe heller Mörtelfugen, negativ = Fugen dunkeln nur ab
uniform vec3 ocker = vec3(0.30, 0.38, 0.15);          // Klinker: Aufhellung einzelner Steine gegenüber c_a
uniform float bund = 0.0;                             // Klinker: 1 = Läufer- und Kopfschichten im Wechsel (Blockverband), 0 = alle Schichten gleich
uniform float rau = 0.42;
uniform float metall = 0.0;
uniform float schmutz = 0.5;
uniform float beule = 1.0;                            // Unebenheit der Bleche, nur in der Spiegelung zu sehen

varying vec3 v_w;
varying vec3 v_n;

// Kreisbild: Bogenlinien (Mitte, Halbmesser) auf der abgewickelten Wand, an zwei entzerrten Fotos eingepasst
const vec3 BOGEN[4] = vec3[4](vec3(46.07, 38.26, 26.34), vec3(39.65, 38.64, 17.13), vec3(43.24, 41.79, 17.70), vec3(47.77, 46.30, 19.48));
// Tönung je Feld (links nach rechts) und Paneelspalte, am Foto im Verhältnis zum unbemalten Paneel gemessen
const vec3 TON[35] = vec3[35](
	vec3(1.24, 0.81, 0.80), vec3(1.25, 0.93, 0.95), vec3(1.18, 0.80, 0.93), vec3(1.24, 0.96, 1.05), vec3(1.18, 0.80, 0.93), vec3(1.24, 0.96, 1.05), vec3(1.00, 1.00, 1.00),
	vec3(1.24, 0.81, 0.80), vec3(1.24, 0.96, 1.05), vec3(1.18, 0.80, 0.93), vec3(1.20, 0.88, 0.98), vec3(1.18, 0.80, 0.93), vec3(1.20, 0.88, 0.98), vec3(1.00, 1.00, 1.00),
	vec3(0.95, 0.99, 1.22), vec3(1.04, 1.05, 1.26), vec3(0.95, 0.99, 1.22), vec3(1.04, 1.05, 1.26), vec3(0.95, 0.99, 1.22), vec3(1.04, 1.05, 1.24), vec3(0.98, 1.01, 1.12),
	vec3(0.92, 1.06, 1.10), vec3(0.92, 1.06, 1.10), vec3(0.92, 1.06, 1.10), vec3(0.85, 1.15, 1.28), vec3(0.93, 1.08, 1.14), vec3(0.93, 1.16, 1.25), vec3(0.97, 1.05, 1.07),
	vec3(1.00, 1.00, 1.00), vec3(1.00, 1.00, 1.00), vec3(1.00, 1.08, 0.86), vec3(1.00, 1.08, 0.86), vec3(1.00, 1.00, 1.00), vec3(0.98, 1.10, 1.02), vec3(1.00, 1.00, 1.00));

// Kühlturm: acht Felder zu 45 Grad (das erste beginnt bei 23 Grad, gezählt von Osten nach Süden), je fünf Farben von oben nach unten.
// Aus sechs abgewickelten Fotos, die bedeckten geben den Farbton vor
const vec3 TURM[40] = vec3[40](
	vec3(0.428, 0.572, 0.697), vec3(0.428, 0.506, 0.697), vec3(0.428, 0.682, 0.445), vec3(0.428, 0.550, 0.387), vec3(0.428, 0.528, 0.416),
	vec3(0.309, 0.396, 0.484), vec3(0.404, 0.484, 0.658), vec3(0.356, 0.528, 0.523), vec3(0.380, 0.506, 0.445), vec3(0.285, 0.352, 0.213),
	vec3(0.428, 0.506, 0.581), vec3(0.451, 0.550, 0.697), vec3(0.428, 0.660, 0.639), vec3(0.285, 0.506, 0.232), vec3(0.380, 0.440, 0.387),
	vec3(0.356, 0.440, 0.542), vec3(0.404, 0.506, 0.697), vec3(0.333, 0.506, 0.542), vec3(0.333, 0.484, 0.426), vec3(0.309, 0.352, 0.290),
	vec3(0.404, 0.506, 0.620), vec3(0.428, 0.572, 0.794), vec3(0.404, 0.594, 0.368), vec3(0.380, 0.484, 0.329), vec3(0.404, 0.440, 0.348),
	vec3(0.309, 0.374, 0.503), vec3(0.333, 0.418, 0.620), vec3(0.214, 0.396, 0.232), vec3(0.214, 0.264, 0.155), vec3(0.214, 0.264, 0.194),
	vec3(0.285, 0.330, 0.407), vec3(0.356, 0.396, 0.523), vec3(0.166, 0.286, 0.155), vec3(0.143, 0.176, 0.097), vec3(0.119, 0.154, 0.097),
	vec3(0.273, 0.440, 0.658), vec3(0.261, 0.407, 0.736), vec3(0.249, 0.473, 0.368), vec3(0.214, 0.277, 0.203), vec3(0.166, 0.242, 0.194));

// Schichtgrenzen der Klinkermauer unter der Krone: Rollschichten aus stehenden Steinen, dazwischen (1, 3, 5) flache Schichten
const float LAGE[12] = float[12](0.0, 0.12, 0.35, 0.60, 0.83, 1.08, 1.39, 1.64, 1.89, 2.14, 2.39, 2.64);

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

// Anteil einer Fuge (halbe Breite h, Abstand p) an der Breite w eines Bildpunkts
float linie(float x, float p, float h, float w) {
	float f = abs(fract(x / p + 0.5) - 0.5) * p;
	return w > p ? 2.0 * h / p : clamp((h + 0.5 * w - f) / w, 0.0, min(1.0, 2.0 * h / w));
}

// Wechsel zwischen geraden und ungeraden Reihen, über die Breite w gemittelt
float wechsel(float r, float w) {
	w = max(w, 0.001);
	float i = 2.0 * (abs(fract((r - 0.5 * w) * 0.5) - 0.5) - abs(fract((r + 0.5 * w) * 0.5) - 0.5)) / w;
	return clamp(0.5 - 0.5 * i, 0.0, 1.0);
}

// Anteil unterhalb der Höhe g
float stufe(float y, float g, float w) {
	return clamp(0.5 + (g - y) / w, 0.0, 1.0);
}

// n waagerechte Bänder der Breite b im Abstand p, das unterste beginnt bei y0
float baender(float y, float y0, float p, float b, float n, float w) {
	float a = 0.0;
	for (float i = 0.0; i < n; i += 1.0) {
		a += clamp((min(y + 0.5 * w, y0 + i * p + b) - max(y - 0.5 * w, y0 + i * p)) / w, 0.0, 1.0);
	}
	return a;
}

// Farbe eines Turmfelds in der Höhe y. An jedem Farbwechsel greifen die beiden Farben in sieben Streifen ineinander
vec3 turm(float feld, float y, float w) {
	int i = int(mod(feld, 8.0)) * 5;
	const float P = 1.04;
	const float WECHSEL[4] = float[4](55.0, 43.9, 31.5, 20.2);
	vec3 c = TURM[i];
	for (int k = 0; k < 4; k++) {
		c = mix(c, TURM[i + k + 1], clamp(baender(y, WECHSEL[k] - 5.0 * P, 2.0 * P, P, 3.0, w) + stufe(y, WECHSEL[k] - 6.0 * P, w), 0.0, 1.0));
	}
	// Angenommen: etwas dunkler und satter als gemessen. Die Werte stammen von bedeckten Tagen und bleichen in der Sonne sonst aus
	return mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, 1.18) * 0.84;
}

vec3 ton(int feld, float spalte) {
	return TON[feld * 7 + int(clamp(spalte, 0.0, 6.0))];
}

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 p = UV;
	vec2 f = max(fwidth(UV), vec2(0.0005));
	float d = length(v_w - CAMERA_POSITION_WORLD);
	float r = (p.y - reihe.y) / reihe.x;
	float s = stoss.x > 0.0 ? (p.x - stoss.y) / stoss.x : 0.0;
	float wb = wechsel(r, f.y / reihe.x);
	vec3 c = mix(c_b, c_a, wb);                          // unterste Reihe dunkel, die oberste damit auch
	float fg = linie(p.y - reihe.y, reihe.x, fuge.x, f.y);
	float nahk = 0.0;                                    // Klinker: einzelne Steine aufgelöst
	float stein_x = 0.0;
	float breit = 1.0;
	if (stoss.x > 0.0) {
		// Betonsteine liegen im Verband, Paneele auf durchgehenden Stößen
		float vers = art == 4 || art == 8 ? floor(r) * verband * stoss.x : 0.0;
		float sx = stoss.x;
		if (bund > 0.5 && mod(floor(r), 2.0) > 0.5) {
			// Kopfschicht: halbe Steine, um ein Viertel gegen die Läufer versetzt
			sx *= 0.5;
			vers += 0.5 * sx;
		}
		float senk = linie(p.x - stoss.y - vers, sx, fuge.y, f.x);
		if (art == 8) {
			// Fern zählt der Mittelwert beider Schichten, sonst flimmern die Reihen gegeneinander
			nahk = 1.0 - smoothstep(0.35, 0.95, max(f.x / sx, f.y / reihe.x));
			senk = mix(2.0 * fuge.y / (stoss.x * (bund > 0.5 ? 0.667 : 1.0)), senk, nahk);
			stein_x = (p.x - stoss.y - vers) / sx;
			breit = sx;
		}
		fg = max(fg, senk * 0.8);
	}
	vec2 feld = vec2(floor(s), floor(r));
	float stein_y = r;
	float hoch = reihe.x;
	if (art == 11) {
		int k = 0;
		for (int i = 1; i < 11; i++) {
			k = -p.y >= LAGE[i] ? i : k;
		}
		bool flach = k == 1 || k == 3 || k == 5;
		hoch = flach ? reihe.x : LAGE[k + 1] - LAGE[k];
		stein_y = (LAGE[k + 1] + p.y) / hoch;
		float lage = floor(stein_y) + 7.0 * float(k);
		breit = flach ? stoss.x : reihe.x;
		stein_x = p.x / breit - (flach ? 0.5 * mod(lage, 2.0) : 0.0);
		nahk = 1.0 - smoothstep(0.35, 0.95, max(f.x / breit, f.y / reihe.x));
		fg = max(linie(stein_y * hoch, hoch, fuge.x, f.y), linie(stein_x * breit, breit, fuge.y, f.x));
		fg = mix(0.18, fg, nahk);
		feld = vec2(0.0, lage);
	}

	if (art == 1) {
		// Jede Bogenlinie trennt zwei Farbfelder. Rechts ihres Scheitels liegt man immer innen
		float k = floor(s) - 2.0;                      // Spalte 0 endet am Rand des ersten Paneels neben den Schornsteinen
		float w = max(f.x, f.y);
		vec4 innen;
		for (int i = 0; i < 4; i++) {
			float a = p.x > BOGEN[i].x ? -1.0 : length(p - BOGEN[i].xy) - BOGEN[i].z;
			innen[i] = clamp(0.5 - a / w, 0.0, 1.0);
			float strich = p.x > BOGEN[i].x ? 0.0 : clamp((0.014 + 0.5 * w - abs(a)) / w, 0.0, min(1.0, 0.028 / w));
			fg = max(fg, strich * (0.25 + 0.2 * float(i)));
		}
		// Unter dem Scheitel des letzten Bogens läuft das vorletzte Feld als unterste Reihe bis zur Ecke durch
		if (p.x > BOGEN[3].x - 2.0) {
			innen.w *= smoothstep(26.96 - 0.5 * w, 26.96 + 0.5 * w, p.y);
		}
		vec3 t = ton(0, k);
		for (int i = 0; i < 4; i++) {
			t = mix(t, ton(i + 1, k), innen[i]);
		}
		c = min(c * mix(vec3(1.0), t, step(3.0, p.x)), vec3(0.76));
	} else if (art == 2) {
		// Schornsteine: Zwei Farbgrenzen laufen als Schraubenlinien um das Rohr, an vier Fotos aus Süden, Osten und Norden gemessen. Der
		// Winkel zählt von Südsüdost über Osten nach Norden und beginnt neu, wo die Bemalung an einer senkrechten Kante endet
		vec2 q = normalize(v_n.xz);
		float th = mod(degrees(atan(dot(q, vec2(0.966, -0.259)), dot(q, vec2(0.259, 0.966)))) + 142.0, 360.0) - 142.0;
		float w = max(f.y, 0.01);
		float wa = max(f.x / 2.85 * 57.3, 0.2);
		float mint = clamp(0.5 + (p.y - 70.7 + 0.125 * th) / w, 0.0, 1.0);
		float blau = clamp(0.5 + (p.y - 80.0 + 0.165 * th) / w, 0.0, 1.0);
		float ende = clamp(0.5 + (th - 158.0) / wa, 0.0, 1.0);
		c = mix(c_a, vec3(0.44, 0.60, 0.51), mint);
		c = mix(c, vec3(0.42, 0.57, 0.64), blau);
		c = mix(c, vec3(0.40, 0.42, 0.385), ende * clamp(0.5 + (218.0 - th) / wa, 0.0, 1.0));
		fg = linie(p.y - 7.2, 9.6, 0.012, f.y) * 0.5;
	} else if (art == 3) {
		// Kühlturm: Die Felder sind unter 49 m Höhe zunehmend verdreht
		vec2 q = v_w.xz - vec2(-1341.5, 642.5);
		float dreh = 32.0 * pow(max(49.0 - p.y, 0.0) / 32.0, 1.35);
		float a = (degrees(atan(q.y, q.x)) + dreh - 23.0) / 45.0;
		float kante = floor(a + 0.5);
		float wa = max(f.x / 20.0 * 57.3 / 45.0, 0.0005);
		float w = max(f.y, 0.01);
		c = mix(turm(kante - 1.0, p.y, w), turm(kante, p.y, w), clamp(0.5 + (a - kante) / wa, 0.0, 1.0));
		fg = linie(p.y, 1.25, 0.004, f.y) * 0.35;
	}

	if (art == 6) {
		// Nordwand: blaue und grüne Streifen, deren Kanten je Meter Höhe um 17 cm wandern, Farbwechsel an den senkrechten Stößen
		float w = f.x + 0.1712 * f.y;
		float q = p.x + 0.1712 * (p.y - 39.5);
		float ganz = smoothstep(24.2, 24.4, p.y);
		float b = clamp(0.5 + (4.9 - q) / w, 0.0, 1.0) * ganz;
		float g = clamp(0.5 + (q - 9.6) / w, 0.0, 1.0) * clamp(0.5 + (14.1 - q) / w, 0.0, 1.0);
		float re = clamp(0.5 + (p.x - 14.04) / f.x, 0.0, 1.0);
		vec3 gl = mix(vec3(0.62, 0.72, 0.54) * c, vec3(0.330, 0.500, 0.330), ganz);
		vec3 gr = mix(vec3(0.98, 1.22, 0.84) * c, vec3(0.86, 1.05, 0.90) * c, ganz);
		c = mix(c, mix(vec3(0.330, 0.500, 0.640), vec3(0.460, 0.600, 0.680), clamp(0.5 + (p.x - 4.8) / f.x, 0.0, 1.0)), b);
		c = mix(c, mix(gl, gr, re), g);
	}
	if (art == 7) {
		// Lärmschutzwand am Kühlturm: gelochte Kassetten mit drei blauen Bändern, v zählt von der Oberkante abwärts
		float w = max(f.y, 0.004);
		c = mix(c_a, c_b, clamp(baender(p.y, -2.44, 0.80, 0.48, 3.0, w), 0.0, 1.0));
		float nahk = 1.0 - smoothstep(0.25, 0.7, f.y / 0.11);
		c *= mix(0.90, 0.72 + 0.36 * smoothstep(0.15, 0.55, abs(fract(p.y / 0.11) - 0.5) * 2.0), nahk);
	}
	if (art == 8 || art == 11) {
		// Klinker: jeder Stein liegt zwischen c_b (dunkel gesintert) und c_a, einzelne sind ockerfarben. Fern der Mittelwert
		vec2 nr = vec2(floor(stein_x), art == 11 ? feld.y : floor(r));
		float h = hash21(nr + 17.3);
		vec3 stein = mix(c_b, c_a, smoothstep(0.1, 0.6, h)) * (1.0 + ocker * step(0.9, h));
		c = mix(c_a * (0.65 + 0.1 * ocker) + c_b * 0.35, stein, nahk);
		// Aus der Nähe Brandflecken und Korn je Stein, sonst wirkt die Wand wie bedrucktes Papier
		float korn = texture(noise_tex, p * vec2(2.3, 3.1) + nr * 0.37).r + texture(noise_tex, p * 11.0).r - 1.0;
		c *= 1.0 + 0.30 * korn * (1.0 - smoothstep(0.003, 0.014, max(f.x, f.y)));
	}
	if (art == 9 || art == 10) {
		// Cortenstahl: Rostwolken und dunklere Ablaufspuren
		float wolke = texture(noise_tex, p * vec2(0.045, 0.060) + 0.13).r;
		float lauf = texture(noise_tex, p * vec2(0.55, 0.028) + 0.51).r;
		float korn = texture(noise_tex, p * 1.7).r;
		c = mix(c_b, c_a * vec3(1.18, 1.32, 1.25), smoothstep(0.32, 0.72, 0.6 * wolke + 0.4 * lauf)) * (0.88 + 0.24 * korn);
		// Tafelstöße in der Höhe wie am Theater: 0,5 m, 4,3 m, 7,35 m, 10,9 m
		vec4 ab = abs(vec4(p.y) - vec4(0.5, 4.3, 7.35, 10.9));
		float wy = max(f.y, 0.001);
		fg = max(fg, clamp((0.009 + 0.5 * wy - min(min(ab.x, ab.y), min(ab.z, ab.w))) / wy, 0.0, min(1.0, 0.018 / wy)));
	}
	if (art == 10) {
		// Lochblech: Lochraster 11 cm, der Durchmesser schwankt in Zickzackbändern von Tafel zu Tafel. Fern bleibt der Lochanteil
		const float LOCH = 0.11;
		float zick = abs(fract(p.x / 2.66) - 0.5) * 2.0;
		float hoch = fract((p.y - 0.9) / 3.3);
		float halb = LOCH * (0.17 + 0.23 * smoothstep(0.42, 0.05, abs(hoch - mix(0.28, 0.72, zick))));
		vec2 q = (fract(p / LOCH) - 0.5) * LOCH;
		float wl = max(f.x, f.y);
		float loch = mix(clamp(0.5 + (halb - length(q)) / wl, 0.0, 1.0), PI * halb * halb / (LOCH * LOCH), smoothstep(0.25, 0.7, wl / LOCH));
		c = mix(c, vec3(0.016, 0.012, 0.011), loch * 0.92);
	}
	if (art == 4) {
		// senkrecht gerillte Oberfläche, nur aus der Nähe aufgelöst; die Platten mit Kreuzfugen sind glatt und gesprenkelt
		float ril = abs(fract(p.x / 0.055) - 0.5) * 2.0;
		c *= verband == 0.0 || stoss.x < 0.5 ? 0.93 + 0.14 * texture(noise_tex, p * 0.9).r : mix(0.90, 0.72 + 0.36 * smoothstep(0.25, 0.75, ril), 1.0 - smoothstep(0.3, 0.8, f.x / 0.055));
	}
	float welle = 0.0;
	if (art == 5) {
		// Trapezblech mit senkrechten Sicken, stoss.x = Sickenabstand. Fern bleibt nur der Mittelwert stehen
		float pw = p.x / max(stoss.x, 0.01);
		float nahw = 1.0 - smoothstep(0.25, 0.7, f.x / max(stoss.x, 0.01));
		float t = abs(fract(pw) - 0.5) * 2.0;
		float tal = smoothstep(0.52, 0.72, t);
		welle = (smoothstep(0.50, 0.56, t) - smoothstep(0.70, 0.76, t)) * sign(fract(pw) - 0.5) * nahw;
		c *= mix(0.88, mix(1.0, 0.72, tal), nahw);
		fg = linie(p.y - reihe.y, reihe.x, fuge.x, f.y) * 0.6;
	}

	// Schmutz: breite Wolken, Ablauffahnen unter den Fugen, Spritzwasser am Fuß
	float gr = texture(noise_tex, p * vec2(0.013, 0.017) + 0.31).r;
	float fahne = texture(noise_tex, p * vec2(0.23, 0.011) + vec2(0.0, 0.17)).r;
	float unter = 1.0 - fract(r);
	float alt = COLOR.b;
	float dreck = schmutz * (0.10 * (gr - 0.5) + 0.16 * smoothstep(0.50, 0.85, fahne) * (0.45 + 0.55 * unter) + 0.22 * alt * (0.5 + gr));
	// Tafel für Tafel eine Spur anders, weil jede in einem eigenen Winkel zum Himmel hängt
	float eigen = (hash21(feld + 3.7) - 0.5) * (1.0 - smoothstep(0.3, 1.0, max(f.y / reihe.x, stoss.x > 0.0 ? f.x / stoss.x : 0.0)));
	c *= 1.0 + 0.035 * eigen;
	c = mix(c, vec3(0.115, 0.108, 0.092), clamp(dreck, 0.0, 0.6));
	if (moertel.x >= 0.0) {
		c = mix(c, moertel * (1.0 - 0.5 * clamp(dreck, 0.0, 0.6)), fg);
	} else {
		c *= 1.0 - fuge_dunkel * fg;
	}

	vec3 n = NORMAL;
	float nah = 1.0 - smoothstep(25.0, 140.0, d);
	if (nah > 0.0 && beule > 0.0) {
		vec2 q = p * vec2(0.21, 0.42) + feld * 0.37;
		float h0 = texture(noise_tex, q * 0.12).r;
		vec2 g = vec2(texture(noise_tex, q * 0.12 + vec2(0.004, 0.0)).r - h0, texture(noise_tex, q * 0.12 + vec2(0.0, 0.004)).r - h0);
		vec2 kipp = (vec2(hash21(feld), hash21(feld + 9.1)) - 0.5) * 0.010;
		// Richtung der Wand aus der Weltnormale, die Modelle bringen keine Tangenten mit
		vec3 nw = normalize(v_n);
		vec3 tw = normalize(vec3(nw.z, 0.0001, -nw.x));
		n = normalize((VIEW_MATRIX * vec4(nw + (tw * (g.x * 0.16 + kipp.x) + cross(nw, tw) * (g.y * 0.16 + kipp.y)) * beule * nah, 0.0)).xyz);
	}
	if ((art == 8 || art == 11) && nahk > 0.0) {
		// Gerundete Steinkanten: Neben der Fuge kippt die Fläche zur Fuge hin
		vec2 k = vec2(fract(stein_x + 0.5) - 0.5, fract(stein_y + 0.5) - 0.5) * vec2(breit, hoch);
		vec2 kante = sign(k) * (1.0 - smoothstep(fuge.yx, fuge.yx + 0.006, abs(k))) * step(vec2(0.0001), fuge.yx) * (1.0 - smoothstep(0.002, 0.007, max(f.x, f.y)));
		vec3 nw = normalize(v_n);
		vec3 tw = normalize(vec3(nw.z, 0.0001, -nw.x));
		n = normalize(n - (VIEW_MATRIX * vec4(tw * kante.x + cross(nw, tw) * kante.y, 0.0)).xyz * 0.45);
	}
	if (welle != 0.0) {
		vec3 nw = normalize(v_n);
		n = normalize(n + (VIEW_MATRIX * vec4(normalize(vec3(nw.z, 0.0001, -nw.x)) * welle * 0.8, 0.0)).xyz);
	}
	float nass = wetness * (0.6 + 0.4 * gr);
	ALBEDO = c * (1.0 - 0.18 * nass);
	NORMAL = n;
	ROUGHNESS = clamp(mix(rau + 0.18 * dreck + 0.25 * fg, rau * 0.55, nass), 0.05, 1.0);
	METALLIC = metall * (1.0 - fg);
	if (art == 2) {
		// Nachts stehen die Schornsteine im weißen Licht der Bodenstrahler, auf drei Nachtfotos zu sehen: unten hell, nach oben abnehmend
		float schein = 0.10 + 0.90 * exp(-max(p.y - 11.0, 0.0) / 24.0) * smoothstep(7.0, 13.0, p.y);
		EMISSION = c * vec3(0.88, 0.97, 1.0) * schein * 0.75 * smoothstep(0.25, 0.8, night);
	}
	SPECULAR = 0.5;
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.35;
}
