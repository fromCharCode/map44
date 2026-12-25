shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Alles am Auto außer Lack, Glas und Leuchten in einem Material: Die Teilnummer steckt in UV.x (siehe PART in
// tools/blender/cars_skin.py), die eingebackene Verdeckung in UV2.x. Ein Zeichenaufruf statt bisher sieben je Auto.
#include "res://shaders/car_common.gdshaderinc"
#include "res://shaders/car_sky.gdshaderinc"

global uniform float wetness;
global uniform float night;
uniform float baked_ao = 1.0;                              // 0: Netz ohne zweiten UV-Satz (Kennzeichen der Busse)
uniform sampler2D plates : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
instance uniform float car_seed : instance_index(0) = 0.0;
instance uniform float lights_on : instance_index(1) = 0.0;      // Kennzeichenleuchte hinten
instance uniform float run_on : instance_index(5) = 0.0;         // Motor läuft: Anzeigen im Innenraum
instance uniform float brake_on : instance_index(2) = 0.0;       // steht oder bremst: Zeiger auf null
instance uniform float speed_kmh : instance_index(13) = -1.0;    // nur beim Wagen des Spielers gesetzt (car_cockpit.gd), sonst unbekannt

varying vec3 mpos;
varying vec3 mnrm;
varying flat float seed;
varying float part_f;
varying float lift;                                        // Höhe über der Radmitte, die Räder drehen sich

const vec3 ALB[29] = vec3[](
	vec3(0.022, 0.022, 0.023), vec3(0.008, 0.008, 0.009), vec3(0.62, 0.62, 0.63), vec3(0.72, 0.72, 0.69), vec3(0.02, 0.06, 0.30),
	vec3(0.016, 0.016, 0.017), vec3(0.048, 0.049, 0.053), vec3(0.50, 0.51, 0.53), vec3(0.34, 0.33, 0.32), vec3(0.018, 0.018, 0.018),
	vec3(0.012, 0.012, 0.012), vec3(0.80, 0.80, 0.80), vec3(0.24, 0.010, 0.010), vec3(0.42, 0.43, 0.44), vec3(0.20, 0.195, 0.185),
	vec3(0.72, 0.74, 0.76), vec3(0.16, 0.16, 0.17), vec3(0.010, 0.010, 0.011), vec3(0.035, 0.036, 0.040), vec3(0.45, 0.44, 0.43),
	vec3(0.014, 0.014, 0.0145), vec3(0.004, 0.004, 0.005), vec3(0.004, 0.004, 0.005), vec3(0.017, 0.017, 0.018),
	vec3(0.60, 0.60, 0.58), vec3(0.62, 0.62, 0.61), vec3(0.034, 0.035, 0.037), vec3(0.30, 0.31, 0.32),
	vec3(0.33, 0.185, 0.085));
const vec2 RM[29] = vec2[](
	vec2(0.52, 0.0), vec2(0.06, 0.0), vec2(0.09, 1.0), vec2(0.42, 0.0), vec2(0.42, 0.0),
	vec2(0.72, 0.0), vec2(0.86, 0.0), vec2(0.24, 0.85), vec2(0.30, 0.9), vec2(0.82, 0.0),
	vec2(0.94, 0.0), vec2(0.10, 1.0), vec2(0.16, 0.0), vec2(0.34, 0.9), vec2(0.92, 0.0),
	vec2(0.03, 1.0), vec2(0.50, 0.5), vec2(0.30, 0.0), vec2(0.20, 0.3), vec2(0.22, 0.95),
	vec2(0.52, 0.0), vec2(0.08, 0.0), vec2(0.10, 0.0), vec2(0.66, 0.0),
	vec2(0.34, 0.0), vec2(0.30, 0.0), vec2(0.58, 0.0), vec2(0.44, 0.0),
	vec2(0.62, 0.0));

// Sitzstoff zu den Innenfarben aus CC_HIDE (car_common.gdshaderinc)
const vec3 CLOTH[4] = vec3[](vec3(0.048, 0.049, 0.053), vec3(0.230, 0.185, 0.130), vec3(0.120, 0.056, 0.028), vec3(0.190, 0.190, 0.186));
// Größe der Anzeigen in m (CLUSTER und SCREEN in cars_inner.py)
const vec2 DIAL[4] = vec2[](vec2(0.300, 0.084), vec2(0.290, 0.098), vec2(0.240, 0.056), vec2(0.200, 0.092));
const vec2 SCREEN_M[7] = vec2[](vec2(0.272, 0.138), vec2(0.170, 0.240), vec2(0.340, 0.200), vec2(0.160, 0.085), vec2(0.210, 0.118), vec2(0.130, 0.052), vec2(0.200, 0.026));

// Linie der Breite w im Abstand d (m), über die Bildpunktgröße px geglättet: schmaler als ein Bildpunkt wird sie blasser
float line(float d, float w, float px) {
	px = max(px, 0.0003);
	return clamp((0.5 * (w + px) - abs(d)) / px, 0.0, 1.0) * min(1.0, w / px);
}

// Naht: Fuge mit einer Reihe Stiche daneben. d = Abstand quer, s = Lage längs (m); x = Fuge, y = Faden
vec2 stitch(float d, float s, float px) {
	float gap = smoothstep(0.10, 0.10 + max(px / 0.007, 0.05), abs(fract(s / 0.007) - 0.5) * 2.0);
	return vec2(line(d, 0.0026, px), line(d - 0.0052, 0.0016, px) * mix(gap, 0.8, clamp(px / 0.004, 0.0, 1.0)));
}

// Rundinstrument: Ring, Teilstriche und Zeiger. p = Lage zur Mitte (m), r = Halbmesser, z = Zeigerstellung 0..1
float gauge(vec2 p, float r, float z, float px) {
	float l = length(p);
	float a = atan(p.x, p.y) / 2.36 * 0.5 + 0.5;                 // 0 unten links, 1 unten rechts
	float in_arc = step(0.0, a) * step(a, 1.0);
	float ring = line(l - r, 0.0012, px) * in_arc;
	float tick = line((fract(a * 8.0 + 0.5) - 0.5) / 8.0 * 4.72 * l, 0.0010, px) * step(r * 0.80, l) * step(l, r * 0.95) * in_arc;
	float w = (z * 2.0 - 1.0) * 2.36;
	vec2 dir = vec2(sin(w), cos(w));
	float needle = line(p.x * dir.y - p.y * dir.x, 0.0016, px) * step(r * 0.25, dot(p, dir)) * step(dot(p, dir), r * 0.88);
	return max(ring * 0.8, max(tick, needle));
}

// Zierleiste der Ausstattung, z = Zufallszahl des Wagens. Rückgabe: Farbe, Rauheit; metal getrennt
vec4 decor(int cls, vec3 p, float z, float fine, out float shine) {
	shine = 0.0;
	if (cls == 1 || cls == 3) {
		// offenporiges Holz: Nussbaum in der Oberklasse, helle Esche im Kombi. Maserung längs der Leiste, quer 3 mm
		float ring = cc_noise(p * vec3(2.6, 300.0, 2.6) + z * 40.0) * 0.6 + cc_noise(p * vec3(7.0, 90.0, 7.0) + z * 17.0) * 0.4;
		float pore = smoothstep(0.62, 0.80, cc_noise(p * vec3(24.0, 1500.0, 24.0))) * fine;
		vec3 c = cls == 1 ? mix(vec3(0.030, 0.014, 0.008), vec3(0.105, 0.050, 0.025), ring) : mix(vec3(0.230, 0.155, 0.090), vec3(0.400, 0.300, 0.190), ring);
		return vec4(c * (1.0 - 0.5 * pore), 0.46 + 0.2 * pore);
	}
	if (cls == 5) {
		return vec4(vec3(0.007), 0.07);                                      // Klavierlack
	}
	if (cls == 7) {
		// Kleinwagen: glatte farbige Blende
		float k = fract(z * 11.3);
		vec3 c = k < 0.4 ? vec3(0.62, 0.62, 0.60) : k < 0.6 ? vec3(0.30, 0.022, 0.018) : k < 0.8 ? vec3(0.030, 0.105, 0.220) : vec3(0.30, 0.31, 0.32);
		return vec4(c, 0.22);
	}
	if (cls == 8) {
		// Gewebe, meliert
		return vec4(vec3(0.115, 0.115, 0.112) * (0.65 + 0.7 * mix(0.5, cc_noise(p * vec3(500.0, 900.0, 500.0)), fine)), 0.93);
	}
	if (cls == 9) {
		return vec4(vec3(0.030), 0.62);                                      // Transporter: Kunststoff
	}
	shine = 0.9;
	float brush = (cc_noise(p * vec3(20.0, 2600.0, 20.0)) - 0.5) * fine;
	return cls == 4 ? vec4(vec3(0.165, 0.168, 0.175), 0.44) : vec4(vec3(0.42, 0.43, 0.44) * (1.0 + 0.25 * brush), 0.34 + 0.12 * brush);
}

// Narbung von Leder und Kunststoff: Gefälle einer Knopfstruktur mit f Narben je Meter, als Neigung der Normale
vec3 pebble(vec3 p, float f) {
	p *= f;
	float o = cc_noise(p);
	return vec3(o - cc_noise(p + vec3(0.4, 0.0, 0.0)), o - cc_noise(p + vec3(0.0, 0.4, 0.0)), o - cc_noise(p + vec3(0.0, 0.0, 0.4)));
}

void vertex() {
	mpos = VERTEX;
	mnrm = NORMAL;
	seed = car_seed + INSTANCE_CUSTOM.x;
	part_f = UV.x;
	lift = (mat3(MODEL_MATRIX) * VERTEX).y;
}

void fragment() {
	int part = clamp(int(floor(part_f + 0.01)), 0, 28);
	vec3 col = ALB[part];
	float rough = RM[part].x;
	float metal = RM[part].y;
	float spec = 0.5;
	float px = length(VERTEX) * 0.0011;
	float ao = mix(1.0, UV2.x, baked_ao);
	float grime = 0.0;
	vec3 lamp = vec3(0.0);
	vec3 mn = normalize(mnrm);
	// Lage im Bauteil und Bauart, siehe SEAT und LEATHER in tools/blender/cars_skin.py
	vec2 q = clamp(vec2((part_f - float(part) - 0.02) / 0.45, (fract(UV.y) - 0.02) / 0.96), 0.0, 1.0);
	int form = int(floor(UV.y + 0.001));
	int cls = clamp(form / 8, 0, 9);
	form = form % 8;
	vec4 trim = CC_TRIM[cls];
	int hue = cc_hue(cls, seed);
	float fine = 1.0 - smoothstep(0.0004, 0.0013, px);                       // Narbung nur, solange sie größer als ein Bildpunkt ist
	vec3 thread = hue == 0 ? (cls == 4 ? vec3(0.30, 0.10, 0.03) : vec3(0.16, 0.16, 0.165)) : CC_HIDE[hue] * (hue == 2 ? 2.0 : 0.62);
	vec3 tilt = vec3(0.0);
	if (part == 3) {
		// Kennzeichen aus dem Schilderatlas: 8 x 16 Felder, je Auto ein anderes
		vec2 c = vec2(clamp((part_f - 3.02) / 0.45, 0.0, 1.0), 1.0 - clamp(UV.y, 0.0, 1.0));
		float k = floor(fract(seed * 13.137) * 120.0);
		vec2 cell = vec2(mod(k, 8.0), floor(k / 8.0));
		vec2 uv = (cell + vec2(0.004, 0.012) + c * vec2(0.992, 0.976)) / vec2(8.0, 16.0);
		vec2 dd = (vec2(0.992, 0.976)) / vec2(8.0, 16.0);
		col = textureGrad(plates, uv, dFdx(c) * dd, dFdy(c) * dd).rgb * 0.80;
		grime = cc_grime(mpos, mn, seed) * 0.6;
		lamp = col * vec3(1.0, 0.94, 0.82) * 0.12 * lights_on * step(0.0, mpos.z) * mix(1.3, 0.45, c.y);
	} else if (part == 0) {
		// genarbter Kunststoff, in der Sonne ausgeblichen
		float nz = cc_noise(mpos * 800.0);
		rough += (nz - 0.5) * 0.14 * (1.0 - smoothstep(0.0004, 0.0013, px));
		col *= 0.9 + 0.5 * cc_noise(mpos * vec3(3.0, 6.0, 3.0) + seed * 9.0);
		grime = cc_grime(mpos, mn, seed);
		// Wischer: mattschwarz lackiert. Aus Fahrersicht liegt der Himmel im flachen Winkel darauf, sonst wirken sie grau
		float wiper = smoothstep(0.84, 0.88, mpos.y) * smoothstep(-0.35, -0.50, mpos.z);
		spec = mix(spec, 0.16, wiper);
		rough = mix(rough, 0.78, wiper);
		grime *= 1.0 - 0.8 * wiper;
	} else if (part == 9) {
		// Reifen: Flanke matt mit umlaufenden Rippen und einer Riffelzone, Staub in den Vertiefungen
		float r = length(mpos.yz);
		vec3 er = vec3(0.0, mpos.yz / max(r, 1e-3));
		float vis = (1.0 - smoothstep(0.0010, 0.0032, px)) * smoothstep(0.55, 0.85, abs(mn.x));
		float zone = fract(r * 34.0);
		float rib = sin(r * 34.0 * TAU * 6.0) * smoothstep(0.52, 0.58, zone) * (1.0 - smoothstep(0.92, 0.98, zone));
		float saw = sin(atan(mpos.y, mpos.z) * 260.0) * smoothstep(0.06, 0.10, zone) * (1.0 - smoothstep(0.38, 0.42, zone));
		vec3 et = vec3(0.0, -er.z, er.y);
		vec3 tn = normalize(mn + (er * rib * 0.38 + et * saw * 0.22) * vis);
		NORMAL = normalize(mat3(VIEW_MATRIX) * (MODEL_NORMAL_MATRIX * tn));
		col *= 0.85 + 0.5 * cc_noise(vec3(mpos.x * 60.0, mpos.yz * 9.0));
		grime = 0.16 * fract(seed * 5.3) + 0.05 + 0.08 * (rib + saw) * vis;
		// Nasser Gummi ist vor allem dunkler. Der Wasserfilm reißt am gerippten Reifen auf und spiegelt kaum
		col *= mix(1.0, 0.55, wetness);
		grime *= 1.0 - 0.7 * wetness;
		rough = mix(0.86, 0.62, wetness);
		spec = mix(0.40, 0.26, wetness);
		if (abs(mpos.x) < 0.25) {
			ao *= 1.0 - 0.55 * smoothstep(0.12, 0.34, lift);             // oben steckt der Reifen im Radhaus
		}
	} else if (part == 6) {
		// Sitz: Mittelbahn aus Stoff mit Pfeifen, Rand aus Kunstleder, dazwischen Kappnähte
		vec2 size = form == 0 ? vec2(0.49, 0.60) : form == 1 ? vec2(0.50, 0.54) : form == 2 ? vec2(1.30, 0.57) : form == 3 ? vec2(1.30, 0.54) : vec2(0.255, 0.17);
		vec2 r = (q - vec2(0.5, 0.0)) * size;
		bool bench = form == 2 || form == 3;
		float ax = bench ? abs(abs(r.x) - 0.37) : abs(r.x);
		float hw = form == 4 ? 0.085 : bench ? 0.175 : 0.148;
		float top = form == 4 ? 0.20 : bench ? 0.47 : 0.49;
		float mid = (1.0 - smoothstep(hw - px, hw + px, ax)) * (1.0 - smoothstep(top - px, top + px, r.y));
		if (form == 4) {
			mid = 0.0;
		}
		float weave = 1.0 - smoothstep(0.0004, 0.0014, px);
		vec2 w = r * 1900.0;
		vec3 cloth = CLOTH[hue] * (1.0 + 0.45 * weave * sin(w.x) * sin(w.y)) * (0.88 + 0.24 * cc_noise(mpos * 34.0));
		vec3 skin = CC_HIDE[hue] * (0.9 + 0.25 * cc_noise(mpos * 700.0) * weave);
		float hard = 0.92;
		if (trim.w > 0.5) {
			// Lederbahn: gelocht, etwas matter als der Rand
			vec2 g = fract(r / 0.0048) - 0.5;
			cloth = skin * 0.92 * (1.0 - 0.65 * step(length(g), 0.20) * (1.0 - smoothstep(0.0004, 0.0012, px)));
			hard = 0.56;
		} else if (cls == 7) {
			// Kleinwagen: Stoff mit Farbstreifen
			float dummy;
			cloth = mix(cloth, decor(7, mpos, seed, 0.0, dummy).rgb * 0.55, line(ax - 0.075, 0.016, px) * mid);
		} else if (cls == 9) {
			cloth *= 0.8 + 0.5 * step(0.5, fract(r.x / 0.022)) * (1.0 - smoothstep(0.004, 0.012, px));
		}
		float pitch = form == 1 || form == 3 ? 0.088 : 0.072;
		float ph = fract(r.y / pitch) - 0.5;
		float welt = line((0.5 - abs(ph)) * pitch, 0.0030, px) * mid;
		vec2 sm = stitch(ax - hw, r.y, px);
		sm = max(sm, stitch(r.y - top, r.x, px) * step(ax, hw));
		col = mix(skin, cloth, mid);
		col *= 1.0 - 0.75 * max(welt, sm.x);
		col = mix(col, thread, sm.y * 0.8);
		rough = mix(0.50, hard, mid);
		tilt = (form == 1 || form == 3 ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0)) * ph * abs(ph) * 1.5 * mid * (1.0 - smoothstep(0.004, 0.012, px));
	} else if (part == 5) {
		// genarbter Kunststoff; Bauart 1 (Unterteil des Bretts, Konsole) in der Farbe der Ausstattung
		if (form == 1 && hue != 0) {
			col = CC_HIDE[hue] * 0.85;
		}
		rough += (cc_noise(mpos * 900.0) - 0.5) * 0.16 * (1.0 - smoothstep(0.0004, 0.0013, px));
	} else if (part == 20) {
		// Kunstleder: Armaturentafel, Lenkradkranz, Sitzwangen
		float grain = (cc_noise(mpos * 620.0) - 0.5) * (1.0 - smoothstep(0.0004, 0.0013, px));
		col *= 1.0 + 0.5 * grain;
		rough += 0.18 * grain;
		vec2 sm = vec2(0.0);
		if (form == 1) {
			// oben matt, damit sich nichts in der Frontscheibe spiegelt; Kappnaht vor der hinteren Kante
			rough = 0.88;
			spec = 0.22;
			sm = stitch(abs(q.y - 0.79) * 0.36, mpos.x, px);                    // Doppelnaht
		} else if (form == 2) {
			// Kranz: innen liegende Naht, vier Stöße, Lochleder dort, wo die Hände greifen
			float arc = q.x * 1.13;
			sm = stitch((q.y - 0.50) * 0.10, arc, px);
			float d4 = (abs(fract(q.x * 2.0 + 0.5) - 0.5) - 0.17) * 0.565;
			sm.x = max(sm.x, line(d4, 0.0022, px));
			vec2 g = fract(vec2(arc, q.y * 0.10) / 0.0042) - 0.5;
			col *= 1.0 - 0.7 * step(length(g), 0.24) * step(d4, -0.002) * (1.0 - smoothstep(0.0004, 0.0012, px));
			rough -= 0.08;
		} else if (form == 3) {
			sm = stitch((q.x - 0.5) * 0.11, q.y * 0.44, px);
			col = CC_HIDE[hue] * (1.0 + 0.4 * grain);
		}
		col *= 1.0 - 0.7 * sm.x;
		col = mix(col, thread, sm.y * 0.7);
	} else if (part == 21 && form >= 5) {
		// Tastenfeld der Konsole (4 x 2) bzw. Leiste unter den Düsen (7): Kappen mit Fugen, Symbole aufgedruckt und nachts beleuchtet
		vec2 size = SCREEN_M[min(form, 6)];
		vec2 cells = form == 5 ? vec2(4.0, 2.0) : vec2(7.0, 1.0);
		vec2 g = min(q * cells, cells - 0.001);
		vec2 u = (fract(g) - 0.5) * size / cells;
		float id = floor(g.x) + 4.0 * floor(g.y) + 3.0 * float(form);
		vec2 edge = size / cells * 0.5 - 0.0014 - abs(u);
		float key = smoothstep(-0.5 * px, 0.5 * px + 0.0003, min(edge.x, edge.y));
		float kind = mod(id * 5.0, 7.0);
		float icon;
		if (form == 6 && abs(floor(g.x) - 3.0) < 0.5) {
			// Warnblinker: rotes Dreieck
			float tri = max(abs(u.x) * 0.866 + (u.y + 0.0006) * 0.5, -(u.y + 0.0006)) - 0.0026;
			icon = line(tri, 0.0010, px);
			kind = 9.0;
		} else if (kind < 2.0) {
			icon = line(length(u) - 0.0030, 0.0009, px);
		} else if (kind < 4.0) {
			icon = step(abs(u.x), 0.0040) * line(abs(u.y) - 0.0018, 0.0009, px);
		} else {
			icon = max(step(abs(u.y), 0.0032) * line(u.x, 0.0010, px), step(abs(u.x), 0.0032) * line(u.y, 0.0010, px));
		}
		vec3 ink = kind > 8.0 ? vec3(0.60, 0.03, 0.02) : vec3(0.50);
		col = mix(mix(vec3(0.002), vec3(0.017), key), ink, icon * key * 0.8);
		rough = mix(0.8, 0.40, key);
		lamp = ink * icon * key * run_on * night * 0.18;
	} else if (part == 21) {
		// Mittelbildschirm: Straßenkarte mit Seitenleiste, ohne Zündung nur dunkles Glas
		vec2 size = SCREEN_M[min(form, 6)];
		vec2 r = (q - 0.5) * size;
		vec2 m = r - vec2(0.03, 0.0);
		float street = max(line(m.x * 0.94 + m.y * 0.34 + 0.012, 0.0045, px), line(m.y * 0.98 - m.x * 0.20 - 0.018, 0.0035, px));
		street = max(street, max(line(m.y + m.x * 0.55 + 0.030, 0.0022, px), line(m.x - m.y * 0.25 - 0.055, 0.0022, px)));
		float route = line(m.x * 0.94 + m.y * 0.34 + 0.012, 0.0022, px) * step(m.y, 0.022);
		// Leiste mit Schaltflächen: links, beim hohen Bildschirm und beim Radio unten
		vec2 b = form == 1 || form == 3 ? vec2(r.y + size.y * 0.5, r.x) : vec2(r.x + size.x * 0.5, r.y);
		float bar = step(b.x, 0.032);
		float icon = bar * step(abs(b.x - 0.017), 0.0075) * step(abs(fract(b.y / 0.026) - 0.5), 0.27);
		vec3 ui = mix(vec3(0.030, 0.045, 0.060), vec3(0.20, 0.23, 0.25), street);
		ui = mix(ui, vec3(0.05, 0.35, 0.85), route);
		ui = mix(ui, vec3(0.012, 0.014, 0.018), bar);
		ui = mix(ui, vec3(0.32, 0.36, 0.40), icon);
		lamp = ui * run_on * mix(0.9, 0.22, night);
	} else if (part == 22) {
		// Kombiinstrument. Beim Spieler stimmt der Tacho. Im Verkehr zeigt er 50, solange der Wagen fährt, und 0, wenn er steht oder
		// bremst: Die echte Geschwindigkeit müsste dort je Auto und Bild übergeben werden
		vec2 size = DIAL[min(form, 3)];
		vec2 r = (q - 0.5) * size;
		float go = speed_kmh < 0.0 ? 1.0 - step(0.5, brake_on) : step(1.0, speed_kmh);
		float pace = speed_kmh < 0.0 ? 0.22 * go : min(speed_kmh / 230.0, 1.0);
		float still = step(abs(r.x), size.x * 0.5 - 0.004) * step(abs(r.y), size.y * 0.5 - 0.004);
		vec3 ui = vec3(0.0);
		if (form == 0 || form == 3) {
			// Zeigerinstrumente: Die Skalen sind aufgedruckt und auch ohne Strom zu sehen, dazwischen der Bordcomputer
			float ink;
			float red = 0.0;
			if (form == 0) {
				ink = max(gauge(r - vec2(-0.092, -0.002), 0.036, mix(0.10, 0.24, go), px), gauge(r - vec2(0.092, -0.002), 0.036, pace, px));
				ink = max(ink, step(abs(r.x), 0.034) * max(line(abs(r.y - 0.004) - 0.014, 0.0012, px), step(abs(r.x), 0.020) * line(r.y - 0.004, 0.0060, px)));
				red = line(length(r - vec2(-0.092, -0.002)) - 0.036, 0.0020, px) * step(0.021, r.x + 0.092) * step(r.y, 0.024);
			} else {
				ink = gauge(r - vec2(0.0, -0.002), 0.042, pace, px);
				float seg = step(abs(abs(r.x) - 0.072), 0.011) * step(abs(fract(r.y / 0.0085) - 0.5), 0.30) * step(abs(r.y), 0.026);
				ink = max(ink, seg * 0.7 * step(r.y, 0.004));
			}
			col = mix(col, vec3(0.30), ink * 0.8);
			ui = vec3(0.70, 0.84, 1.0) * ink + vec3(0.75, 0.05, 0.02) * red + vec3(0.010, 0.020, 0.036);
		} else if (form == 1) {
			// Bildschirm: zwei Bögen mit Füllstand, in der Mitte die Karte
			vec2 a = vec2(abs(r.x) - 0.098, r.y);
			float l = length(a);
			float turn = atan(a.x, a.y) / 2.36 * 0.5 + 0.5;
			float arc = line(l - 0.036, 0.0050, px) * step(0.0, turn) * step(turn, 1.0);
			float lit = step(turn, r.x < 0.0 ? mix(0.10, 0.24, go) : pace);
			float text = step(abs(a.x), 0.013) * line(a.y, 0.014, px) + step(abs(a.x), 0.007) * line(a.y + 0.017, 0.004, px);
			vec2 m = vec2(r.x * (1.0 + 7.0 * (r.y + 0.05)), r.y);
			float map = step(abs(r.x), 0.050) * smoothstep(0.045, 0.030, abs(r.y));
			float road = line(abs(m.x) - 0.016, 0.0016, px) + line(m.x, 0.0014, px) * step(0.5, fract(r.y / 0.012));
			ui = vec3(0.012, 0.024, 0.045) + arc * mix(vec3(0.05, 0.08, 0.12), vec3(0.20, 0.55, 1.0), lit) + vec3(0.80, 0.86, 0.92) * min(text, 1.0);
			ui += map * (vec3(0.020, 0.034, 0.050) + vec3(0.42, 0.50, 0.58) * min(road, 1.0));
		} else {
			// schmaler Streifen: Zahl, Ladestand, Spurbild
			float num = step(abs(abs(r.x + 0.075) - 0.008), 0.006) * step(abs(r.y), 0.014);
			num *= 1.0 - step(abs(abs(r.x + 0.075) - 0.008), 0.0035) * step(abs(abs(r.y) - 0.006), 0.0035);
			float cell = step(abs(r.x - 0.078), 0.024) * step(abs(r.y - 0.004), 0.006);
			float lane = line(abs(r.x) - 0.012 + 0.25 * r.y, 0.0016, px) * step(abs(r.y), 0.020);
			ui = vec3(0.010, 0.016, 0.026) + vec3(0.85, 0.90, 0.95) * num + cell * mix(vec3(0.10, 0.62, 0.26), vec3(0.05), step(0.087, r.x)) + vec3(0.25, 0.55, 0.90) * lane;
		}
		lamp = ui * still * run_on * mix(0.9, 0.22, night);
	} else if (part == 23) {
		// Türverkleidung: oben weich bezogen, darunter Zierleiste und Stoffeinsatz, unten Kunststoff mit Lautsprecher
		float along = fract(q.x * 2.0);
		float s = along * 1.25;                                              // m ab Türvorderkante
		float h = q.y * 0.70;
		float insert = smoothstep(0.375, 0.375 + 2.0 * px, h) * (1.0 - smoothstep(0.535, 0.535 + 2.0 * px, h)) * smoothstep(0.10, 0.10 + 2.0 * px, s) * (1.0 - smoothstep(1.12, 1.12 + 2.0 * px, s));
		vec3 cloth = (trim.w > 0.5 ? CC_HIDE[hue] : CLOTH[hue]) * (0.85 + 0.3 * cc_noise(mpos * 34.0));
		if (hue != 0) {
			col = mix(CC_HIDE[hue] * 0.85, col, smoothstep(0.548, 0.548 + 2.0 * px, h));    // oben bleibt die Verkleidung dunkel
		}
		col = mix(col, cloth, insert);
		rough = mix(rough, trim.w > 0.5 ? 0.52 : 0.88, insert);
		// breite Zierleiste in den teureren Klassen, sonst schmal
		float broad = cls == 1 || cls == 3 || cls == 5 || cls == 7 || cls == 8 ? 0.036 : 0.012;
		float strip = line(h - 0.542 - broad * 0.5, broad, px) * step(0.10, s) * step(s, 1.12);
		float shine;
		vec4 wood = decor(cls, mpos, seed, fine, shine);
		col = mix(col, wood.rgb, strip);
		rough = mix(rough, wood.a, strip);
		metal = shine * strip;
		float grip = step(length((vec2(s, h) - vec2(0.30, 0.594)) * vec2(1.0, 2.6)), 0.055);
		col = mix(col, vec3(0.40, 0.41, 0.42), grip);
		metal = mix(metal, 0.85, grip);
		rough = mix(rough, 0.34, grip);
		vec2 sm = stitch(abs(h - 0.622), s, px);
		float spk = length(vec2(s, h) - vec2(0.17, 0.17));
		vec2 g = fract(vec2(s, h) / 0.0055) - 0.5;
		col *= 1.0 - 0.6 * step(spk, 0.075) * mix(step(length(g), 0.30), 0.3, smoothstep(0.0008, 0.0020, px));
		float gap = max(line(spk - 0.080, 0.004, px), line(min(along, 1.0 - along) * 1.25, 0.012, px));
		gap = max(gap, line(h - 0.30, 0.006, px) * step(0.32, s) * step(s, 1.0));                // Ablagefach
		col *= 1.0 - 0.75 * max(gap, sm.x);
		col = mix(col, thread, sm.y * 0.7);
	} else if (part == 8) {
		// Bremsscheibe: konzentrische Schleifspuren, Rostrand
		float r = length(mpos.yz);
		rough += 0.18 * (cc_noise(vec3(r * 900.0, 0.0, 0.0)) - 0.5) * (1.0 - smoothstep(0.0006, 0.0018, px));
		float worn = cc_noise(vec3(r * 260.0, 0.0, seed * 7.0));
		col = mix(vec3(0.24, 0.235, 0.23) * (0.75 + 0.5 * worn), vec3(0.10, 0.045, 0.022), 0.30 * smoothstep(0.45, 0.8, cc_noise(vec3(r * 60.0, mpos.yz * 6.0))));
		metal *= 0.8;
	} else if (part == 7 || part == 18) {
		// Felge: Bremsstaub zur Nabe hin
		float r = length(mpos.yz);
		grime = 0.10 + 0.35 * fract(seed * 5.3) * (1.0 - smoothstep(0.05, 0.24, r) * 0.7) + 0.35 * (1.0 - ao);
	} else if (part == 10) {
		grime = 0.55 * cc_noise(mpos * 7.0) + 0.2;
	} else if (part == 16 || part == 19) {
		grime = 0.35;
	} else if (part == 13 && form == 1) {
		vec4 wood = decor(cls, mpos, seed, fine, metal);                     // Zierleiste im Armaturenbrett
		col = wood.rgb;
		rough = wood.a;
	} else if (part == 14 && (cls == 1 || cls == 5 || cls == 6) && fract(seed * 5.71) < 0.35) {
		col = vec3(0.018);                                                   // schwarzer Dachhimmel
	} else if (part == 1 || part == 13) {
		grime = cc_grime(mpos, mn, seed) * 0.8;
	} else if (part == 24) {
		// Konturmarkierung: Folie mit rautenförmigen Prismenfeldern, die Farbe steht in form (TAPE in cars_skin.py)
		col = form == 1 ? vec3(0.60, 0.40, 0.02) : form == 2 ? vec3(0.42, 0.018, 0.014) : col;
		vec2 g = vec2(mpos.y + mpos.z + mpos.x, mpos.y - mpos.z - mpos.x) / 0.011;
		vec2 e = abs(fract(g) - 0.5);
		float seam = smoothstep(0.40, 0.46, max(e.x, e.y)) * (1.0 - smoothstep(0.0010, 0.0030, px));
		col *= 1.0 - 0.35 * seam;
		grime = cc_grime(mpos, mn, seed) * 0.7 + 0.06;
	} else if (part == 25 || part == 27) {
		// Kofferwand und Plane. Große Flächen sind nie ganz eben: Eine schwache, breite Welle bricht die Spiegelung auf
		bool tarp = part == 27;
		float flank = smoothstep(0.6, 0.8, abs(mn.x));
		float pick = fract(seed * 5.71);
		vec3 deco = pick < 0.25 ? vec3(0.030, 0.085, 0.20) : pick < 0.5 ? vec3(0.055, 0.15, 0.075) : pick < 0.75 ? vec3(0.32, 0.036, 0.028) : vec3(0.11, 0.115, 0.125);
		bool bag = tarp && mpos.y < 0.95;                                    // Taschen am Fahrrad: gleiches Gewebe, meist dunkel
		if (bag) {
			col = fract(seed * 9.17) < 0.6 ? vec3(0.030, 0.031, 0.034) : deco;
		} else if (tarp) {
			col = fract(seed * 9.17) < 0.45 ? vec3(0.56, 0.56, 0.55) : deco * 1.15;
		} else if (fract(seed * 2.93) < 0.55) {
			// schräges Farbfeld am hinteren Teil der Wand, bei gut der Hälfte der Wagen
			float s = mpos.z - 0.55 * mpos.y + 0.4;
			float w = max(px, 0.002);
			float field = max(smoothstep(-w, w, s), smoothstep(-w, w, s + 0.42) * (1.0 - smoothstep(-w, w, s + 0.26)));
			col = mix(col, deco, field * flank);
		}
		vec3 w1 = mpos * (tarp ? vec3(1.3, 0.7, 3.1) : vec3(1.1, 0.9, 1.4));
		vec2 wave = vec2(cc_noise(w1 + 7.0), cc_noise(w1.zxy + 19.0)) - 0.5;
		tilt = vec3(mn.z * wave.x, wave.y, mn.x * wave.x) * (tarp ? 0.045 : 0.014);
		// Regenfahnen von der Dachkante, Spritzwasser von unten
		float run = cc_noise(vec3(mpos.x * 21.0, mpos.y * 0.55, mpos.z * 21.0) + seed * 31.0) * cc_noise(vec3(mpos.x * 5.0, mpos.y * 0.3, mpos.z * 5.0) + 3.0);
		float up = clamp((mpos.y - 1.0) / 2.6, 0.0, 1.0);
		float splash = (1.0 - smoothstep(0.0, 0.42, up)) * (0.35 + 0.65 * cc_noise(mpos * vec3(2.3, 1.7, 2.3) + seed * 13.0));
		grime = (0.30 * smoothstep(0.22, 0.75, run) * (0.35 + 0.65 * up) + 0.34 * splash) * (0.35 + 0.65 * fract(seed * 7.31)) * (1.0 - 0.6 * smoothstep(0.7, 0.95, mn.y)) * (bag ? 0.4 : 1.0);
	} else if (part == 26) {
		// Fahrgestell: grauer Rahmenlack unter Straßenstaub, an den Kanten Flugrost
		float d = cc_noise(mpos * 6.0 + seed * 11.0);
		grime = 0.22 + 0.45 * d * (1.0 - smoothstep(0.35, 1.05, mpos.y));
		col = mix(col, vec3(0.085, 0.036, 0.016), 0.35 * smoothstep(0.62, 0.85, cc_noise(mpos * 23.0)) * d);
	} else if (part == 28) {
		// Korbgeflecht: waagerechte Ruten laufen abwechselnd vor und hinter den Staken. Höhe im Nachkommateil von UV.x,
		// Weg um den Korb in Metern in UV.y; aus der Ferne bleibt nur der Mittelwert
		float row = q.x * 0.23 / 0.0075;
		float f = fract(row) - 0.5;
		float s = UV.y / 0.028 + 0.5 * mod(floor(row), 2.0);
		float over = 0.5 + 0.5 * cos(TAU * s);
		float vis = 1.0 - smoothstep(0.0012, 0.0034, px);
		col *= (0.80 + 0.45 * cc_noise(vec3(floor(row) * 3.1, UV.y * 14.0, 1.0))) * mix(0.66, 0.22 + 0.95 * (1.0 - 4.0 * f * f) * (0.35 + 0.65 * over), vis);
		tilt = (vec3(0.0, 1.6 * f, 0.0) - normalize(cross(vec3(0.0, 1.0, 0.0), mn + vec3(1e-4))) * 0.45 * sin(TAU * s)) * vis * step(abs(mn.y), 0.7);
	}
	// Zwei Größen: Narben von 4 mm sind noch aus gut 2 m zu ahnen, die feinen nur, wenn man hineinschaut
	float coarse = 1.0 - smoothstep(0.0012, 0.0030, px);
	if (coarse > 0.0 && (part == 5 || part == 20 || (part == 23 && metal < 0.1))) {
		tilt += pebble(mpos, 260.0) * 0.20 * coarse;
		if (fine > 0.0) {
			tilt += pebble(mpos, 800.0) * 0.16 * fine;
		}
	}
	if (dot(tilt, tilt) > 0.0) {
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * (MODEL_NORMAL_MATRIX * tilt));
	}
	bool inner = part == 5 || part == 6 || part == 14 || (part >= 20 && part <= 23) || (part == 13 && form == 1);
	if (!inner) {
		vec3 dirt = vec3(0.105, 0.090, 0.076) * mix(1.0, 0.5, wetness);
		grime = clamp(grime, 0.0, 1.0) * (1.0 - 0.4 * wetness);
		col = mix(col, dirt, grime * 0.75);
		rough = mix(rough, 0.85, grime * 0.8);
		metal *= 1.0 - grime * 0.8;
		// nasse Oberflächen glänzen
		rough = mix(rough, min(rough, 0.22), part == 9 ? 0.0 : wetness * 0.75 * smoothstep(0.35, 0.8, ao));
	} else if (part != 21 && part != 22 && part != 13) {
		spec = min(spec, 0.3);
	}
	// Felge und Bremsscheibe: Umgebung aus car_low() statt aus Godots Spiegelung. Das Felgenbett liegt tief im Rad und sieht nur
	// durch die Speichen hinaus. mpos.x ist am Rad die Achse, außen positiv; im Fernmodell stehen die Räder weit neben der Mitte
	vec3 mirror = vec3(0.0);
	float direct = 0.45;
	bool in_wheel = abs(mpos.x) < 0.25;
	if (part == 7 || part == 8 || part == 18 || (part == 13 && form == 0 && in_wheel && length(mpos.yz) < 0.1)) {
		if (in_wheel) {
			ao *= mix(0.10, 1.0, smoothstep(-0.04, 0.06, mpos.x));
		}
		vec4 low = car_rim((INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz, col, metal, rough, clamp(dot(NORMAL, VIEW), 0.0, 1.0));
		mirror = low.rgb * ao;
		col *= mix(1.0, mix(1.0, ao, direct), low.a);
		direct *= 1.0 - low.a;
		ao *= 1.0 - low.a;                                                   // Godots Umgebungslicht entfällt dafür
	}
	ALBEDO = col;
	EMISSION = lamp * (1.0 - 0.6 * grime) + mirror;
	ROUGHNESS = clamp(rough, 0.03, 1.0);
	METALLIC = metal;
	SPECULAR = spec;
	AO = ao;
	AO_LIGHT_AFFECT = direct;
}
