shader_type spatial;
// Grabsteine und Grabbeete der Annenfriedhöfe, alle Formen und Gesteine in einem Stoff (Netze: tools/loebtau/kirchen/grabsteine.py).
// COLOR = (Verdeckung, poliert, Schriftfeld, 1 Stein / 0 Beetfläche), UV = Lage im Schriftfeld, v von oben nach unten.
// INSTANCE_CUSTOM = (Gestein/8, Alter 0..1, Zufall 0..1, Beetart/8). Gestein: 0 schwarzer, 1 grauer, 2 rötlicher Granit, 3 Sandstein,
// 4 Marmor, 5 Holz. Beetart: 0 Erde mit Pflanzen, 1 Bodendecker, 2 Kies, 3 Abdeckplatte.
// Die Schrift ist mit Absicht unleserlich: Striche nach Zufall, keine Buchstaben.

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D korn_tex : filter_linear_mipmap_anisotropic, repeat_enable;
// Sichtbar von x bis y Meter um die Kamera; jeder Stein wechselt die Stufe als Ganzes. y = 0: keine Grenze (Schattenkörper)
uniform vec2 band = vec2(0.0);

varying vec3 lok;                 // Lage am Stein in Metern, das Muster bleibt so am Stein
varying vec3 lnor;
varying flat vec4 wert;

float h11(float x) { return fract(sin(x * 127.1 + 3.7) * 43758.5453); }
float h21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

void vertex() {
	wert = INSTANCE_CUSTOM;
	lnor = NORMAL;
	lok = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	if (band.y > 0.0) {
		float d = distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
		if (d < band.x || d >= band.y) {
			VERTEX = vec3(0.0);       // alle Ecken in einem Punkt: Der Stein wird nicht gezeichnet
		}
	}
}

void fragment() {
	vec3 ln = normalize(lnor);
	vec3 an = abs(ln);
	vec2 p = an.y > 0.72 ? lok.xz : (an.x > an.z ? lok.zy : lok.xy);
	float z = wert.b * 13.0;
	int stein = int(wert.r * 8.0 + 0.5);
	float alt = wert.g;
	float fw = max(max(fwidth(lok.x), fwidth(lok.y)), fwidth(lok.z));
	float nah = 1.0 - smoothstep(0.004, 0.014, fw);
	float n1 = texture(noise_tex, p * 0.55 + z).r;
	float n2 = texture(noise_tex, p * 2.1 + z * 1.7).r;
	float n3 = texture(noise_tex, p * 6.3 + z * 0.6).r;
	vec2 korn = texture(korn_tex, p * 1.6 + z).xy * 2.0 - 1.0;
	float pol = COLOR.g;
	vec3 c;
	float rau = 0.85;
	float bump = 0.5;
	if (stein <= 2) {
		c = stein == 0 ? vec3(0.020, 0.021, 0.024) : (stein == 1 ? vec3(0.185, 0.185, 0.182) : vec3(0.185, 0.098, 0.078));
		// Körner von sieben Millimetern, aus der Ferne ihr Mittelwert
		float k = mix(0.5, h21(floor(p * 140.0) + 7.0), nah);
		c *= 0.72 + 0.56 * k;
		c += step(0.93, k) * nah * (stein == 0 ? 0.035 : 0.12);
		// Gebrochene Seiten sind heller und matt, die geschliffene Schauseite spiegelt
		c = mix(c * 1.35 + 0.035, c, pol);
		rau = mix(0.82, 0.16 + 0.22 * alt, pol);
		bump = mix(0.9, 0.03, pol);
	} else if (stein == 3) {
		c = mix(vec3(0.36, 0.285, 0.185), vec3(0.27, 0.225, 0.165), n1);
		c *= 0.86 + 0.3 * n3;
		bump = 0.75;
	} else if (stein == 4) {
		c = vec3(0.50, 0.495, 0.47) * (0.90 + 0.16 * smoothstep(0.35, 0.65, n1));
		rau = mix(0.75, 0.42, pol * (1.0 - alt));
		bump = 0.2;
	} else {
		float m = texture(noise_tex, vec2(p.x * 7.0, p.y * 0.6) + z).r;
		c = vec3(0.150, 0.092, 0.050) * (0.6 + 0.8 * m);
		c = mix(c, vec3(0.17, 0.16, 0.145), alt * 0.8);
	}
	// Verwitterung: Oberseiten und Ablaufbahnen dunkel, Fuß grün, Flechten in runden Flecken. Poliertes nimmt wenig an
	float haft = mix(1.0, 0.22, pol * step(float(stein), 2.5));
	float oben = smoothstep(0.35, 0.9, ln.y);
	float bahn = smoothstep(0.52, 0.70, texture(noise_tex, vec2(p.x * 1.9, p.y * 0.13) + z).r) * (1.0 - an.y);
	float schmutz = clamp(alt * (0.30 + oben * 0.75 + bahn * 0.6) + (n1 - 0.5) * 0.7 * alt, 0.0, 1.0) * haft;
	c = mix(c, vec3(0.060, 0.057, 0.050) * (0.7 + 0.6 * n3), schmutz * (stein == 0 ? 0.2 : 0.75));
	float moos = smoothstep(0.55, 0.0, lok.y + (n2 - 0.5) * 0.35) * (0.15 + 0.85 * alt) * smoothstep(0.38, 0.62, n2) * haft;
	c = mix(c, vec3(0.045, 0.062, 0.022) * (0.6 + 0.8 * n3), moos * 0.8);
	float flechte = smoothstep(0.66, 0.72, n2) * smoothstep(0.35, 0.8, alt) * haft * step(float(stein), 4.5);
	c = mix(c, mix(vec3(0.27, 0.28, 0.22), vec3(0.33, 0.24, 0.06), step(0.6, h11(z))), flechte * 0.7);
	rau = mix(rau, 0.95, max(max(schmutz, moos), flechte));
	bump = mix(bump, 0.8, max(moos, flechte));

	if (COLOR.b > 0.5 && nah > 0.0) {
		// Schriftfeld: zwei bis fünf Zeilen aus Strichgruppen, vertieft oder vergoldet
		float zeilen = 3.0 + floor(h11(z + 1.0) * 3.0);
		float zv = UV.y * zeilen;
		float r = floor(zv);
		float v = fract(zv);
		float weit = (r == 1.0 ? 0.9 : 0.35 + 0.45 * h11(r + z * 3.0));
		float x = (UV.x - 0.5) / weit + 0.5;
		float hoch = r == 1.0 ? 0.62 : 0.42;
		float sp = x * weit * (r == 1.0 ? 26.0 : 40.0);
		float b = floor(sp);
		float h = h21(vec2(b, r) + z);
		float strich = step(0.22, fract(sp)) * step(0.13, h) * step(abs(v - 0.5), hoch * 0.5) * step(0.0, x) * step(x, 1.0);
		strich *= step(0.35, h21(vec2(b, floor(v * 7.0)) + r * 5.0 + z)) * step(0.12, h11(r * 7.0 + z));
		strich *= nah * mix(1.0, 0.35, alt * step(2.5, float(stein)));
		vec3 farbe = stein == 0 ? (h11(z + 4.0) > 0.45 ? vec3(0.42, 0.30, 0.10) : vec3(0.40)) : (stein == 5 ? vec3(0.42, 0.40, 0.36) : c * 0.32);
		c = mix(c, farbe, strich * 0.85);
		rau = mix(rau, 0.5, strich);
	}
	float ao = COLOR.r * mix(0.45, 1.0, smoothstep(-0.02, 0.22, lok.y));

	if (COLOR.a < 0.5) {
		int art = int(wert.a * 8.0 + 0.5);
		float kl = n3 * 0.6 + n2 * 0.4;
		ao = 1.0;
		pol = 0.0;
		rau = 0.95;
		bump = 1.2;
		if (art == 0) {
			c = vec3(0.060, 0.042, 0.029) * (0.45 + 1.1 * kl);
			c = mix(c, vec3(0.040, 0.060, 0.020) * (0.5 + kl), smoothstep(0.50, 0.62, n2) * 0.6);
		} else if (art == 1) {
			float bl = texture(noise_tex, p * 11.0 + z).r;
			c = mix(vec3(0.018, 0.032, 0.012), vec3(0.060, 0.100, 0.034), smoothstep(0.34, 0.68, bl)) * (0.75 + 0.5 * n1);
			bump = 1.8;
		} else if (art == 2) {
			float k = mix(0.5, h21(floor(p * 70.0) + 3.0), nah);
			c = mix(vec3(0.20, 0.19, 0.175), vec3(0.34, 0.31, 0.27), h11(z + 2.0)) * (0.55 + 0.75 * k);
		} else {
			c = mix(vec3(0.19, 0.19, 0.187), vec3(0.030, 0.031, 0.034), step(0.5, h11(z + 5.0))) * (0.85 + 0.3 * n3);
			rau = 0.35;
			bump = 0.05;
		}
		// Laub und Nadeln, im Schatten der Bäume liegt immer etwas
		c = mix(c, vec3(0.115, 0.070, 0.032) * (0.6 + 0.8 * n3), smoothstep(0.64, 0.70, texture(noise_tex, p * 4.1 + z * 2.0).r) * 0.75);
	}
	ALBEDO = c * mix(1.0, 0.68, wetness * (1.0 - pol * 0.5));
	ROUGHNESS = mix(rau, rau * 0.45, wetness);
	SPECULAR = 0.45;
	AO = ao;
	AO_LIGHT_AFFECT = 0.25;
	// Korn quer zur Fläche, im Raum der Kamera genügt eine beliebige Tangente
	vec3 t = normalize(cross(NORMAL, vec3(0.31, 0.92, 0.24)));
	NORMAL = normalize(NORMAL + (t * korn.x + cross(NORMAL, t) * korn.y) * bump * 0.55 * mix(0.35, 1.0, nah));
}
