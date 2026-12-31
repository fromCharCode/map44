// Schaden am Fahrzeug, gemeinsamer Teil aller Lack-, Kunststoff-, Glas- und Leuchtenmaterialien beschädigter Wagen.
// DamageLook hängt diese Datei an die vorhandenen Fahrzeug-Shader an (vertex() und fragment() bekommen je eine Zeile am
// Ende), heile Autos zahlen dadurch nichts.
//
// Verformung: ein grobes Gitter aus Verschiebungen (dmg_field, rgb in m, a = Faltung 0..1), kubisch geglättet, dazu
// Falten, deren Höhe aus der Stauchung folgt. Beides hängt nur vom Ort im heilen Wagen ab: Kanten, an denen mehrere
// Flächen mit verschiedenen Normalen zusammenstoßen, reißen deshalb nicht auf.
// CUSTOM0 = (Bauteil, Scheibe/Leuchte, Abstand zum Blechrand in m, Art 0 Außenhaut / 1 Blechinnenseite / 2 Unterbau)

#define DMG_PARTS 29
#define DMG_PANES 14
#define DMG_KINKS 8
uniform sampler3D dmg_field : filter_linear, repeat_disable, hint_default_black;
uniform sampler3D dmg_prev : filter_linear, repeat_disable, hint_default_black;     // Stand vor dem laufenden Treffer
uniform float dmg_mix = 1.0;               // Einblendung des laufenden Treffers 0..1
uniform sampler2DArray dmg_mask : filter_linear_mipmap, repeat_disable, hint_default_black;   // Ansichten vorn, hinten, links, rechts, oben
uniform sampler2D dmg_tex : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;   // R Kratzer, G Abplatzer, B Wolken, A feine Beulen
uniform sampler3D dmg_crumple : filter_linear_mipmap, repeat_enable, hint_default_white;     // Knickmuster: rgb Steigung, a Höhe
uniform vec3 dmg_hot_lo = vec3(-1000.0);   // Quader um alles verformte Blech. Außerhalb rechnet der Eckenschritt nichts
uniform vec3 dmg_hot_hi = vec3(1000.0);
uniform vec3 dmg_lo = vec3(-1.3, -0.1, -2.8);
uniform vec3 dmg_size = vec3(2.6, 1.9, 5.6);
uniform vec3 dmg_res = vec3(20.0, 14.0, 44.0);
uniform vec4 dmg_part[87];                 // je Bauteil drei Zeilen einer 3x4-Matrix
uniform vec4 dmg_flag[DMG_PARTS];          // x: 1 fehlt, y: Bruch 0..1, z: 1 starr (Verschiebung kommt aus dmg_part), w: frei
uniform vec4 dmg_pane[DMG_PANES];          // xyz Einschlagpunkt, w: Schaden 0..1, ab 1 zerfallen
uniform vec4 dmg_box[8];                   // Busse: halbe Maße der Scheiben 1 bis 7, dünne Richtung 1 m; [0].w = 1: Scheiben sind vermessen. Bahn: [0..3] halbe Maße, [4..7] Mitte der gerissenen Scheiben
uniform vec4 dmg_hood = vec4(0.0, 0.5, 0.0, 0.0);      // Knickhöhe (m), Lage der Knickkante 0..1, Schräglage, Verwindung
uniform vec4 dmg_hood_box = vec4(-2.2, -0.8, 0.8, 1.05);     // z vorn, z hinten, y vorn, y hinten
uniform vec4 dmg_lid = vec4(0.0, 0.5, 0.0, 0.0);
uniform vec4 dmg_lid_box = vec4(2.6, 2.1, 0.95, 1.0);
uniform vec4 dmg_kink[24];                 // Knicklinien schwerer Treffer, je drei Zeilen: Anfang und Bauteil, Richtung und Länge, Querrichtung und Höhe (m)
uniform int dmg_kinks = 0;
uniform float dmg_calm = 0.0;              // 0..1: Blech zwischen den Knicken bleibt eben, die weichen Wellen treten zurück
uniform vec4 dmg_rip[2];                   // Einrisse der Haubenkante: x, z der Kante, Länge, halbe Breite (m)
uniform vec3 dmg_rub : source_color = vec3(0.6);       // Farbe des Gegners
uniform float dmg_ids = 1.0;               // 0: Netz ohne Bauteilnummern (Busse, Bahnen, Altbestand)
uniform vec3 dmg_off = vec3(0.0);          // Lage des Modellknotens im Wagen (Netze ohne Bauteilnummern)
uniform int dmg_only = -1;                 // abgefallenes Teil: nur dieses zeigen
uniform float dmg_seed = 0.0;
uniform float dmg_burn = 0.0;              // ausgebrannt 0..1
uniform vec4 dmg_seat = vec4(0.0, 0.85, -1.5, 1.0);    // Brandherd im heilen Wagen, w Maßstab (1 = Pkw)
uniform float dmg_flat = 0.0;              // Reifen: 1 platt (nur Radmaterial)
uniform float dmg_rad = 0.345;             // Halbmesser dieses Rades
uniform vec4 dmg_axle = vec4(0.0);         // z der Vorder- und Hinterachse, Halbmesser der Räder, ab welchem |x| sie stehen; z = 0: unbekannt
uniform vec4 dmg_lamp = vec4(1.0);         // Helligkeit der Leuchten VL VR HL HR (Ausfall, Wackelkontakt)
uniform float dmg_wheel = 0.0;             // 1: Material sitzt am Rad, kein Verformungsfeld

varying vec3 dmg_p;                        // Ort und Normale im heilen Wagen
varying vec3 dmg_n;
varying vec4 dmg_f;                        // Faltung, Stauchung längs, quer, hoch
varying float dmg_edge;
varying flat ivec3 dmg_id;                 // Bauteil, Scheibe, Art
varying float dmg_bare;                    // blankes Blech, für light()

vec4 dmg_at(vec3 p) {
	vec3 c = clamp((p - dmg_lo) / dmg_size, 0.0, 1.0) * (dmg_res - 1.0);
	vec3 i = floor(c);
	vec3 f = c - i;
	vec3 f2 = f * f;
	vec3 f3 = f2 * f;
	vec3 w0 = (1.0 - 3.0 * f + 3.0 * f2 - f3) / 6.0;
	vec3 w1 = (4.0 - 6.0 * f2 + 3.0 * f3) / 6.0;
	vec3 w3 = f3 / 6.0;
	vec3 g1 = 1.0 - w0 - w1;
	vec3 g0 = w0 + w1;
	vec3 a = (i + 0.5 - 1.0 + w1 / g0) / dmg_res;
	vec3 b = (i + 0.5 + 1.0 + w3 / g1) / dmg_res;
	vec4 r = vec4(0.0);
	for (int k = 0; k < 8; k++) {
		bvec3 s = bvec3((k & 1) != 0, (k & 2) != 0, (k & 4) != 0);
		vec3 w = mix(g0, g1, vec3(s));
		vec3 q = mix(a, b, vec3(s));
		vec4 v = textureLod(dmg_field, q, 0.0);
		if (dmg_mix < 0.999) {
			v = mix(textureLod(dmg_prev, q, 0.0), v, dmg_mix);
		}
		r += v * (w.x * w.y * w.z);
	}
	return r;
}

// Verschiebung ohne Glättung, ein Lesezugriff statt acht. Reicht dort, wo nur der Unterschied über eine ganze Zelle zählt
vec3 dmg_near(vec3 p) {
	vec3 q = (clamp((p - dmg_lo) / dmg_size, 0.0, 1.0) * (dmg_res - 1.0) + 0.5) / dmg_res;
	vec3 v = textureLod(dmg_field, q, 0.0).xyz;
	return dmg_mix < 0.999 ? mix(textureLod(dmg_prev, q, 0.0).xyz, v, dmg_mix) : v;
}

// Richtung nach außen, nur aus dem Ort: weich gerundeter Quader um die Fahrzeugmitte
vec3 dmg_out(vec3 p) {
	vec3 h = dmg_size * vec3(0.36, 0.36, 0.44);
	vec3 c = dmg_lo + dmg_size * 0.5;
	c.y = dmg_lo.y + dmg_size.y * 0.36;
	vec3 d = (p - c) / h;
	d.y = max(d.y, -0.25);
	return normalize(d * d * d / h + vec3(0.0, 1e-4, 0.0));
}

float dmg_hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Falten im gestauchten Blech aus dem Knickmuster dmg_crumple (weiche Wellen, wenige auslaufende Knicke), in drei Lagen: längs
// gestaucht, quer gestaucht und klein zerknittert. Die Felder liegen lang quer zur Druckrichtung. Eine Verzerrung biegt
// die Knicke, sonst sähen sie wie mit dem Lineal gezogen aus.
// p Ort, k Stärke, at Spalten = Achsen des Gitters in 1/m, wp/fr Verzerrung. Rückgabe: xyz Steigung, w Höhe (m)
vec4 dmg_fold(vec3 p, float am, mat3 at, float wp, float fr, float o, float lod) {
	vec3 ph = p.yzx * fr + o;
	vec4 h = textureLod(dmg_crumple, ((p + wp * sin(ph)) * at + o * vec3(1.7, 2.3, 0.9)) / 6.0, lod);
	vec3 g = at * (h.xyz * 4.0 - 2.0);
	vec3 j = g * wp * fr * cos(ph);
	return vec4(g + j.zxy, h.w * 2.0 - 1.0) * am;
}

const mat3 DMG_L0 = mat3(vec3(2.45, 0.85, 0.95), vec3(-0.80, 3.05, 1.30), vec3(0.45, -0.85, 4.10));
const mat3 DMG_L1 = mat3(vec3(2.90, 0.70, 0.95), vec3(-0.95, 2.70, 0.80), vec3(0.55, -0.60, 2.05));
const mat3 DMG_L2 = mat3(vec3(6.9, 2.2, -1.9), vec3(-2.6, 7.4, 2.3), vec3(1.7, -2.4, 7.9));

// f = Faltung und Stauchung längs, quer, hoch
vec4 dmg_folds(vec3 p, vec4 f, float detail, float lod) {
	float k = f.x * (2.0 - f.x) * (1.0 - 0.62 * dmg_calm);
	float s = dmg_seed * 17.0;
	vec4 r = dmg_fold(p, 0.135 * k * clamp(f.y * 1.8, 0.0, 1.0), DMG_L0, 0.075, 4.3, s, lod);
	r += dmg_fold(p, 0.097 * k * clamp(max(f.z, 0.8 * f.w) * 1.5, 0.0, 1.0), DMG_L1, 0.085, 4.7, s + 2.1, lod);
	if (detail > 0.01) {
		r += dmg_fold(p, 0.018 * k * detail, DMG_L2, 0.020, 13.0, s + 4.2, lod);
	}
	return r;
}

// Lage zu Knicklinie i: s längs 0..1, u quer (m), du Steigung der gebogenen Linie. false: weit weg oder anderes Bauteil
bool dmg_line(int i, vec3 p, int part, out float s, out float u, out float du) {
	vec4 k0 = dmg_kink[i * 3];
	vec4 k1 = dmg_kink[i * 3 + 1];
	vec3 q = p - k0.xyz;
	s = dot(q, k1.xyz) / k1.w;
	// leicht gebogen und unruhig, eine Gerade sähe gezogen aus
	float ph = float(i) * 2.4 + dmg_seed * 11.0;
	float bend = 0.16 * sin(ph) * k1.w * (fract(k0.w) > 0.1 ? 0.12 : 1.0);
	u = dot(q, dmg_kink[i * 3 + 2].xyz) - bend * s * (1.0 - s) - 0.007 * sin(s * 10.0 + ph);
	du = -(bend * (1.0 - 2.0 * s) + 0.070 * cos(s * 10.0 + ph)) / k1.w;
	if (dmg_ids < 0.5 && abs(dot(q, cross(k1.xyz, dmg_kink[i * 3 + 2].xyz))) > 0.35) {
		return false;                                      // ohne Bauteilnummern: Die Knicke gehören zu dieser Wand, nicht zur gegenüberliegenden
	}
	return int(k0.w + 0.5) == part && s > -0.15 && s < 1.0;
}

// Nähe zur Oberkante des nächsten Knicks: x Abstand (m), y wie scharf das Blech dort geknickt ist 0..1. Nur entlang dieser Linie
// springt der Lack ab
vec2 dmg_crest(vec3 p, int part) {
	vec2 r = vec2(1.0, 0.0);
	for (int i = 0; i < min(dmg_kinks, DMG_KINKS); i++) {
		float s;
		float u;
		float du;
		if (dmg_line(i, p, part, s, u, du) && abs(u) < r.x) {
			r = vec2(abs(u), smoothstep(0.006, 0.018, abs(dmg_kink[i * 3 + 2].w)) * smoothstep(-0.10, 0.04, s) * (1.0 - smoothstep(0.35, 0.80, s)));
		}
	}
	return r;
}

// Knicke eines schweren Treffers: wenige Linien vom Aufprallpunkt bis kurz vor den Rand des Blechs, am Anfang hoch und schmal,
// zum Ende hin flach und breit. Der Querschnitt ist ein Grat mit fast geraden Flanken. rad ist die Rundung des Grats (m): Das
// Netz bekommt eine grobe, das Bild eine scharfe, so reicht die Netzdichte. Rückgabe: xyz Steigung, w Höhe (m)
vec4 dmg_creases(vec3 p, int part, float rad) {
	vec4 r = vec4(0.0);
	for (int i = 0; i < min(dmg_kinks, DMG_KINKS); i++) {
		float s;
		float u;
		float du;
		if (!dmg_line(i, p, part, s, u, du)) {
			continue;
		}
		vec4 k1 = dmg_kink[i * 3 + 1];
		vec4 k2 = dmg_kink[i * 3 + 2];
		float w = mix(0.085, 0.210, clamp(s, 0.0, 1.0));
		float x = u / w;
		float a = sqrt(x * x + rad * rad / (w * w));
		if (a >= 1.0) {
			continue;
		}
		float e = smoothstep(-0.15, 0.06, s) * (1.0 - s * s * s);
		float t = 1.0 - a;
		float c = sqrt(t);
		r.xyz += k2.w * (e * -1.5 * c * x / (a * w) * (k2.xyz + k1.xyz * du) - 3.0 * s * s * t * c / k1.w * k1.xyz);
		r.w += k2.w * e * t * c;
	}
	return r;
}

// Einriss der Haubenkante: x Abstand vom Riss (m, unter null im Spalt), y wie nah am Riss 0..1, z Seite (-1, 1)
vec3 dmg_slit(vec3 p) {
	vec3 r = vec3(1.0, 0.0, 1.0);
	for (int i = 0; i < 2; i++) {
		vec4 c = dmg_rip[i];
		if (c.z < 0.01 || p.z > c.y + c.z * 1.3) {
			continue;
		}
		float s = (p.z - c.y) / c.z;
		// Blech reißt in kurzen geraden Stücken, nicht im Bogen
		float u = p.x - c.x - 0.10 * c.z * (abs(fract(s * 1.7 + dmg_seed * 5.0) - 0.5) * 4.0 - 1.0);
		float d = abs(u) - c.w * sqrt(clamp(1.0 - s, 0.0, 1.0));
		if (d < r.x) {
			r = vec3(d, (1.0 - smoothstep(0.0, 0.040, d)) * (1.0 - smoothstep(0.75, 1.25, s)), sign(u));
		}
	}
	return r;
}

// Haube und Deckel: das Blech weicht dem Druck nach oben aus und knickt an der Sollstelle, statt sich zu verkürzen
vec3 dmg_panel(vec3 p, vec4 h, vec4 b, vec3 local) {
	float s = clamp((p.z - b.x) / (b.y - b.x), -0.05, 1.05);
	vec3 a = dmg_at(vec3(p.x, b.z, b.x)).xyz;
	vec3 e = dmg_at(vec3(p.x, b.w, b.y)).xyz;
	vec3 d = mix(a, e, s) + 0.22 * (local - mix(a, e, s)) * (1.0 - s);
	float x = p.x / 0.8;
	float k = clamp(h.y + h.z * x, 0.18, 0.82);
	float l = s < k ? s / k : (1.0 - s) / (1.0 - k);
	float r = 0.045;                                       // Rundung der Knickkante
	float t = 0.5 * (l + 1.0 - sqrt((l - 1.0) * (l - 1.0) + r * r));
	// mit Querfalte steht das Blech auf ganzer Breite wie ein Dach. Fiele es dort zu den Seiten ab, sähe es aus wie ein Kissen
	float side = 0.22 - 0.15 * smoothstep(0.02, 0.10, dmg_rip[0].z);
	d.y += h.x * (max(t, 0.0) * (1.0 - side * x * x) + h.w * x * s * (1.0 - s));
	return d;
}

vec3 dmg_disp(vec3 p, int part, int typ, bool folds, out vec4 fo) {
	vec4 q = dmg_at(p);
	fo = q;
	vec3 d = q.xyz;
	if (part == 1 && dmg_hood.x > 0.001) {
		d = dmg_panel(p, dmg_hood, dmg_hood_box, d);
		fo.w *= 0.85;
	} else if (part == 2 && dmg_lid.x > 0.001) {
		d = dmg_panel(p, dmg_lid, dmg_lid_box, d);
		fo.w *= 0.8;
	}
	return d;
}

// Varyings lassen sich nur in vertex() selbst beschreiben, deshalb gibt die Funktion alles über out-Werte zurück
// shade: nur für den Schatten, die Normale bleibt dann unberührt
void dmg_vertex(vec3 p, vec3 n, vec4 cu, mat4 model, bool shade, out vec3 op, out vec3 on, out vec4 o_f, out ivec3 o_id, out float o_edge) {
	int part = dmg_ids > 0.5 ? int(cu.x + 0.5) : 0;
	int d_pane = dmg_ids > 0.5 ? int(floor(cu.y + 0.5)) : -1;
	int typ = dmg_ids > 0.5 ? int(cu.w + 0.5) : 0;
#ifdef DMG_INNER
	typ = 2;
#endif
	if (dmg_ids < 0.5 && dmg_box[0].w > 0.5) {
		// jede Busscheibe ist ein eigenes Netzstück, ihre Ecken liegen alle im selben Kasten
		for (int i = 1; i < 8; i++) {
			vec3 e = abs(p - dmg_pane[i].xyz) - dmg_box[i].xyz;
			d_pane = dmg_pane[i].w > 0.5 && max(e.x, max(e.y, e.z)) < 0.03 ? i : d_pane;
		}
	}
	o_id = ivec3(part, d_pane, typ);
	o_edge = dmg_ids > 0.5 ? cu.z : 0.5;
	o_f = vec4(0.0);
	op = p;
	on = n;
	if (dmg_wheel > 0.5) {
		if (dmg_flat > 0.0) {
			// platter Reifen: unten auf die Felge gesackt, das Gummi quillt zur Seite
			vec3 up = normalize(transpose(mat3(model)) * vec3(0.0, 1.0, 0.0));
			float h = dot(p, up);
			float r = length(p.yz);
			float lim = 0.075 * dmg_flat - dmg_rad;        // CarDamage.FLAT_DROP
			if (h < lim && r > 0.2) {
				float push = lim - h;
				op = p + up * push;
				op.x += sign(p.x) * push * 0.75 * smoothstep(0.01, 0.09, abs(p.x));
			}
		}
		return;
	}
	if (dmg_only >= 0 ? part != dmg_only : dmg_flag[part].x > 0.5) {
		op = vec3(0.0, -50.0, 0.0);                        // alle Ecken in einem Punkt: das Teil verschwindet
		return;
	}
	bool hot = all(greaterThan(p, dmg_hot_lo)) && all(lessThan(p, dmg_hot_hi));
	hot = hot || (part == 1 && dmg_hood.x > 0.001) || (part == 2 && dmg_lid.x > 0.001);      // aufgewölbte Haube und Klappe bewegen sich ganz
	if (hot && dmg_flag[part].z < 0.5) {
		vec4 fo;
		vec3 d0 = dmg_disp(p, part, typ, true, fo);
		// Stauchung in den drei Achsen: entscheidet, wie die Falten laufen
		vec3 z1 = dmg_near(p + vec3(0.0, 0.0, 0.12)) - dmg_near(p - vec3(0.0, 0.0, 0.12));
		vec3 x1 = dmg_near(p + vec3(0.12, 0.0, 0.0)) - dmg_near(p - vec3(0.12, 0.0, 0.0));
		// Der größte Teil des Wagens liegt nach einem Treffer unverändert da. Dort bleibt die Normale, wie sie ist: Sie neu zu
		// bestimmen kostete bei 170.000 Ecken je Wagen mehr Zeit auf der Grafikkarte als alles andere am Schaden
		if (!shade && dot(abs(d0), vec3(1.0)) + dot(abs(z1) + abs(x1), vec3(1.0)) + fo.w > 0.0004) {
			vec3 t = normalize(abs(n.y) < 0.9 ? cross(n, vec3(0.0, 1.0, 0.0)) : cross(n, vec3(1.0, 0.0, 0.0)));
			vec3 b = cross(n, t);
			const float H = 0.030;
			vec4 f1;
			vec4 f2;
			vec3 d1 = dmg_disp(p + t * H, part, typ, false, f1);
			vec3 d2 = dmg_disp(p + b * H, part, typ, false, f2);
			vec3 m = cross(t * H + d1 - d0, b * H + d2 - d0);
			on = normalize(m * sign(dot(cross(t, b), n)) + n * 1e-6);
		}
		vec3 e = vec3(-z1.z, -x1.x, 0.0) / 0.24;
		o_f = vec4(fo.w, clamp(e.x * 2.2 + 0.25 * length(z1.xy), 0.0, 1.0), clamp(e.y * 2.6 + 0.8 * abs(x1.z), 0.0, 1.0), clamp(abs(x1.y) + abs(z1.y) * 1.5, 0.0, 1.0));
		op = p + d0;
		if (typ < 2) {
			op += dmg_out(p) * ((o_f.x > 0.001 ? dmg_folds(p, o_f, 0.0, 0.0).w : 0.0) + dmg_creases(p, part, 0.020).w);
		} else {
			// Träger und Aggregate weichen so weit zurück, wie die tiefste Falte reicht, sonst stoßen sie durchs Blech
			op -= dmg_out(p) * 0.085 * o_f.x * (2.0 - o_f.x) * clamp(max(o_f.y, o_f.z) * 1.6, 0.0, 1.0);
		}
		if (dmg_axle.z > 0.0 && dmg_only < 0 && abs(p.x) > dmg_axle.w) {
			// Seitenteil und Kotflügel stauchen sich am Reifen auf, sie schieben sich nicht durch das Rad: Was vor dem Treffer
			// außerhalb des Radkreises lag, bleibt an ihm hängen
			vec2 w = vec2(dmg_axle.z, abs(p.z - dmg_axle.x) < abs(p.z - dmg_axle.y) ? dmg_axle.x : dmg_axle.y);
			vec2 was = p.yz - w;
			if (length(was) < dmg_axle.z + 0.75) {
				float lim = min(dmg_axle.z + 0.015, length(was));
				// die Radmitte ist selbst mitgewandert, gleiche Rechnung wie CarDamage.pose_wheel()
				w.y += 0.64 * dmg_at(vec3(sign(p.x) * (dmg_axle.w + 0.19), w)).z;
				vec2 to = op.yz - w;
				if (length(to) < lim) {
					op.yz = w + normalize(to * 0.4 + normalize(was) * lim * 0.6) * lim;
				}
			}
		}
	}
	if (dmg_only < 0 && dmg_ids > 0.5) {
		vec4 r0 = dmg_part[part * 3];
		vec4 r1 = dmg_part[part * 3 + 1];
		vec4 r2 = dmg_part[part * 3 + 2];
		op = vec3(dot(r0, vec4(op, 1.0)), dot(r1, vec4(op, 1.0)), dot(r2, vec4(op, 1.0)));
		on = normalize(vec3(dot(r0.xyz, on), dot(r1.xyz, on), dot(r2.xyz, on)));
	}
}

// Zellmuster mit Abstand zur Bruchkante: x Abstand (in Zellen), y Zufallswert der Zelle, zw Kippung
vec4 dmg_cells(vec2 q) {
	vec2 g = floor(q);
	vec2 f = q - g;
	float d1 = 9.0;
	float d2 = 9.0;
	vec2 id = vec2(0.0);
	vec2 v1 = vec2(0.0);
	for (int k = 0; k < 9; k++) {
		vec2 o = vec2(float(k % 3), float(k / 3)) - 1.0;
		vec2 c = g + o;
		vec2 v = o + vec2(dmg_hash(c + 3.7), dmg_hash(c * 1.7 + 11.3)) * 0.92 - f;
		float d = dot(v, v);
		if (d < d1) { d2 = d1; d1 = d; id = c; v1 = v; } else if (d < d2) { d2 = d; }
	}
	d1 = sqrt(d1);
	d2 = sqrt(d2);
	return vec4((d2 - d1) * 0.5, dmg_hash(id * 1.31 + 5.1), dmg_hash(id + 23.1) - 0.5, dmg_hash(id + 51.7) - 0.5);
}

// Lage in der Ansicht, die der Flächennormale am nächsten kommt, in Metern
vec2 dmg_plane(vec3 p, vec3 n) {
	vec3 a = abs(n);
	return a.y > max(a.x, a.z) ? p.zx : (a.x > a.z ? p.zy : p.xy);
}

vec4 dmg_marks(vec3 p, vec3 n) {
	vec3 c = clamp((p - dmg_lo) / dmg_size, 0.0, 1.0);
	c.y = 1.0 - c.y;
	vec3 w = pow(abs(n), vec3(6.0));
	w /= w.x + w.y + w.z + 1e-5;
	vec4 r = vec4(0.0);
	if (w.z > 0.03) { r += w.z * texture(dmg_mask, vec3(c.xy, n.z < 0.0 ? 0.0 : 1.0)); }
	if (w.x > 0.03) { r += w.x * texture(dmg_mask, vec3(c.zy, n.x < 0.0 ? 2.0 : 3.0)); }
	if (w.y > 0.03) { r += w.y * texture(dmg_mask, vec3(c.zx, 4.0)); }
	return r;
}

// Brandspuren: x Rußfilm, y verbrannter Lack, z bis aufs Blech ausgeglüht, je 0..1. Die Fläche wächst mit dmg_burn vom
// Brandherd aus, nach oben und hinten weiter als nach unten, denn dorthin ziehen Hitze und Rauch. Gleiche Reichweite wie
// CarDamage.scorch()
vec3 dmg_char(vec3 p, vec3 n) {
	if (dmg_burn < 0.01) {
		return vec3(0.0);
	}
	vec3 d = (p - dmg_seat.xyz) / dmg_seat.w;
	d *= vec3(0.95, d.y > 0.0 ? 0.55 : 1.30, d.z > 0.0 ? 0.80 : 1.0);
	float r = length(d);
	float reach = 0.22 + 3.5 * dmg_burn;
	if (r > reach * 1.9 + 0.8) {
		return vec3(0.0);
	}
	vec2 q = dmg_plane(p, n);
	vec2 c = texture(dmg_tex, q * 0.75 + dmg_seed * 1.7).bg - 0.5;
	// Ruß zieht vom Brandherd nach oben und hinten und läuft weich aus. Die Wolken darin sind nur wenig gestreckt und stark geglättet:
	// Schmale Fahnen lagen wie ein Schattenwurf auf der Tür
	vec2 s = abs(n.y) > max(abs(n.x), abs(n.z)) ? vec2(p.x, p.z) : (abs(n.x) > abs(n.z) ? vec2(p.y * 0.80 - p.z * 0.60, p.y * 0.60 + p.z * 0.80) : vec2(p.x, p.y));
	float f = textureLod(dmg_tex, s * vec2(0.42, 0.20) + dmg_seed * 2.9, 4.0).b - 0.5;
	float soot = 1.0 - smoothstep(reach * 0.55, reach * 1.60 + 0.35, r + f * (0.25 + 0.30 * reach) + c.x * 0.10);
	soot *= soot * (3.0 - 2.0 * soot);
	float burn = 1.0 - smoothstep(reach * 0.78, reach * 0.94, r + c.x * (0.20 + 0.26 * reach) + c.y * 0.16);
	float bare = 1.0 - smoothstep(reach * 0.22, reach * 0.66, r + c.x * 0.45 * reach + c.y * 0.30);
	return vec3(soot * mix(0.72, 1.0, smoothstep(-0.2, 0.7, n.y)), burn, bare * burn * smoothstep(0.12, 0.45, dmg_burn + 0.10));
}

// Bruchkanten in Kunststoff: Risse und fehlende Stücke. true = hier ist ein Loch
bool dmg_torn(vec3 p, vec3 n, float amount, float px) {
	if (amount < 0.05) {
		return false;
	}
	vec2 q = dmg_plane(p, n);
	vec4 t = texture(dmg_tex, q * 2.3);
	vec4 c = dmg_cells((q + (t.ba - 0.5) * 0.035) * vec2(6.5, 7.5) + dmg_seed * 9.0);
	// Kunststoffhaut reißt in langen Sprüngen und verliert einzelne Ecken, sie zerfällt nicht. Fehlstellen liegen beisammen
	float zone = texture(dmg_tex, q * 0.55 + dmg_seed * 5.0).b;
	float gone = smoothstep(0.45, 1.0, amount) * 0.85 * smoothstep(0.62, 0.90, zone);
	float w = max(0.012 * amount, px * 1.2);
	return c.y < gone || (c.x < w && t.b < 0.10 + 0.45 * amount);
}

// Normale um eine Höhenänderung kippen. px, py = Ableitung des Ortes im Bild, hx, hy = Ableitung der Höhe
vec3 dmg_bump(vec3 n, vec3 px, vec3 py, float hx, float hy) {
	vec3 a = cross(py, n);
	vec3 b = cross(n, px);
	float det = dot(px, a);
	return normalize(abs(det) * n - sign(det) * (hx * a + hy * b) + n * 1e-9);
}

// Spinnennetz im Verbundglas: x Risslinie 0..1, y zermahlener Kern 0..1, zw Kippung der Scherbe
vec4 dmg_web(vec2 d, float w, float px, float seed) {
	float r = length(d) + 1e-4;
	float a = atan(d.y, d.x) / TAU + 0.5;
	float reach = 0.10 + 0.95 * w;
	float n = 13.0 + floor(9.0 * fract(seed * 5.17));
	float wob = (dmg_hash(vec2(floor(r * 9.0), seed * 31.0)) - 0.5) * 0.10;
	float k = a * n + wob + 0.30 * sin(floor(a * n) * 7.3 + seed * 20.0);
	float sect = floor(k);
	float len = reach * (0.45 + 0.75 * dmg_hash(vec2(sect, seed * 7.0 + 1.0)));
	float dr = (0.5 - abs(fract(k) - 0.5)) * TAU * r / n;
	float line = (1.0 - smoothstep(0.0006, 0.0014 + px, dr)) * (1.0 - smoothstep(len * 0.8, len, r));
	// Ringe: je Sektor versetzt und zur Sehne begradigt, nach außen seltener
	float mid = fract(k) - 0.5;
	float rs = r * (1.0 + 0.28 * mid * mid);
	float c = pow(max(rs, 0.0), 0.62) * 9.5 + 0.55 * dmg_hash(vec2(sect, seed * 3.0 + 8.0));
	float dc = (0.5 - abs(fract(c) - 0.5)) / (9.5 * 0.62 * pow(max(rs, 1e-4), -0.38));
	float ring = (1.0 - smoothstep(0.0005, 0.0012 + px, dc)) * (1.0 - smoothstep(reach * 0.35, reach * 0.62, r));
	ring *= step(0.25, dmg_hash(vec2(floor(c) + 3.0, sect)));
	float core = 1.0 - smoothstep(0.02 + 0.05 * w, 0.05 + 0.15 * w, r + 0.05 * (texture(dmg_tex, d * 4.0 + seed).g - 0.5));
	vec2 id = vec2(sect, floor(c));
	return vec4(max(line, ring), core, dmg_hash(id + 2.0) - 0.5, dmg_hash(id + 19.0) - 0.5);
}
