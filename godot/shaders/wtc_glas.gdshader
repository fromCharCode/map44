shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back, specular_occlusion_disabled;

// Verglasung des World Trade Centers: gerechneter Büroraum hinter der Scheibe, davor die Spiegelung des Himmels (moderne_himmel.gdshaderinc).
// Belegung wie in haus_glas.gdshader:
//   UV      Lage in Metern, waagerecht ab Raummitte, senkrecht ab Oberkante der Scheibe (nach unten negativ)
//   COLOR.r Helligkeit des Raums, COLOR.g Raumart / 16, COLOR.b Zufallswert (gleiche Werte schalten gemeinsam), COLOR.a halbe Raumbreite / 8
// Raumart: 0 Büro, 1 Laden, 2 Halle und Treppenhaus (dunkel, ohne Sonnenschutz)

global uniform float night;
global uniform float lit_frac;

#include "res://shaders/moderne_himmel.gdshaderinc"

uniform float vorn = 0.11;                    // Spiegelung bei senkrechtem Blick
uniform vec3 spiegel_ton = vec3(1.0);
uniform vec3 durch_ton = vec3(1.0);             // Farbe des Glases in der Durchsicht
uniform float gegen = 0.26;                   // Höhe der Bebauung gegenüber (Sinus der Blickhöhe)

varying vec3 v_w;

float h11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	int art = int(COLOR.g * 16.0 + 0.5);
	float hb = max(COLOR.a * 8.0, 0.4);
	float h = COLOR.b;
	float hz = h11(h * 91.0 + 3.0);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
	vec3 rechts = normalize(vec3(n.z, 0.0, -n.x) + vec3(1e-5));
	float cz = max(-dot(rd, n), 0.03);
	vec2 d = vec2(dot(rd, rechts), rd.y) / cz;            // Versatz je Meter Tiefe
	vec2 p = UV;
	float fw = max(fwidth(UV.x), fwidth(UV.y));
	float klar = 1.0 - smoothstep(0.04, 0.16, fw);
	float tag = 1.0 - night;

	float tief = art == 1 ? 7.0 : (art == 2 ? 9.0 : 5.4);
	float boden = art == 1 ? -2.80 : -2.85;
	float decke = 0.18;
	float zs = abs(d.x) > 1e-4 ? ((d.x > 0.0 ? hb : -hb) - p.x) / d.x : 1e3;
	float zy = abs(d.y) > 1e-4 ? ((d.y > 0.0 ? decke : boden) - p.y) / d.y : 1e3;
	float z = clamp(min(min(zs, zy), tief), 0.0, tief);
	vec2 q = p + d * z;
	vec3 raum = art == 1 ? vec3(0.50, 0.46, 0.38) : mix(vec3(0.56, 0.55, 0.51), vec3(0.50, 0.47, 0.40), hz);
	float leuchtet = 0.0;
	if (zy <= zs && zy < tief) {
		if (d.y > 0.0) {                                  // Rasterdecke mit Leuchten
			raum = vec3(0.62, 0.62, 0.59);
			float r = abs(fract(z / 2.3 + hz) - 0.5) * 2.3;
			leuchtet = step(r, 0.09) * step(abs(fract(q.x / 1.6 + 0.5) - 0.5), 0.38);
		} else {
			raum = art == 1 ? vec3(0.27, 0.25, 0.22) : vec3(0.11, 0.115, 0.125);
		}
	} else if (zs < tief) {
		raum *= 0.84;
	} else if (art == 1) {                                // Rückwand im Laden: Regale mit Ware
		float bord = (q.y - boden) / 0.46;
		vec2 fach = vec2(floor(q.x / 0.31), floor(bord));
		float hf = h11(fach.x * 3.1 + fach.y * 17.3 + h * 41.0);
		vec3 gut = mix(mix(vec3(0.34, 0.31, 0.26), vec3(0.12, 0.17, 0.20), step(0.5, hf)), vec3(0.34, 0.15, 0.09), step(0.86, hf));
		float voll = step(fract(bord), 0.40 + 0.42 * fract(hf * 7.3)) * step(0.14, hf);
		raum = mix(raum, mix(vec3(0.24, 0.21, 0.17), gut, voll), step(q.y, boden + 2.3) * step(abs(q.x), hb * 0.8) * (0.55 + 0.45 * klar));
	} else {                                              // Rückwand: Schrankreihe, Tür
		float m = (h11(h * 23.0) - 0.5) * hb;
		raum = mix(raum, vec3(0.30, 0.23, 0.16), step(abs(q.x - m), 0.48) * step(q.y, boden + 2.1) * klar);
		raum = mix(raum, vec3(0.36, 0.36, 0.35), step(m + 0.6, q.x) * step(q.y, boden + 1.9) * step(0.4, hz) * klar);
	}
	if (art == 0) {                                       // Schreibtische am Fenster, davor niedrige Schränke
		vec2 a = p + d * 0.9;
		float tisch = step(a.y, boden + 0.76) * step(abs(fract(a.x / 2.9 + h) - 0.5), 0.36);
		float schirm = step(a.y, boden + 1.22) * step(abs(fract(a.x / 2.9 + h) - 0.5), 0.10);
		if (z > 0.9) { raum = mix(raum, mix(vec3(0.42, 0.40, 0.36), vec3(0.03), schirm * step(boden + 0.80, a.y)), max(tisch, schirm)); leuchtet *= 1.0 - max(tisch, schirm); }
	} else if (art == 1) {                                // Regale und Aufsteller im Laden
		vec2 a = p + d * 1.7;
		float c = floor(a.x / 0.7 + h * 9.0);
		float hc = h11(c * 7.7 + h * 31.0);
		float ware = step(a.y, boden + 0.7 + 0.9 * hc) * step(0.25, hc) * step(abs(fract(a.x / 0.7 + h * 9.0) - 0.5), 0.42);
		if (z > 1.7) { raum = mix(raum, mix(mix(vec3(0.46, 0.43, 0.38), vec3(0.14, 0.20, 0.26), step(0.45, hc)), vec3(0.42, 0.13, 0.07), step(0.75, hc)), ware); leuchtet *= 1.0 - ware; }
	}

	// Blendschutz: Ein Teil der Rollos hängt, in unterschiedlicher Länge
	float stoff = 0.0;
	if (art == 0) {
		float hr = h11(h * 131.0 + 0.7);
		float lang = hr < 0.45 ? 0.0 : (hr < 0.62 ? 5.0 : (hr - 0.62) * 4.6);
		stoff = step(-lang, p.y) * 0.86;
	}
	// Nachts bleibt ein Teil der Läden bei Notbeleuchtung
	float an = art == 1 ? smoothstep(0.02, 0.10, lit_frac) * mix(0.16, 1.0, step(0.38, h11(h * 71.0 + 2.1))) : (art == 2 ? 0.55 * smoothstep(0.02, 0.10, lit_frac) : step(h11(h * 57.0 + 1.3), lit_frac * 0.42));
	vec3 lampe = art == 1 ? vec3(1.0, 0.86, 0.66) : mix(vec3(1.0, 0.88, 0.70), vec3(0.93, 0.97, 1.0), hz);
	float hell = mix(0.17, 0.030, sqrt(clamp(z / tief, 0.0, 1.0))) * COLOR.r;
	vec3 innen = raum * hell * tag + raum * lampe * an * night * (art == 1 ? 0.36 * mix(1.0, 0.55, smoothstep(boden + 0.8, boden, q.y)) : (art == 2 ? 0.34 : 0.46)) * (1.0 - 0.45 * z / tief);
	innen += lampe * leuchtet * an * (0.22 * tag + 1.1 * night);
	if (art == 1) { innen += raum * lampe * (0.085 * tag * (1.0 - 0.4 * z / tief)) + lampe * leuchtet * 0.30 * tag; }      // Läden brennen auch am Tag
	vec3 st = vec3(0.60, 0.60, 0.57);

	float schraeg = pow(max(1.0 - clamp(cz, 0.0, 1.0), 0.0), 5.0);
	float fr = vorn + (1.0 - vorn) * schraeg;
	vec3 durch = 0.84 * (1.0 - fr) * durch_ton;
	// Isolierglas wölbt sich ein wenig, jede Scheibe zeigt ein leicht anderes Stück Himmel
	float nah = 1.0 - smoothstep(60.0, 220.0, length(v_w - CAMERA_POSITION_WORLD));
	vec3 gn = normalize(n + (rechts * (hz - 0.5) + vec3(0.0, h11(h * 53.0) - 0.5, 0.0)) * 0.010 * nah);
	vec3 r = reflect(rd, gn);
	vec3 bild = vec3(0.0);
	if (himmel > 0.5) {
		float az = atan(r.x, r.z) * 9.0;
		float dach = gegen * (0.75 + 0.45 * h11(floor(az)));
		float haus = 1.0 - smoothstep(dach - 0.012, dach + 0.012, r.y);
		vec3 stadt = mix(vec3(0.075, 0.075, 0.072), mix(vec3(0.19, 0.165, 0.125), vec3(0.13, 0.13, 0.125), h11(floor(az) + 5.0)), smoothstep(-0.02, 0.03, r.y));
		bild = mix(mhi_himmel(r), stadt * tag + vec3(0.010, 0.007, 0.004) * night, haus);
	}
	EMISSION = mix(innen, st * lampe * an * night * 0.26, stoff) * durch + bild * spiegel_ton * fr;
	ALBEDO = mix(vec3(0.010), st * durch * 0.62, stoff);
	SPECULAR = himmel > 0.5 ? 0.0 : 0.7;
	ROUGHNESS = 0.05;
	METALLIC = 0.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(gn, 0.0)).xyz);
}

void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * (ATTENUATION * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) / PI);
	SPECULAR_LIGHT += LIGHT_COLOR * (ATTENUATION * SPECULAR_AMOUNT * mhi_glanz(NORMAL, VIEW, LIGHT, vorn));
}
