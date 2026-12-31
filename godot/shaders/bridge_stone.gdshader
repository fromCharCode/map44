shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Quadermauerwerk der historischen Sandsteinbrücken (Augustus-, Marien-, Albertbrücke, Viadukte).
// Die Fugen entstehen hier aus Bauteilkoordinaten (scripts/bridge_pen.gd), nicht aus einer Mauerwerkstextur: Die
// Schichten laufen am Pfeiler um die Rundung, die Bogensteine stehen radial, die Laibung hat ihre eigenen Lagen.
// Elbsandstein dunkelt ungleichmäßig nach: Jeder Quader hat seinen Ton, ausgetauschte Steine sind hell, unter
// Gesimsen liegt schwarze Gipskruste, wo Regen abläuft wird sie abgewaschen, aus Fugen tritt Kalk aus und an der
// Wasserlinie sitzen Algen.

global uniform float wetness;
global uniform float night;
global uniform float lit_frac;

uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_m = 2.0;
uniform bool world_mode = false;                              // Netze ohne Bauteilkoordinaten: Weltkoordinaten
uniform bool wall_uv = false;                                 // Mauern der Karte: UV = Abstand zur Abdeckung, Abdeckung ja/nein. UV2 = Strecke, 1 = Land, 2 = am Wasser
// lineare Albedowerte: ausgetauschter Stein, gealterter Stein, schwarze Kruste
uniform vec3 fresh_col = vec3(0.41, 0.325, 0.205);
uniform vec3 aged_col = vec3(0.205, 0.158, 0.112);
uniform vec3 crust_col = vec3(0.062, 0.055, 0.051);
uniform float fresh_part = 0.11;
uniform float bounce = 0.30;                                  // vom Boden in die Laibung geworfenes Licht
uniform float sky_fill = 0.13;                                // Himmel und heller Belag vor senkrechten Flächen
uniform float age = 0.52;                                     // mittlerer Patinagrad 0..1

// Strahler an den Pfeilern von Augustus- und Albertbrücke (AUG_SPOTS, ALB_SPOTS in scripts/bridge_masonry.gd)
uniform vec4 aug_spots[7];
uniform vec4 alb_spots[13];
uniform vec2 spot_l = vec2(10.7, 9.5);
uniform float spot_level = 0.22;                             // Fotos vom 4. Dezember 2025: angestrahlte Wand so hell wie die Kaibauten

const vec3 FACE_MEAN = vec3(0.63, 0.352, 0.171);              // Mittelwert der Oberflächentextur (linear)

varying vec3 wpos;
varying vec3 wnorm;
varying vec4 l_deck;                                          // Richtung zur Kante (xz), Abstand zur Kante, Höhe bis zur Platte (0 = keine)
varying vec4 l_face;                                          // Flächennormale im Blickraum, w = halbe Plattenbreite

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x), mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

float fbm(vec2 p) {
	return vnoise(p) * 0.55 + vnoise(p * 2.13 + 7.7) * 0.3 + vnoise(p * 4.7 + 3.1) * 0.15;
}

// Stoßfugen einer Schicht: Steinlänge L mit Streuung, liefert Steinnummer und Abstände zu linker/rechter Fuge (m)
vec3 joints_x(float x, float L, float row, float jit) {
	float xs = x / L + hash21(vec2(row, 3.7)) * 13.0;
	float i = floor(xs);
	float b0 = i + (hash21(vec2(i, row)) - 0.5) * jit;
	float b1 = i + 1.0 + (hash21(vec2(i + 1.0, row)) - 0.5) * jit;
	if (xs < b0) {
		i -= 1.0;
		b1 = b0;
		b0 = i + (hash21(vec2(i, row)) - 0.5) * jit;
	} else if (xs > b1) {
		i += 1.0;
		b0 = b1;
		b1 = i + 1.0 + (hash21(vec2(i + 1.0, row)) - 0.5) * jit;
	}
	return vec3(i, (xs - b0) * L, (b1 - xs) * L);
}

// Licht eines Strahlers: d = Weg zur Lampe. Die Wurzel ersetzt die Bündelung zum fernen Ende der Öffnung hin.
vec3 spot(vec3 d, vec3 n, bool orange) {
	float r2 = dot(d, d);
	float c = max(dot(d, n) / sqrt(r2 + 0.01), 0.0);
	return (orange ? vec3(1.0, 0.42, 0.055) : vec3(1.0, 0.77, 0.45)) * sqrt(c) / (1.0 + r2 / 190.0);
}

// Nachts beleuchten Strahler auf den Pfeilerflanken die Zwickelwände und die Flanken gegenüber, die runden Köpfe bleiben
// dunkel. Jede Öffnung bekommt nur ihre beiden eigenen Strahler, die Pfeiler dazwischen halten das Licht auf.
vec3 floodlight(vec3 pos, vec3 nw, bool augustus) {
	vec4 ax = augustus ? vec4(668.6, -542.1, 0.4146, -0.9100) : vec4(1715.87, -720.25, 0.55194, 0.83389);
	vec2 r = pos.xz - ax.xy;
	float l = r.y * ax.z - r.x * ax.w;
	float sd = l < 0.0 ? -1.0 : 1.0;
	vec3 q = vec3(dot(r, ax.zw), pos.y, l * sd);
	vec3 n = vec3(dot(nw.xz, ax.zw), nw.y, (nw.z * ax.z - nw.x * ax.w) * sd);
	float lamp_l = augustus ? spot_l.x : spot_l.y;
	int cnt = augustus ? 7 : 13;
	int hi = 0;
	while (hi < cnt && q.x >= (augustus ? aug_spots[hi].x : alb_spots[hi].x)) {
		hi++;
	}
	vec3 sum = vec3(0.0);
	if (hi < cnt) {
		vec4 a = augustus ? aug_spots[hi] : alb_spots[hi];
		sum += spot(vec3(a.x - a.y - 0.42, a.z, lamp_l) - q, n, mod(a.w, 2.0) > 0.5);
	}
	if (hi > 0) {
		vec4 a = augustus ? aug_spots[hi - 1] : alb_spots[hi - 1];
		sum += spot(vec3(a.x + a.y + 0.42, a.z, lamp_l) - q, n, a.w > 1.5);
	}
	// unter die Bögen reicht das Licht nur am Rand
	return sum * exp(min(q.z - lamp_l + 2.4, 0.0) * 0.55);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 wn = normalize(wnorm);
	vec2 uv = UV;
	int kind = int(COLOR.g * 16.0 + 0.5);
	float below = max(UV2.x, 0.0);
	float above = UV2.y;
	float ao = COLOR.r;
	float extra = COLOR.b * 2.0;
	float in_water = COLOR.a;
	vec3 T = TANGENT;
	vec3 B = BINORMAL;
	vec3 N = NORMAL;
	if (world_mode) {
		kind = 0;
		ao = 1.0;
		extra = 0.0;
		in_water = 0.0;
		below = wall_uv ? UV.x : 2.5;
		// Ufermauern stehen in der Elbe: Wasserlinie aus der Gefälleebene des Flusses (wie scripts/water.gd)
		above = wpos.y - (0.00028535 * wpos.x + 0.00010877 * wpos.z - 8.4754);
		in_water = above > -0.8 && above < 4.0 ? 1.0 : 0.0;
		if (wall_uv && UV2.y > 0.5 && UV2.y < 1.5) {
			in_water = 0.0;                                     // Stützmauer an Land auf Höhe der Elbe
			above = 30.0;
		}
		vec3 tw = vec3(1.0, 0.0, 0.0);
		vec3 bw = vec3(0.0, 0.0, 1.0);
		if (abs(wn.y) < 0.6) {
			vec2 h = normalize(wn.xz + vec2(0.0001));
			tw = vec3(-h.y, 0.0, h.x);
			bw = vec3(0.0, 1.0, 0.0);
			kind = wall_uv && UV.y > 0.5 ? 4 : 0;               // Abdeckplatten
		} else {
			kind = wn.y > 0.0 ? 6 : 2;
			ao = wn.y > 0.0 ? 1.0 : 0.6;
		}
		uv = vec2(wall_uv && UV2.y > 0.5 ? UV2.x : dot(wpos, tw), dot(wpos, bw));
		T = (VIEW_MATRIX * vec4(tw, 0.0)).xyz;
		B = (VIEW_MATRIX * vec4(bw, 0.0)).xyz;
	}
	// Bauwerke nach Lage (wie PLACES in scripts/bridge_masonry.gd): Schnitt, Alterung und Mörtel nach Fotos von 2015 bis 2026
	float aug = world_mode ? 0.0 : 1.0 - smoothstep(228.0, 232.0, distance(wpos.xz, vec2(667.0, -538.0)));
	float alb = world_mode ? 0.0 : 1.0 - smoothstep(198.0, 202.0, distance(wpos.xz, vec2(1717.0, -721.0)));
	float mar = world_mode ? 0.0 : 1.0 - smoothstep(260.0, 264.0, distance(wpos.xz, vec2(114.0, -1137.0)));
	// kleine Brücken aus Granit und Bruchstein (RUBBLE in scripts/bridge_masonry.gd), die dritte liegt feucht im Wald und ist bemoost
	float mossy = world_mode ? 0.0 : step(distance(wpos.xz, vec2(11372.0, -10075.0)), 16.0);
	float gra = world_mode ? 0.0 : max(mossy, step(min(distance(wpos.xz, vec2(6843.0, -5078.0)), distance(wpos.xz, vec2(8188.0, -12320.0))), 16.0));
	bool foot = kind == 4 && extra > 0.35;                      // gestufte Pfeilerfüße, über 0,7 die Kappen der Vorköpfe
	bool ledge = kind == 4 && extra < 0.1;                      // Gesims, Abdeckplatten, Konsolen (Augustusbrücke: 0,2)
	bool parapet = kind == 0 && extra > 0.1;
	bool post = parapet && extra > 0.34;                        // Lisenen und Postamente der Augustusbrücke
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	float px = max(max(length(dx), length(dy)), 1e-4);          // Meter je Bildpunkt

	// --- Steinschnitt -------------------------------------------------------------------------------------
	vec2 id;
	vec4 e;                                                     // Abstand links, rechts, unten, oben (m)
	float bevel = 0.035;
	float boss = 1.0;                                           // Bossierung (rau gespaltene Ansicht)
	bool conc = kind == 3;                                      // Betongewölbe, nur an der Augustusbrücke
	float wide = extra * 20.0;                                  // Breite des Gewölbes
	if (kind == 1) {
		// Bogensteine: Fugen radial, der Ring hat eine Steinhöhe
		vec3 j = joints_x(uv.x, 0.66, 1.0, 0.12);
		id = vec2(j.x, 911.0);
		e = vec4(j.y, j.z, uv.y + 0.01, max(extra - uv.y, 0.0) + 0.01);
		bevel = 0.045;
		boss = 0.7;
	} else if (kind == 4) {
		// Gesims, Abdeckplatten: lange Werkstücke, nur Stoßfugen
		// Albertbrücke: Stirn der neuen Kragplatte aus kurzen Werksteinen, Brüstungen (Zusatzwert) aus langen
		vec3 j = joints_x(uv.x, alb > 0.5 && ledge && extra < 0.03 ? 0.62 : 1.35, 5.0, 0.2);
		id = vec2(j.x, 417.0);
		e = vec4(j.y, j.z, 1.0, 1.0);
		bevel = 0.012;
		boss = 0.25;
	} else if (kind == 3) {
		// Augustusbrücke (Fotos 2015): glatter Beton ohne Brettspuren, an beiden Rändern greifen die Bogensteine
		// abwechselnd 0,58 und 0,92 m tief ein. Gleiche Steinnummern wie am Stirnring, die Fugen laufen also durch.
		vec3 r = joints_x(uv.y, 0.66, 1.0, 0.12);
		bool far_side = wide > 2.0 && uv.x > wide * 0.5;
		float ed = far_side ? wide - uv.x : uv.x;
		float reach = mod(r.x, 2.0) < 1.0 ? 0.92 : 0.58;
		if (ed < reach) {
			conc = false;
			id = vec2(r.x, 911.0);
			e = far_side ? vec4(reach - ed, 1.0, r.y, r.z) : vec4(1.0, reach - ed, r.y, r.z);
			bevel = 0.012;
			boss = 0.35;
		} else {
			id = vec2(3.0, 19.0);
			e = vec4(1.0);
			bevel = 0.006;
			boss = 0.30;
		}
	} else {
		vec4 h = kind == 5 ? vec4(0.58, 0.66, 0.54, 0.62) : (kind == 2 ? vec4(0.44, 0.50, 0.42, 0.48) : vec4(0.52, 0.60, 0.47, 0.56));
		float L = kind == 5 ? 1.25 : (kind == 2 ? 0.95 : 1.12);
		if (aug > 0.5 && (kind == 0 || kind == 5)) {
			// Augustusbrücke: Wechsel hoher und schmaler Schichten, Ansicht fein gestockt
			h = vec4(0.48, 0.26, 0.43, 0.31);
			L = 0.98;
			boss = 0.42;
			bevel = 0.018;
		} else if (kind == 0 || kind == 5) {
			boss = 1.0 - 0.45 * max(alb, mar);
		}
		if (alb > 0.5 && kind == 0) {
			h = vec4(0.36, 0.42, 0.33, 0.40);                   // hammerrechte Schichten der Zwickel
			L = 0.85;
		} else if (alb > 0.5 && kind == 5 && extra < 0.4) {
			h = vec4(0.72);                                     // Pfeilerunterbau: Fugen liegen im Netz (_alb_pier)
			L = 1.7;
			bevel = 0.02;
		}
		bool layers = wall_uv && kind == 0 && UV2.y < 1.5;      // Stützmauern an Land: Schichtenmauerwerk aus kleineren Steinen
		if (layers) {
			h = vec4(0.30, 0.36, 0.27, 0.33);
			L = 0.62;
			boss = 0.6;
			bevel = 0.02;
		}
		if (parapet) {
			h = vec4(1.6);                                      // Brüstung: Platten in voller Höhe
			L = 1.5;
			if (aug > 0.5) {
				h = vec4(0.25, 0.31, 0.22, 0.29);
				L = 0.68;
			}
			boss = 0.3;
			bevel = 0.012;
		}
		if (gra > 0.5 && kind == 0) {
			h = vec4(0.23, 0.31, 0.18, 0.27);                   // hammerrechte Schichten aus kleinen Steinen
			L = 0.44;
			boss = 0.85;
			bevel = 0.02;
		}
		if (kind == 6) {
			h = vec4(0.6);
			L = 0.9;
			boss = 0.3;
			bevel = 0.012;
		}
		if (kind == 2) {
			boss = 0.55;
			bevel = 0.02;
		}
		float S = h.x + h.y + h.z + h.w;
		float g = floor(uv.y / S);
		float y = uv.y - g * S;
		float k = 0.0;
		float hh = h.x;
		if (y > h.x) { y -= h.x; k = 1.0; hh = h.y;
			if (y > h.y) { y -= h.y; k = 2.0; hh = h.z;
				if (y > h.z) { y -= h.z; k = 3.0; hh = h.w; } } }
		float row = g * 4.0 + k;
		vec3 j = joints_x(uv.x, L, row, 0.62);
		id = vec2(j.x, row);
		e = vec4(j.y, j.z, y, hh - y);
		if (kind == 0 && extra > 0.03 && !parapet) {
			// Zyklopenmauerwerk: vieleckige Bruchsteine, Fugenabstand aus nächster und zweitnächster Zelle
			vec2 q = uv / vec2(0.62, 0.50);
			vec2 c = floor(q);
			float d1 = 9.0;
			float d2 = 9.0;
			for (int yy = -1; yy <= 1; yy++) {
				for (int xx = -1; xx <= 1; xx++) {
					vec2 n = c + vec2(float(xx), float(yy));
					float d = distance(q, n + 0.5 + (vec2(hash21(n + 3.1), hash21(n + 29.7)) - 0.5) * 0.85);
					if (d < d1) {
						d2 = d1;
						d1 = d;
						id = n;
					} else if (d < d2) {
						d2 = d;
					}
				}
			}
			e = vec4((d2 - d1) * 0.28);
		}
	}
	float h1 = hash21(id + 0.5);
	float h2 = hash21(id + 17.3);
	float h3 = hash21(id + 41.9);

	// Fuge: 7 mm, jenseits der Auflösung als Flächenanteil (sonst flimmern die Linien)
	float em = min(min(e.x, e.y), min(e.z, e.w));
	float jw = conc ? 0.002 : 0.0075;
	float cover = clamp(jw / px, 0.0, 1.0);
	float joint = (1.0 - smoothstep(jw, jw + max(px, 0.004), em)) * cover;
	float near_edge = 1.0 - smoothstep(0.0, 0.09, em);

	// --- Oberfläche: je Stein anderer Ausschnitt der Textur ----------------------------------------------
	vec2 tuv = uv / tile_m + vec2(h1, h2) * 5.0;
	if (h3 > 0.5) {
		tuv.x = -tuv.x;
	}
	vec2 tdx = dx / tile_m;
	vec2 tdy = dy / tile_m;
	vec3 face = textureGrad(face_albedo, tuv, tdx, tdy).rgb / FACE_MEAN;
	vec3 fn = textureGrad(face_normal, tuv, tdx, tdy).rgb * 2.0 - 1.0;
	float rough = textureGrad(face_rough, tuv, tdx, tdy).r;
	if (h3 > 0.5) {
		fn.x = -fn.x;
	}
	float grain = dot(face, vec3(0.3, 0.45, 0.25));

	// --- Patina ------------------------------------------------------------------------------------------
	float wall = 1.0 - smoothstep(0.35, 0.75, abs(wn.y));
	bool barrel = kind == 2 || kind == 3;
	float rustic = 0.0;                                         // Polsterquader der Eisenbahnpfeiler
	float cut = conc ? 0.0 : 1.0;                               // Unterschiede von Stein zu Stein
	float blot = fbm(uv * vec2(0.13, 0.19) + 3.0);
	float mott = fbm(uv * vec2(0.9, 1.3) + 11.0);
	// Austauschsteine häufen sich an der sanierten Augustusbrücke, anderswo sind sie selten
	float renewed = world_mode ? 0.25 : mix(0.45, 1.0, max(aug, alb * 0.6));
	float part_new = fresh_part * renewed;
	if (parapet && aug > 0.5) {
		// Brüstung: Lisenen und Postamente überwiegend neu, in den Feldern sitzen die neuen Steine in Gruppen
		part_new = post ? 0.62 : 0.64 * smoothstep(0.25, 0.75, vnoise(id * vec2(0.30, 0.55) + 19.0));
	}
	float is_new = step(1.0 - part_new, h2) * (conc ? 0.0 : 1.0);
	// Augustusbrücke nach der Sanierung (Fotos von 2022 und 2025): Wände, Bogensteine und Konsolen hell sandfarben, dagegen
	// Gesimsplatte, Abdeckung, alte Brüstungssteine und die Kappen der Vorköpfe fast schwarz
	float age_aug = barrel ? 0.40 : (ledge ? 0.74 : (parapet ? 0.80 : (foot ? (extra > 0.7 ? 0.80 : 0.42) : 0.16)));
	float clean = aug * (kind == 4 || parapet || barrel ? 0.0 : 1.0);
	// Brüstungen ohne eigene Vorgabe: Nur 1,1 m hoch, lagen sie auf ganzer Höhe in Kruste und Läufern unter der Abdeckung und wurden
	// fast schwarz. Verrußt, aber als Sandstein erkennbar
	float low = parapet ? 1.0 - max(max(aug, alb), mar) : gra;
	float age_l = mix(age - 0.08 * low - 0.29 * alb - 0.15 * mar + (foot ? 0.24 * mar : 0.0), age_aug, aug);
	if (kind == 5 && extra > 0.4) {
		// Eisenbahnpfeiler: Rustika mit schwarzer Kruste, zum Fuß hin noch dunkler
		age_l += 0.44 + 0.22 * (1.0 - smoothstep(0.5, 3.5, above));
		boss = 1.25;
		rustic = 1.0;
	}
	// Mauern der Karte: alle Steine gleich alt, das Bild prägen Läufe und Flecken statt einzelner Quader
	float p = age_l + (h1 - 0.5) * (world_mode ? 0.13 : mix(0.24, 0.42, renewed)) + (blot - 0.5) * (world_mode ? 0.55 : mix(0.85, 0.45, aug)) + (mott - 0.5) * 0.35;
	p += step(0.93, h3) * 0.34 * clean;                         // einzelne alte Steine blieben in der Wand
	p -= is_new * 0.62;
	// Kruste im Regenschatten unter Gesims und Abdeckung, ausgefranst
	float under = exp(-below * 0.75) * (0.45 + mott);
	p += under * 0.34 * wall * (1.0 - 0.6 * clean) * (1.0 - 0.65 * low);
	// dunkle Läufer und hell gewaschene Bahnen
	float run1 = smoothstep(0.52, 0.86, vnoise(vec2(uv.x * 1.9, uv.y * 0.11 + 4.0))) * exp(-below * 0.16);
	float run2 = smoothstep(0.66, 0.95, vnoise(vec2(uv.x * 1.15 + 40.0, uv.y * 0.07)));
	p += (run1 * (wall_uv ? 0.46 : 0.30) * (1.0 - 0.4 * low) - run2 * 0.24) * wall * (barrel ? 0.0 : 1.0 - 0.5 * clean);
	p += (1.0 - grain) * 0.35;
	if (barrel) {
		p = age_l * 0.75 + (h1 - 0.5) * 0.24 * cut + (blot - 0.5) * 0.7 + (mott - 0.5) * 0.3;
	}
	p = clamp(p, 0.0, mix(1.0, 0.88, aug));                     // auch die schwarzen Steine behalten Zeichnung
	// Mauern der Karte altern gelbgrau: mit den Brückenfarben standen sie braun neben Häusern und Pfeilern
	vec3 c_new = world_mode ? vec3(0.430, 0.362, 0.248) : fresh_col;
	vec3 c_old = world_mode ? vec3(0.290, 0.243, 0.172) : aged_col;
	vec3 c_dark = world_mode ? vec3(0.122, 0.108, 0.088) : crust_col;
	c_new = mix(c_new, vec3(0.330, 0.324, 0.308), gra);
	c_old = mix(c_old, vec3(0.200, 0.195, 0.182), gra);
	c_dark = mix(c_dark, vec3(0.085, 0.083, 0.074), gra);
	vec3 col = p < 0.5 ? mix(c_new, c_old, p * 2.0) : mix(c_old, c_dark, p * 2.0 - 1.0);
	// Eisenbänder im Sandstein: einzelne Steine rötlicher bzw. grauer
	col *= mix(vec3(1.0), h3 > 0.5 ? vec3(1.10, 0.97, 0.86) : vec3(0.93, 1.0, 1.05), (world_mode ? 0.25 : 0.6 - 0.45 * gra) * h1);
	col = mix(col, vec3(dot(col, vec3(0.3, 0.5, 0.2))), aug * mix(0.34, 0.08, max(clean, is_new)));
	if (alb > 0.5 && ledge) {
		// Kragplatte und Postamente der Sanierung 2014 bis 2016: heller Beton und neuer Sandstein
		col = mix(vec3(0.43, 0.395, 0.325), vec3(0.25, 0.225, 0.18), clamp(p * 0.9 + run1 * 0.35 - 0.1, 0.0, 1.0));
		col *= mix(vec3(1.0), h3 > 0.72 ? vec3(0.93, 0.84, 0.70) : vec3(1.03), extra < 0.03 ? 1.0 : 0.3);
		if (extra > 0.075) {
			col = mix(vec3(0.60, 0.575, 0.52), vec3(0.30, 0.28, 0.23), smoothstep(0.35, 0.9, mott + run1 * 0.4)); // Marmorreliefs von 1877
		}
	}
	if (conc) {
		col = mix(vec3(0.37, 0.350, 0.305), vec3(0.205, 0.190, 0.165), smoothstep(0.15, 0.8, p));
		// im Schatten der Bögen warmbraun wie die Wand (Foto vom 4. September 2025)
		col = mix(col, mix(vec3(0.345, 0.285, 0.210), vec3(0.200, 0.160, 0.115), smoothstep(0.15, 0.8, p)), aug);
	}
	col *= mix(1.0, mix(0.72, 1.28, clamp(grain * 0.5, 0.0, 1.0)), conc ? 0.45 : 1.0);

	// Kalk: helle Fahnen unter Fugen und an den Lagerfugen der Laibung
	float lime = smoothstep(0.70, 0.93, vnoise(vec2(uv.x * 2.1 + 9.0, uv.y * 0.22 + 2.0))) * smoothstep(0.35, 0.8, vnoise(uv * vec2(7.0, 2.2)));
	if (barrel) {
		lime = smoothstep(0.60, 0.85, vnoise(uv * vec2(0.55, 0.8) + 5.0)) * (0.25 + 0.75 * near_edge) * smoothstep(0.3, 0.75, vnoise(uv * vec2(3.0, 6.0)));
	} else {
		lime *= exp(-below * 0.35) * wall;
	}
	col = mix(col, vec3(0.46, 0.44, 0.39), lime * 0.5);

	// Fuge: ausgewaschener Mörtel, meist dunkel, stellenweise neu verfugt
	vec3 jcol = mix(vec3(0.055, 0.048, 0.042), vec3(0.30, 0.27, 0.22), smoothstep(0.62, 0.8, blot) * 0.7);
	jcol = mix(jcol, vec3(0.33, 0.305, 0.26), 0.8 * aug);     // hell verfugt
	jcol = mix(jcol, vec3(0.170, 0.150, 0.118), wall_uv ? 0.75 : 0.0); // Mauern der Karte: Mörtel nur wenig dunkler als der Stein
	col = mix(col, jcol, joint * 0.85 * cut);
	col *= 1.0 - (0.16 * cut + 0.30 * rustic) * near_edge * clamp(0.02 / px, 0.0, 1.0);

	// --- Fuß: Wasserlinie, Hochwassersaum, Spritzwasser ---------------------------------------------------
	float ragged = (mott - 0.5) * 0.5 + (vnoise(vec2(uv.x * 3.0, 1.0)) - 0.5) * 0.2;
	float a = above + ragged;
	// Fotos bei Niedrigwasser: schmaler, fast schwarzer Saum direkt am Wasser, darüber nur ein Hauch Grün
	float seam = in_water * (1.0 - smoothstep(0.06, 0.24, above + ragged * 0.45));
	float wet_line = in_water * (1.0 - smoothstep(0.12, 0.45, a));
	float algae = in_water * (1.0 - smoothstep(0.25, 1.00, a)) * smoothstep(-0.6, 0.1, a);
	float silt = in_water * smoothstep(0.6, 1.2, a) * (1.0 - smoothstep(1.9, 3.0, a));
	float splash = (1.0 - in_water) * (1.0 - smoothstep(0.1, 0.9, a));
	col = mix(col, vec3(0.060, 0.066, 0.036) * (0.6 + grain * 0.5), algae * 0.50);
	col = mix(col, vec3(0.040, 0.040, 0.030) * (0.6 + grain * 0.5), seam * 0.85);
	col = mix(col, vec3(0.23, 0.205, 0.16) * (0.6 + 0.5 * grain), silt * 0.35);
	col = mix(col, vec3(0.085, 0.075, 0.055), splash * 0.55);
	// Moos auf waagerechten Flächen und in Bodennähe
	float moss = smoothstep(0.55, 0.8, mott + 0.25 * near_edge) * (smoothstep(0.5, 0.85, wn.y) * 0.6 + splash * 0.35);
	moss = max(moss, mossy * smoothstep(0.40, 0.62, mott + 0.18 * smoothstep(0.3, 0.8, wn.y) - 0.10 * smoothstep(0.3, 1.5, below)));
	col = mix(col, vec3(0.050, 0.066, 0.018), moss * 0.75);

	// --- Nässe -------------------------------------------------------------------------------------------
	float shelter = barrel ? 0.06 : mix(0.55, 1.0, smoothstep(0.3, 0.7, wn.y));
	float w = max(wetness * shelter * (0.7 + 0.6 * run1), wet_line);
	ALBEDO = col * mix(1.0, 0.55, w);
	ROUGHNESS = clamp(mix(mix(0.80, 1.0, rough), 0.34, w * 0.85) + joint * 0.05, 0.2, 1.0);
	SPECULAR = mix(0.32, 0.5, w);
	AO = ao * (1.0 - 0.55 * joint * cut) * (1.0 - 0.25 * cut * near_edge * clamp(0.03 / px, 0.0, 1.0));
	AO_LIGHT_AFFECT = 0.25;
	// Die Voxel der globalen Beleuchtung sind gröber als ein Gewölbe dick ist und verschlucken das Licht, das besonnter
	// Boden und Wasser von unten in die Laibung werfen. Dieser Anteil kommt hier dazu, zum Bogenscheitel hin schwächer.
	if (barrel) {
		EMISSION = ALBEDO * vec3(1.0, 0.95, 0.84) * bounce * (1.0 - night) * (1.0 - 0.55 * wetness) * AO * mix(0.55, 1.0, smoothstep(0.80, 1.0, ao));
	} else if (!world_mode) {
		// dasselbe an Brüstung und Wand: Hinter einer 36 cm dicken Brüstung kam im Schatten nur ein Vierzehntel des
		// Sonnenlichts an, die Fotos zeigen dort noch jeden Stein
		EMISSION = ALBEDO * vec3(0.97, 0.98, 1.0) * sky_fill * wall * (1.0 - night) * (1.0 - 0.55 * wetness) * AO;
	}

	// --- Relief: Kantenrundung, Bosse, Korn -------------------------------------------------------------
	float vis = clamp(bevel * 1.6 / px, 0.0, 1.0);
	vec2 g = vec2(0.0);
	g.x += (1.0 - smoothstep(0.0, bevel, e.x)) * -0.85 + (1.0 - smoothstep(0.0, bevel, e.y)) * 0.85;
	g.y += (1.0 - smoothstep(0.0, bevel, e.z)) * -0.85 + (1.0 - smoothstep(0.0, bevel, e.w)) * 0.85;
	g *= vis * mix(0.25, 1.0, cut);
	if (rustic > 0.5) {
		// gewölbte Bossen mit breitem Randschlag
		vec2 cu = vec2((e.x - e.y) / max(e.x + e.y, 0.01), (e.z - e.w) / max(e.z + e.w, 0.01));
		g += cu * abs(cu) * abs(cu) * 0.60 * clamp(0.10 / px, 0.0, 1.0);
	}
	// jeder Stein sitzt minimal anders in der Flucht: im Streiflicht wird die Wand lebendig
	g += (vec2(h1, h3) - 0.5) * 0.10 * cut;
	if (conc) {
		// Laibungen der Augustusbrücke: in den Beton geformte, ineinander gestellte Quadratrahmen, mittig im Gewölbe
		float cells = max(floor((wide - 1.9) / 2.7), 1.0);
		float cx = uv.x - (wide > 2.0 ? (wide - cells * 2.7) * 0.5 : 1.0);
		vec2 cp = vec2(cx, uv.y - 0.4) / 2.7;
		vec2 cq = (fract(cp) - 0.5) * 2.7;
		vec2 aq = abs(cq);
		float m = max(aq.x, aq.y);
		vec2 dir = aq.x > aq.y ? vec2(sign(cq.x), 0.0) : vec2(0.0, sign(cq.y));
		float sw = max(0.022, px * 1.2);
		vec4 edge = 1.0 - smoothstep(vec4(0.0), vec4(sw), abs(vec4(m) - vec4(0.36, 0.52, 0.84, 1.04)));
		float inside = step(0.0, cx) * (wide > 2.0 ? step(cx, cells * 2.7) : 1.0);
		float cv = clamp(0.05 / px, 0.0, 1.0) * inside;
		g -= dir * (edge.x - edge.y + edge.z - edge.w) * 1.15 * cv;
		// Die Rahmen sind 16 und 20 cm breit und bleiben deshalb viel weiter sichtbar als ihre Kanten: Auf dem Foto vom
		// 4. September 2025 zeichnen sie die Untersicht noch aus 60 m
		vec4 st = smoothstep(vec4(-0.5 * sw), vec4(0.5 * sw), vec4(m) - vec4(0.36, 0.52, 0.84, 1.04));
		float sunk = 1.0 - (st.x - st.y + st.z - st.w);
		float rel = mix(1.0, 1.14 - 0.30 * sunk, clamp(0.22 / px, 0.0, 1.0) * inside) - 0.34 * max(max(edge.x, edge.y), max(edge.z, edge.w)) * cv;
		ALBEDO *= rel;
		EMISSION *= rel;
	}
	g += fn.xy * mix(0.22, 0.62, boss) * clamp(0.05 / px, 0.15, 1.0);
	l_deck = vec4(0.0);
	l_face = vec4(N, 0.0);
	if (max(aug, alb) > 0.5 && !parapet && below > 0.35) {
		vec4 ax = aug > 0.5 ? vec4(668.6, -542.1, 0.4146, -0.9100) : vec4(1715.87, -720.25, 0.55194, 0.83389);
		vec2 r = wpos.xz - ax.xy;
		float l = r.y * ax.z - r.x * ax.w;
		float sd = l < 0.0 ? -1.0 : 1.0;
		l_face.w = aug > 0.5 ? 9.6 : 11.1;
		l_deck = vec4(vec2(-ax.w, ax.z) * sd, l_face.w - l * sd, max(below - 0.35, 0.05));
	}
	NORMAL = normalize(N + T * g.x + B * g.y);
	float lamps = night * smoothstep(0.02, 0.12, lit_frac) * max(aug, alb);
	if (lamps > 0.01 && kind != 6) {
		// mit dem fertigen Relief: Im Streiflicht zeichnen sich Fugen und Bossen ab. Die Brüstung liegt über dem Gesims im Schatten.
		vec3 nw = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		EMISSION += ALBEDO * floodlight(wpos, nw, aug > 0.5) * spot_level * lamps * ao * (parapet ? 0.12 : 1.0);
	}
}

void light() {
	float att = ATTENUATION;
	if (!LIGHT_IS_DIRECTIONAL) {
		// Die Laternen auf der Brücke werfen meist keinen Schatten: Ihr Licht fiel durch die Fahrbahnplatte auf Konsolen,
		// Gesimse und Pfeiler darunter und ließ jede Fugenkante weiß aufblitzen. Hier zählt, ob der Weg zur Lampe die
		// Platte schneidet, und die Fläche selbst muss der Lampe zugewandt sein, nicht nur ihr Relief.
		att *= smoothstep(0.0, 0.10, dot(normalize(l_face.xyz), LIGHT));
		vec3 L = (INV_VIEW_MATRIX * vec4(LIGHT, 0.0)).xyz;
		if (l_deck.w > 0.0 && L.y > 0.0) {
			float side = dot(L.xz, l_deck.xy);
			float up = L.y / max(abs(side), 1e-3);
			float enter = side < 0.0 ? max(-l_deck.z, 0.0) * up : 0.0;
			float leave = (side < 0.0 ? 2.0 * l_face.w - l_deck.z : l_deck.z) * up;
			att *= 1.0 - smoothstep(l_deck.w - 0.2, l_deck.w + 0.2, leave) * (1.0 - smoothstep(l_deck.w + 0.9, l_deck.w + 1.4, enter));
		}
	}
	// Diffus nach Burley, Glanz nach GGX (wie im Standardmaterial, siehe facade.gdshader)
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 H = normalize(LIGHT + VIEW);
	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0) + 1e-4;
	float lh = clamp(dot(LIGHT, H), 0.0, 1.0);
	float nh = clamp(dot(NORMAL, H), 0.0, 1.0);
	float f90 = 2.0 * lh * lh * ROUGHNESS - 0.5;
	float fd = (1.0 + f90 * pow(max(1.0 - nv, 0.0), 5.0)) * (1.0 + f90 * pow(max(1.0 - nl, 0.0), 5.0));
	DIFFUSE_LIGHT += LIGHT_COLOR * (att * nl * fd / PI);
	float a = ROUGHNESS * ROUGHNESS;
	float k = nh * a;
	k = a / max(1.0 - nh * nh + k * k, 1e-6);
	float D = k * k / PI;
	float G = 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 1e-4);
	float f0 = 0.16 * 0.16;
	float F = f0 + (1.0 - f0) * pow(max(1.0 - lh, 0.0), 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * (min(D * G * F, 64.0) * nl * att * SPECULAR_AMOUNT);
}
