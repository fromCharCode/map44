shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Fensterscheiben der Einzelbauten in den Stadtteilen: Hinter jeder Scheibe liegt ein gerechneter Raum, der sich mit dem Blick verschiebt.
// Die Modelle (tools/blender/stadtteile) liefern je Eckpunkt
//   UV      Lage in Metern, waagerecht ab Raummitte, senkrecht ab Oberkante der Scheibe (nach unten negativ)
//   COLOR.r Helligkeit des Raums, COLOR.g Raumart / 16, COLOR.b Zufallswert (gleiche Werte schalten gemeinsam), COLOR.a halbe Raumbreite / 8
// Raumart: 0 Wohnen, 1 Laden, 2 Gastraum, 3 Saal, 4 Werkhalle, 5 Boden und Lager

global uniform float night;
global uniform float lit_frac;

float h11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

float h21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

void fragment() {
	int art = int(COLOR.g * 16.0 + 0.5);
	float hb = COLOR.a * 8.0;
	float h = COLOR.b;
	float hz = h11(h * 91.0 + 3.0);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 rechts = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-5));
	vec3 blick = -normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	float cz = max(-dot(blick, n), 0.03);
	vec2 d = vec2(dot(blick, rechts), blick.y) / cz;      // Versatz je Meter Tiefe
	vec2 p = UV;
	float fw = max(fwidth(UV.x), fwidth(UV.y));
	float klar = 1.0 - smoothstep(0.05, 0.16, fw);        // Einzelheiten, solange sie größer als ein Bildpunkt sind

	bool ohne = UV.y > 0.02;                              // Scheibe ohne Raumangabe: dunkles Glas, nachts ein Lichtfeld
	// Raumkasten: Tiefe, Fußboden unter und Decke über der Oberkante der Scheibe
	float tief = 4.3;
	float boden = -2.75;
	float decke = 0.25;
	if (art == 1) { tief = 5.0; boden = -3.6; decke = 0.3; }
	else if (art == 2) { tief = 6.5; boden = -3.1; decke = 0.35; }
	else if (art == 3) { tief = 14.0; boden = -6.5; decke = 1.2; }
	else if (art == 4) { tief = 16.0; boden = -3.4; decke = 0.35; }
	float zs = abs(d.x) > 1e-4 ? ((d.x > 0.0 ? hb : -hb) - p.x) / d.x : 1e3;
	float zy = abs(d.y) > 1e-4 ? ((d.y > 0.0 ? decke : boden) - p.y) / d.y : 1e3;
	float z = max(min(min(zs, zy), tief), 0.0);
	vec2 q = p + d * z;
	vec3 wand = art == 4 ? vec3(0.50, 0.49, 0.45) : (art == 1 ? vec3(0.62, 0.58, 0.48) : mix(vec3(0.62, 0.55, 0.43), vec3(0.66, 0.65, 0.61), hz));
	vec3 holz = mix(vec3(0.13, 0.075, 0.045), vec3(0.27, 0.18, 0.11), h11(h * 57.0));
	vec3 raum = wand;
	float leuchtet = 0.0;
	if (z == zy && z < tief) {
		raum = d.y > 0.0 ? vec3(0.68, 0.67, 0.63) : (art == 4 ? vec3(0.22, 0.21, 0.20) : holz);
		if (d.y > 0.0 && art == 4) {      // Leuchtenreihen und Unterzüge an der Hallendecke
			float r = abs(fract(z / 2.7) - 0.5) * 2.7;
			leuchtet = step(r, 0.10) * step(abs(fract(q.x / 1.8) - 0.5), 0.36);
			raum *= 1.0 - 0.45 * step(1.15, r);
		}
	} else if (z == zs && z < tief) {
		raum *= 0.86;
		if (art == 1 || art == 2) { raum = mix(raum, vec3(0.16, 0.24, 0.33), 0.5 * klar * step(abs(q.y - boden - 1.35), 0.10)); }
	} else if (art == 0 || art == 5) {                    // Rückwand: Tür oder Schrank, Bild
		float m = (h11(h * 23.0) - 0.5) * hb * 1.2;
		raum = mix(raum, holz * 1.3, step(abs(q.x - m), 0.55) * step(q.y, boden + 2.05));
		raum = mix(raum, mix(holz, vec3(0.30, 0.32, 0.28), step(abs(q.x + m), 0.30)), step(abs(q.x + m), 0.36) * step(abs(q.y - boden - 1.65), 0.27) * klar);
	} else if (art == 1) {                                // Wandregal mit Ware
		vec2 g = vec2(q.x / 0.16, (q.y - boden) / 0.40);
		vec2 c = floor(g);
		float hc = h21(c + h * 31.0);
		vec3 w = mix(vec3(0.52, 0.42, 0.22), mix(vec3(0.45, 0.10, 0.06), vec3(0.14, 0.24, 0.20), step(0.5, h11(hc * 77.0))), step(0.45, hc));
		w = mix(vec3(0.10, 0.07, 0.05), w, step(fract(g.y), 0.35 + 0.45 * hc) * step(0.08, fract(g.x)));
		raum = mix(raum, mix(vec3(0.24, 0.17, 0.11), w, klar), step(g.y, 6.0));
	} else if (art == 3) {                                // gegenüberliegende Saalwand mit hellen Bogenfenstern
		float x = abs(fract(q.x / 3.2) - 0.5) * 3.2;
		raum = mix(raum, vec3(1.6, 1.7, 1.8) * (1.0 - night), step(length(vec2(x, max(q.y + 1.2, 0.0))), 0.8) * step(-4.6, q.y));
	} else if (art == 4) {
		float x = abs(fract(q.x / 1.8) - 0.5) * 1.8;
		raum = mix(raum, vec3(1.5, 1.6, 1.7) * (1.0 - night), step(x, 0.62) * step(-2.3, q.y) * step(q.y, -0.1));
	}
	// Einrichtung auf Ebenen im Raum, von hinten nach vorn
	if (art == 1 || art == 2) {
		float zt = art == 1 ? 2.6 : 2.0;
		vec2 a = p + d * zt;
		if (zt < z && a.y < boden + (art == 1 ? 1.05 : 0.76) && abs(a.x) < hb * (art == 1 ? 0.7 : 0.95)) {
			raum = art == 1 ? vec3(0.36, 0.30, 0.22) : mix(holz, vec3(0.70, 0.68, 0.62), step(boden + 0.70, a.y) * step(fract(a.x / 1.5), 0.6));
		}
		float zl = 1.7;                                   // Hängeleuchten
		vec2 b = p + d * zl;
		float lx = (fract(b.x / 1.7 + h) - 0.5) * 1.7;
		if (zl < z && length(vec2(lx, (b.y + 0.62) * 1.5)) < 0.19) { raum = vec3(0.75, 0.58, 0.30); leuchtet = 1.0; }
		else if (zl < z && abs(lx) < 0.012 && b.y > -0.6) { raum = vec3(0.03); }
	}
	if (art == 4) {
		float zp = 4.2;                                   // Stützenreihe
		vec2 a = p + d * zp;
		if (zp < z && abs(fract(a.x / 5.4 + 0.5) - 0.5) * 5.4 < 0.24) { raum = vec3(0.46, 0.45, 0.42); leuchtet = 0.0; }
	}
	if (art == 1) {                                       // Auslage hinter der Scheibe: Schachteln, Flaschen, Tafeln
		for (int i = 1; i >= 0; i--) {
			float za = 0.38 + 0.34 * float(i);
			vec2 a = p + d * za;
			float s = 0.24 + 0.10 * float(i);
			float c = floor(a.x / s + h * 7.0);
			float hc = h21(vec2(c, float(i) + h * 19.0));
			float ho = -2.80 + 0.22 * float(i) + (0.12 + 0.55 * hc * hc);
			float br = 0.5 * s * (0.55 + 0.4 * h11(hc * 9.0));
			float ax = (fract(a.x / s + h * 7.0) - 0.5) * s;
			vec3 w = hc < 0.35 ? vec3(0.58, 0.54, 0.40) : (hc < 0.6 ? vec3(0.42, 0.29, 0.13) : (hc < 0.8 ? vec3(0.16, 0.24, 0.15) : vec3(0.45, 0.12, 0.09)));
			float in_w = za < z ? step(a.y, ho) * step(abs(ax), a.y > ho - 0.10 && hc > 0.6 ? br * 0.35 : br) : 0.0;
			raum = mix(raum, mix(vec3(0.33, 0.27, 0.18), w * (0.75 + 0.35 * step(ax, 0.0)), klar), in_w);
			leuchtet *= 1.0 - in_w;
		}
	} else if (art == 2) {                                // Topfpflanzen auf der Fensterbank
		vec2 a = p + d * 0.35;
		float s = 0.95;
		float c = floor(a.x / s + h * 5.0);
		float hc = h21(vec2(c, h * 13.0));
		vec2 e = vec2((fract(a.x / s + h * 5.0) - 0.5) * s + (hc - 0.5) * 0.2, a.y + 2.25);
		float wi = atan(e.x, e.y + 0.02);
		float r = (0.55 + 0.75 * hc) * (0.55 + 0.45 * abs(sin(wi * (5.0 + 4.0 * hc) + hc * 6.0))) * (1.0 - 0.35 * abs(wi));
		float gr = step(length(e), r) * step(-0.05, e.y) * step(0.25, hc) * step(0.35, z);
		raum = mix(raum, vec3(0.045, 0.085, 0.030) * (0.6 + 0.8 * abs(sin(wi * 9.0 + hc * 6.0))), gr * mix(0.5, 1.0, klar));
		leuchtet *= 1.0 - gr;
	}
	// Vorhänge: Tüll oder Schals in Wohnungen, schwere Schals im Saal
	float stoff = 0.0;
	vec3 stoff_c = vec3(0.70, 0.69, 0.64);
	float dicht = 0.62;
	float falte = 0.80 + 0.20 * sin(p.x * 62.0 + 2.5 * sin(p.x * 11.0 + h * 40.0));
	if (art == 0) {
		float halb = hb - 1.0;                            // halbe Scheibenbreite
		float ha = h11(h * 131.0);
		stoff = ha < 0.40 ? smoothstep(0.50, 0.53, abs(p.x) / halb) : (ha < 0.62 ? 1.0 : (ha < 0.75 ? step(-0.55 - hz * 0.4, p.y) : 0.0));
		dicht = ha < 0.40 ? 0.80 : (ha < 0.62 ? 0.50 : 0.92);
	} else if (art == 3) {
		float halb = 0.95;
		stoff = smoothstep(0.60, 0.63, abs(p.x) / halb);
		stoff_c = vec3(0.26, 0.035, 0.030);
		dicht = 1.0;
	}
	falte = mix(0.85, falte, klar);
	stoff *= dicht;

	float tag = 1.0 - night;
	float an = art == 1 || art == 2 ? smoothstep(0.02, 0.10, lit_frac) : step(h, lit_frac * 0.7);
	vec3 lampe = art == 4 ? vec3(0.95, 0.98, 1.0) : (art == 1 ? vec3(1.0, 0.84, 0.62) : mix(vec3(1.0, 0.70, 0.40), vec3(1.0, 0.84, 0.62), hz));
	float hell = mix(0.16, 0.030, sqrt(clamp(z / tief, 0.0, 1.0))) * (art == 1 ? 2.2 : 1.0) * COLOR.r;
	vec3 innen = raum * hell * tag + raum * lampe * an * night * (art == 0 ? 0.55 : 0.75) * (1.0 - 0.35 * z / tief);
	innen += lampe * leuchtet * (0.30 * tag * step(0.5, float(art)) * an + 0.9 * night * an);
	float fres = 0.13 + 0.87 * pow(max(1.0 - clamp(cz, 0.0, 1.0), 0.0), 5.0);
	float durch = 0.86 * (1.0 - fres);
	vec3 st = stoff_c * falte;
	EMISSION = mix(innen * durch, st * lampe * an * night * 0.42 * durch, stoff);
	ALBEDO = mix(vec3(0.008), st * durch * 0.50, stoff);

	if (ohne) {
		EMISSION = lampe * night * step(h, lit_frac * 0.7) * 0.25 + wand * 0.03 * tag;
		ALBEDO = vec3(0.012);
	}

	// Alte Scheiben sitzen nie ganz in einer Ebene: Jede wirft ein etwas anderes Stück Himmel zurück
	float feld = art == 4 ? h21(floor(UV / vec2(0.55, 0.62)) + h * 17.0) : hz;
	float f2 = h11(feld * 53.0 + 1.0);
	float kipp = art == 4 ? 0.030 : 0.012;
	vec3 nn = normalize(n + rechts * ((feld - 0.5) * kipp) + vec3(0.0, (f2 - 0.5) * kipp, 0.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz);
	ROUGHNESS = 0.0;
	SPECULAR = 0.75;
	METALLIC = 0.0;
}
