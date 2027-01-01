shader_type spatial;
render_mode unshaded, cull_back;

// Innenraum der Haupthalle im Elbepark. Das Licht ist beim Bau des Modells gerechnet (tools/blender/einkauf/halle.py), der offene Himmel zählt
// innen nicht mit, sonst leuchteten Decken und Wände am Tag blau.
//   UV      Lage in Metern
//   COLOR.r Umgebungsverdeckung, COLOR.g Fugen an/aus, COLOR.b Tageslicht aus den Oberlichtern, COLOR.a Lampenlicht
// Mit laden = 1 ein gerechneter Laden hinter der Scheibe, Belegung wie in wtc_glas.gdshader: UV ab Raummitte und Oberkante der Scheibe,
// COLOR.b Zufallswert, COLOR.a halbe Raumbreite / 8. Die Auslagen sind frei erfunden und tragen keine Zeichen.

global uniform float night;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.5);               // linear
uniform vec3 farbe2 = vec3(0.5);
uniform vec2 platte = vec2(0.6, 0.3);
uniform float fuge = 0.0;
uniform float versatz = 0.0;
uniform float ton = 0.0;
uniform float fleck = 0.05;
uniform float einleger = 0.0;                 // dunkle Quadrate im Fliesenboden
uniform float spiegel = 0.0;                  // polierter Boden: Lichter der Decke spiegeln sich
uniform float selbst = 0.0;                   // Leuchten und Schilder
uniform float himmel = 0.0;                   // Oberlicht: folgt dem Tageslicht
uniform float laden = 0.0;
uniform float fuss = 2.88;                    // Oberkante der Scheibe über dem Fußboden des Ladens
uniform float aussen = 0.0;                   // 1 = Schaufenster an der Straße: Himmel statt Hallenlicht in der Scheibe, nachts teils nur Notlicht

varying vec3 v_w;
varying vec3 v_n;

float h21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

vec3 ware(float h) {
	vec3 a = mix(vec3(0.46, 0.43, 0.38), vec3(0.07, 0.08, 0.11), step(0.30, h));
	a = mix(a, vec3(0.34, 0.06, 0.05), step(0.52, h));
	a = mix(a, vec3(0.10, 0.20, 0.34), step(0.64, h));
	a = mix(a, vec3(0.50, 0.33, 0.12), step(0.78, h));
	return mix(a, vec3(0.12, 0.26, 0.15), step(0.91, h));
}

// Wand mit Regalen oder Kleiderstangen. q: Lage auf der Wand in Metern, y ab Fußboden. klar: 0 in der Ferne, dort bleibt der Mittelwert
vec3 regal(vec2 q, float typ, float s, vec3 wand, float klar) {
	if (q.y > 2.25) {
		return wand;
	}
	if (typ < 0.5) {                                   // Kleidung in zwei Reihen, gruppenweise in einem Ton
		float reihe = step(1.2, q.y);
		float y = q.y - reihe * 1.12;
		float gruppe = floor(q.x / 0.85);
		float hg = h21(vec2(gruppe, reihe + s * 17.0));
		float hb = h21(vec2(floor(q.x / 0.065), reihe + 3.0));
		vec3 stoff = ware(hg) * (0.65 + 0.7 * hb);
		float lang = 0.22 + 0.30 * hg + 0.05 * hb;
		float da = step(lang, y) * step(y, 1.02) * step(0.08, fract(q.x / 0.85)) * step(0.16, hg);
		return mix(mix(wand * 0.8, ware(hg), 0.45), mix(wand, stoff, da), klar);
	}
	float fach = floor(q.y / 0.375);
	float y = fract(q.y / 0.375);
	float breit = mix(0.05, 0.15, h21(vec2(fach, floor(q.x / 1.2) + s * 9.0)));
	float i = floor(q.x / breit);
	float hi = h21(vec2(i, fach + s * 31.0));
	vec3 gut = ware(h21(vec2(floor(i / 4.0), fach + s * 7.0))) * (0.7 + 0.7 * hi);
	float da = step(0.10, y) * step(y, 0.55 + 0.35 * hi) * step(0.06, fract(q.x / 1.2));
	vec3 bord = mix(wand * 0.35, wand * 0.9, step(y, 0.07));
	return mix(mix(bord, vec3(0.24, 0.20, 0.17), 0.6), mix(bord, gut, da), klar);
}

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

void fragment() {
	float tag = 1.0 - night;
	float kraft = mix(0.92, 0.50, night);       // nachts stellt sich das Auge auf weniger Licht ein
	if (laden > 0.5) {
		float h = COLOR.b;
		float hb = max(COLOR.a * 8.0, 0.4);
		float typ = h21(vec2(h * 91.0, 3.0));
		vec3 n = normalize(v_n);
		vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
		vec3 rechts = normalize(vec3(n.z, 0.0, -n.x) + vec3(1e-5));
		float cz = max(-dot(rd, n), 0.03);
		vec2 d = vec2(dot(rd, rechts), rd.y) / cz;
		vec2 p = vec2(UV.x, UV.y + fuss);              // y ab Fußboden
		const float tief = 7.5;
		float hoch = fuss + 0.17;
		float zs = abs(d.x) > 1e-4 ? ((d.x > 0.0 ? hb : -hb) - p.x) / d.x : 1e3;
		float zy = abs(d.y) > 1e-4 ? ((d.y > 0.0 ? hoch : 0.0) - p.y) / d.y : 1e3;
		float z = clamp(min(min(zs, zy), tief), 0.0, tief);
		vec2 q = p + d * z;
		float fw = max(fwidth(UV.x), fwidth(UV.y)) * (1.0 + z * 0.35);
		float klar = 1.0 - smoothstep(0.02, 0.09, fw);
		vec3 wand = mix(vec3(0.60, 0.57, 0.52), mix(vec3(0.16, 0.14, 0.13), ware(h21(vec2(h * 37.0, 8.0))), 0.6), step(0.62, h21(vec2(h * 53.0, 1.0))));
		vec3 raum;
		float leuchtet = 0.0;
		if (zy <= zs && zy < tief) {
			if (d.y > 0.0) {                                // Decke mit Strahlern in Reihen
				raum = vec3(0.56, 0.54, 0.50);
				vec2 g = vec2(fract(q.x / 1.3 + h) - 0.5, fract(z / 1.5) - 0.5) * vec2(1.3, 1.5);
				leuchtet = (1.0 - smoothstep(0.05, 0.05 + 2.0 * fw + 0.02, length(g))) * mix(0.25, 1.0, klar);
			} else {
				raum = mix(vec3(0.30, 0.22, 0.14), vec3(0.22, 0.22, 0.23), step(0.5, typ));
				raum *= 0.9 + 0.2 * h21(vec2(floor(q.x / 0.18), floor(z / 1.1)));
			}
		} else if (zs < tief) {
			raum = regal(vec2(z, q.y), typ, h + 0.3, wand, klar) * 0.88;
		} else {
			raum = regal(q, typ, h, wand, klar);
			raum = mix(raum, vec3(0.75, 0.72, 0.66), step(2.35, q.y) * step(q.y, 2.75) * step(abs(q.x), hb * 0.45));      // helles leeres Feld über der Kasse
		}
		// Ständer und Tische im Raum, hinten zuerst
		for (int k = 1; k >= 0; k--) {
			float zc = k == 0 ? 1.9 : 4.2;
			if (z > zc) {
				vec2 a = p + d * zc;
				float feld = floor(a.x / 1.7 + h * 5.0 + float(k) * 0.5);
				float hf = h21(vec2(feld, float(k) * 7.0 + h * 61.0));
				float fx = abs(fract(a.x / 1.7 + h * 5.0 + float(k) * 0.5) - 0.5) * 1.7;
				if (hf > 0.28 && abs(a.x) < hb - 0.2 && fx < 0.62) {
					if (typ < 0.5) {                          // Kleiderständer
						float hb2 = h21(vec2(floor(a.x / 0.06), feld));
						if (a.y < 1.30 && a.y > 0.42 + 0.12 * hb2) { raum = mix(ware(hf) * 0.9, ware(fract(hf * 7.3)) * (0.6 + 0.8 * hb2), klar); leuchtet = 0.0; }
						else if (a.y < 1.36 && a.y >= 1.30) { raum = vec3(0.35); leuchtet = 0.0; }
					} else {                                   // Tisch mit Stapeln
						float st = 0.84 + 0.30 * h21(vec2(floor(a.x / 0.22), feld + 2.0));
						if (a.y < 0.80) { raum = a.y > 0.72 ? vec3(0.42, 0.36, 0.28) : mix(vec3(0.16, 0.13, 0.11), ware(hf) * 0.5, 0.4); leuchtet = 0.0; }
						else if (a.y < st) { raum = ware(h21(vec2(floor(a.x / 0.22), floor(a.y / 0.045) * 0.3 + feld))) * 1.1; leuchtet = 0.0; }
					}
				}
			}
		}
		float warm = h21(vec2(h * 19.0, 4.0));
		vec3 lampe = mix(vec3(1.0, 0.88, 0.70), vec3(0.96, 0.98, 1.0), warm);
		float fr = 0.045 + 0.90 * pow(1.0 - clamp(cz, 0.0, 1.0), 5.0);
		vec3 aus = raum * lampe * (1.05 - 0.45 * z / tief) * mix(0.75, 1.0, smoothstep(0.0, 1.2, q.y)) + lampe * leuchtet * 1.3;
		float an = mix(1.0, mix(0.72, mix(0.20, 1.0, step(0.38, h21(vec2(h * 71.0, 2.0)))), night), aussen);
		vec3 davor = mix(vec3(0.48, 0.43, 0.34), vec3(0.42, 0.50, 0.60) * (1.0 - 0.95 * night), aussen);
		ALBEDO = (aus * an * (1.0 - fr) + davor * fr * 0.8) * kraft;
	} else if (selbst > 0.0) {
		ALBEDO = farbe * selbst * mix(kraft, 1.25 * tag + 0.006, himmel) * COLOR.r;
	} else {
		vec3 col = farbe;
		float fw = max(max(fwidth(UV.x), fwidth(UV.y)), 1e-5);
		float glatt = 1.0;
		if (fuge > 0.0 && (COLOR.g > 0.5 || platte.x > 5.0)) {
			vec2 p = UV / platte;
			p.x += versatz * mod(floor(p.y), 2.0);
			vec2 z = floor(p);
			float nah = 1.0 - smoothstep(0.25, 0.75, fw / platte.y);
			float h = h21(z + 0.5);
			col = mix(farbe, farbe2, mix(0.4, h, nah)) * (1.0 + (h21(z + 7.3) - 0.5) * ton * nah);
			vec2 d = (0.5 - abs(fract(p) - 0.5)) * platte;
			float br = max(fuge, fw * 0.5);
			float f = (1.0 - smoothstep(br - fw * 0.5, br + fw * 0.5, min(d.x, d.y))) * min(fuge / br, 1.0);
			col *= 1.0 - 0.45 * f;
			glatt = 1.0 - 0.6 * f;
			if (einleger > 0.0) {
				vec2 e = UV / vec2(2.4, 1.8);
				e.x += 0.5 * mod(floor(e.y), 2.0);
				vec2 g = abs(fract(e) - 0.5) * vec2(2.4, 1.8) - vec2(0.15);
				float q = (1.0 - smoothstep(-fw * 0.5, fw * 0.5, max(g.x, g.y))) * (1.0 - smoothstep(0.12, 0.5, fw));
				col = mix(col, vec3(0.030, 0.028, 0.030), q);
			}
		}
		col *= 1.0 + (texture(noise_tex, UV * 0.11).r - 0.5) * 2.0 * fleck;
		// Lampen warm, Tageslicht kühler; senkrechte Flächen bekommen je nach Richtung etwas weniger ab, sonst verschwänden die Kanten
		vec3 n = normalize(v_n);
		float seite = 1.0 - 0.10 * abs(n.x) - 0.04 * abs(n.z);
		vec3 licht = vec3(1.0, 0.89, 0.71) * COLOR.a * seite * kraft + vec3(0.80, 0.90, 1.0) * COLOR.b * tag * 0.75;
		if (night > 0.0) {
			// Ohne Tageslicht zeichnen sich die Strahler ab: Lichtkreise im Raster der Deckenstrahler, dazwischen und in den Ecken wird es dunkler
			vec2 k = abs(fract((UV - vec2(2.0, 118.9)) / vec2(3.2, 3.4) + 0.5) - 0.5) * vec2(3.2, 3.4);
			float kreis = n.y > 0.5 && spiegel > 0.0 ? mix(0.50, 1.22, 1.0 - smoothstep(0.25, 1.65, length(k))) : mix(0.86, 0.70, step(n.y, -0.5));
			licht *= mix(1.0, kreis * mix(0.55, 1.0, COLOR.r), night);
		}
		vec3 aus = col * licht * mix(0.30, 1.0, COLOR.r);
		if (spiegel > 0.0) {
			vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
			float steil = clamp(-rd.y, 0.0, 1.0);
			float fr = 0.035 + 0.55 * pow(1.0 - steil, 5.0);
			vec2 p = v_w.xz + rd.xz * (4.4 / max(steil, 0.05));      // Spiegelpunkt auf der Decke
			float weich = 0.16 + 0.10 / max(steil, 0.08);
			vec2 a = abs(fract(p / 3.2) - 0.5) * 3.2;
			float punkt = 1.0 - smoothstep(0.05, weich, length(a));
			float decke = 0.34 + 0.16 * texture(noise_tex, p * 0.03).r;
			aus += (vec3(1.0, 0.90, 0.72) * (decke * COLOR.a + punkt * 1.1) * kraft + vec3(0.8, 0.9, 1.0) * COLOR.b * tag * 0.5) * fr * spiegel * glatt;
		}
		ALBEDO = aus;
	}
}
