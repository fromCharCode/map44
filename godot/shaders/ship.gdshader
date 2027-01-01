shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Schiffe der Weißen Flotte. Ein Werkstoff für das ganze Schiff, die Ecken tragen: COLOR.r * 255 / 8 = Werkstoffnummer
// (tools/blender/flotte/stoffe.py), COLOR.g = eingerechnete Umgebungsverdeckung, COLOR.b = Zufallszahl des Bauteils.
// UV in Metern: x entlang der Naht, Faser oder Planke, y quer dazu.

global uniform float wetness;
global uniform float night;
uniform vec3 linie : source_color = vec3(0.08, 0.40, 0.26);        // Zierlinien, Winden, Radabweiser
uniform vec3 scheuer : source_color = vec3(0.08, 0.40, 0.26);      // Scheuerleiste entlang der Deckskante
uniform vec3 wasserpass : source_color = vec3(0.05, 0.34, 0.21);
uniform vec3 rumpf : source_color = vec3(0.855, 0.86, 0.86);
uniform vec3 deckfarbe : source_color = vec3(0.06, 0.35, 0.225);
uniform vec3 kasten : source_color = vec3(0.86, 0.86, 0.845);       // Radkasten; bei den älteren Dampfern sandfarben
uniform vec3 dachfarbe : source_color = vec3(0.317, 0.346, 0.378); // Blechdächer; bei den meisten Schiffen mittelgrau verwittert
uniform vec3 oberband : source_color = vec3(0.86, 0.86, 0.845);     // Rumpf zwischen Deck und zweiter Zierlinie
uniform vec3 bandfarbe : source_color = vec3(0.08, 0.40, 0.26);
uniform vec2 band = vec2(0.0);      // zweite Zierlinie: Unter- und Oberkante gegenüber dem Deck, 0 = keine
uniform float hub = 0.0;            // so viel höher als im Modell schwimmt das Schiff (<schiff>.json)
uniform float weiss = 0.0;          // Höhe des weißen Streifens unter der Zierlinie; 0 = waagerechter Wasserpass nach wp_hoehe
uniform float wp_hoehe = 0.20;      // Oberkante des Wasserpasses über dem Wasserspiegel
uniform float rot_hoehe = 0.0;      // rostroter Unterwasseranstrich, schaut bei leerem Schiff als schmaler Streifen hervor
uniform float salonlicht = 1.0;     // 0 = aufgelegt, 1 = im Betrieb
uniform float decklicht = 0.0;      // Leuchten unter Decks- und Zeltdächern, nur im Dienst
uniform vec4 strahler[3];           // Anstrahlung von Radkasten und Eingangsbogen: Ort (x als Betrag, für beide Seiten), w = Stärke
uniform int daecher = 0;             // überdachte Abschnitte der Decks (scripts/dampfer.gd: _trocken_an), dort bleibt der Boden bei Regen trocken
uniform vec4 dach[4];               // z von, z bis, Höhe über dem Boden, halbe Breite
uniform float alter = 0.5;          // Verschmutzung
uniform bool anleger = false;       // Bauteile am Ufer: Zufallszahl wählt dort die Lackfarbe (tools/blender/flotte/anleger.py)

varying flat int stoff;
varying vec3 op;
varying vec3 on;
varying flat float zufall;

const vec3 FARBE[32] = vec3[](
	vec3(0.62, 0.62, 0.60), vec3(0.01, 0.09, 0.03), vec3(0.01, 0.13, 0.05), vec3(0.02, 0.15, 0.06), vec3(0.26, 0.165, 0.085),
	vec3(0.67, 0.67, 0.65), vec3(0.115, 0.034, 0.012), vec3(0.155, 0.062, 0.026), vec3(0.082, 0.098, 0.118), vec3(0.62, 0.615, 0.585),
	vec3(0.014, 0.014, 0.015), vec3(0.74, 0.50, 0.19), vec3(0.42, 0.045, 0.022), vec3(0.68, 0.135, 0.012), vec3(0.52, 0.47, 0.36),
	vec3(0.11, 0.045, 0.035), vec3(0.10, 0.022, 0.022), vec3(0.62, 0.615, 0.59), vec3(0.9, 0.82, 0.66), vec3(0.24, 0.020, 0.014),
	vec3(0.010, 0.055, 0.028), vec3(0.018, 0.018, 0.018), vec3(0.50, 0.50, 0.50), vec3(0.50, 0.40, 0.20), vec3(0.62, 0.35, 0.035),
	vec3(0.012, 0.012, 0.014), vec3(0.20, 0.27, 0.34), vec3(0.42, 0.020, 0.018), vec3(0.018, 0.055, 0.28), vec3(0.4, 0.4, 0.4),
	vec3(0.008, 0.008, 0.008), vec3(0.6, 0.6, 0.6));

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
	return vnoise(p) * 0.55 + vnoise(p * 2.13 + 7.1) * 0.28 + vnoise(p * 4.41 + 3.7) * 0.17;
}

void vertex() {
	stoff = int(COLOR.r * 255.0 / 8.0 + 0.5);
	zufall = COLOR.b;
	op = VERTEX;
	on = NORMAL;
	if (IN_SHADOW_PASS) {
		// Schattenwurf nach innen versetzt: Bordwände stehen oft fast parallel zur Sonne und beschatten sich sonst selbst.
		// In den fernen Schattenstufen sind die Bildpunkte größer, dort reichen 3 cm nicht. COLOR.a = Halbmesser dünner Stangen / 0,2 m
		float versatz = clamp(0.002 / max(abs(PROJECTION_MATRIX[0][0]), 0.001), 0.03, 0.10);
		VERTEX -= NORMAL * (COLOR.a < 0.99 ? min(versatz, COLOR.a * 0.10) : versatz);
	}
}

// Niet mit Halbrundkopf: xy Neigung, z Deckung
vec3 niet(vec2 d, float r, float px) {
	float l = length(d);
	float m = 1.0 - smoothstep(r * 0.86, r * 1.05 + px * 0.5, l);
	return vec3(d / r * m, m);
}

// Außenhaut aus genieteten Gängen: liefert Neigung (xy), Fuge (z) und Nietdeckung (w)
vec4 haut(vec2 uv, float gang, float platte, float px) {
	float reihe = floor(uv.y / gang);
	float y = uv.y - reihe * gang;
	float x = uv.x + hash21(vec2(reihe, 3.0)) * platte;
	float xs = x - floor(x / platte + 0.5) * platte;
	float fein = clamp(0.010 / px, 0.0, 1.0);
	float mittel = clamp(0.03 / px, 0.0, 1.0);
	// Überlappung: der obere Gang liegt 5 mm vor dem unteren, die Kante wirft einen feinen Schatten
	float kante = 1.0 - smoothstep(0.002, 0.007 + px, y);
	float stoss = 1.0 - smoothstep(0.0015, 0.004 + px, abs(xs));
	vec3 n = niet(vec2((fract(uv.x / 0.075) - 0.5) * 0.075, y - 0.035), 0.0115, px);
	vec3 n2 = niet(vec2(abs(xs) - 0.035, (fract(uv.y / 0.075) - 0.5) * 0.075), 0.0115, px);
	n2.x *= sign(xs);
	n = n2.z > n.z ? n2 : n;
	vec2 g = -n.xy * 0.85 * fein;
	g.y += (1.0 - smoothstep(0.0, 0.012 + px, abs(y - 0.004))) * 0.5 * mittel;
	// Beulen zwischen den Spanten, im Streiflicht sichtbar
	float sp = uv.x / 0.52;
	g.x += cos(sp * TAU) * 0.012 * vnoise(vec2(floor(sp), reihe));
	g += (vec2(vnoise(uv * 1.7 + 5.0), vnoise(uv * 1.7 + 31.0)) - 0.5) * 0.035;
	return vec4(g, max(kante * 0.8, stoss) * mittel, n.z * fein);
}

void fragment() {
	int m = stoff;
	vec2 uv = UV;
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float oben = smoothstep(0.5, 0.92, wn.y);
	float wand = 1.0 - smoothstep(0.35, 0.75, abs(wn.y));
	float ao = COLOR.g;
	vec3 col = FARBE[m];
	float rough = 0.42;
	float metal = 0.0;
	float spec = 0.5;
	float klar = 0.0;
	vec2 g = vec2(0.0);
	vec3 em = vec3(0.0);
	float n1 = fbm(uv * 0.9 + zufall * 17.0);
	float n2 = vnoise(uv * vec2(9.0, 13.0));
	float feinst = clamp(0.004 / px, 0.0, 1.0);
	float schmutz = 0.0;
	float innen = 0.0;
	bool blech = m == 5 && abs(zufall - 0.5) < 0.03;
	if (m == 0 || m == 1 || blech) {
		// Rumpf und Radkasten: Stahlhaut, viele Male überstrichen
		// Bei den älteren Dampfern folgt der grüne Unterwasseranstrich der Zierlinie, bei Dresden und Leipzig liegt er waagerecht
		float gruen = m == 1 ? 1.0 : 0.0;
		if (m == 0) {
			float w = px * 0.7 + 0.002;
			gruen = weiss > 0.0 ? 1.0 - smoothstep(band.x - weiss - w, band.x - weiss + w, uv.y) : step(op.y, wp_hoehe + 0.10 * smoothstep(12.0, 34.0, abs(op.z)));
		}
		bool wp = gruen > 0.5;
		vec4 h = haut(uv, m == 5 ? 0.82 : 0.58, m == 5 ? 2.3 : 5.2, px);
		g = h.xy;
		col = (m == 0 ? rumpf : kasten) * 0.93;
		if (m == 0 && band.x < 0.0) {
			// Kanten der Zierlinie auf Bildpunktbreite geglättet
			float w = px * 0.7 + 0.002;
			float d = smoothstep(band.x - w, band.x + w, uv.y);
			float o = smoothstep(band.y - w, band.y + w, uv.y);
			col = mix(mix(col, bandfarbe, d), oberband * 0.93, o);
		}
		col = mix(col, mix(vec3(0.21, 0.05, 0.025), wasserpass, smoothstep(rot_hoehe - px, rot_hoehe + px, op.y + hub)), gruen);
		col *= mix(0.93, 1.05, n1) * (1.0 - 0.16 * h.z);
		rough = 0.30 + 0.16 * n2;
		// Läufer unter Speigatten und Fugen, Rostnasen an wenigen Nieten
		float lauf = smoothstep(0.62, 0.95, vnoise(vec2(uv.x * 4.3 + 2.0, uv.y * 0.32))) * wand;
		float rost = smoothstep(0.80, 0.97, vnoise(vec2(uv.x * 7.7, uv.y * 0.5 + 40.0))) * wand;
		col = mix(col, vec3(0.16, 0.13, 0.085), lauf * 0.22 * alter);
		col = mix(col, vec3(0.20, 0.075, 0.022), rost * 0.26 * alter);
		col = mix(col, vec3(0.22, 0.09, 0.03), h.w * step(0.93, hash21(floor(uv / 0.075))) * 0.6 * alter);
		// Spritzwasser und Algen am Wasserspiegel
		float nah = 1.0 - smoothstep(0.02, 0.30 + 0.25 * n1, op.y + hub);
		col = mix(col, col * vec3(0.55, 0.58, 0.42) + vec3(0.004, 0.006, 0.0), nah * (wp ? 0.75 : 0.45));
		rough = mix(rough, 0.16, nah);
	} else if (m == 5) {
		// Aufbauten: lackierte Tafeln mit schmalen Deckleisten
		float x = abs(fract(uv.x / 0.92) - 0.5) * 0.92;
		float fuge = (1.0 - smoothstep(0.001, 0.003 + px, abs(x - 0.44))) * clamp(0.02 / px, 0.0, 1.0) * wand;
		col *= mix(0.94, 1.04, n1) * (1.0 - 0.15 * fuge);
		g = (vec2(vnoise(uv * 2.3 + 5.0), vnoise(uv * 2.1 + 25.0)) - 0.5) * 0.022;
		rough = 0.34 + 0.14 * n2;
		schmutz = smoothstep(0.62, 0.95, vnoise(vec2(uv.x * 5.1, uv.y * 0.4 + 9.0))) * wand * 0.16;
	} else if (m == 2) {
		col = (zufall > 0.85 ? scheuer : linie) * mix(0.88, 1.08, n1);
		rough = 0.24 + 0.14 * n2;
		g = (vec2(vnoise(uv * 11.0), vnoise(uv * 11.0 + 9.0)) - 0.5) * 0.05;
		col = mix(col, vec3(0.10, 0.075, 0.055), smoothstep(0.83, 0.90, fbm(uv * 13.0 + 3.0)) * alter);
	} else if (m == 3) {
		// Stahldeck: rutschhemmender Anstrich, auf den Laufwegen abgetreten. Süll und Deckskanten sind glatt gestrichen, dort kein Korn
		float korn = vnoise(uv * 190.0);
		float belag = feinst * oben;
		float weg = smoothstep(0.42, 0.72, fbm(uv * vec2(0.55, 0.9) + 11.0));
		col = deckfarbe * mix(0.80, 1.12, n1) * mix(1.0, 0.72 + 0.5 * korn, belag);
		col = mix(col, vec3(0.085, 0.095, 0.085), weg * 0.35 * alter * oben);
		vec2 pl = abs(fract(uv / vec2(2.4, 1.2)) - 0.5) * vec2(2.4, 1.2);
		float naht = (1.0 - smoothstep(0.002, 0.008 + px, min(1.2 - pl.x, 0.6 - pl.y))) * clamp(0.02 / px, 0.0, 1.0);
		col *= 1.0 - 0.25 * naht * oben;
		g = (vec2(korn, vnoise(uv * 190.0 + 50.0)) - 0.5) * 0.5 * belag;
		rough = mix(0.42, 0.68 - 0.10 * weg, oben);
		spec = 0.28;                             // rauer Belag; voller Glanz hellte das Grün flach gesehen zu Mint auf
	} else if (m == 4) {
		// Decksplanken 9 cm, Nähte vergossen, von Wetter und Schuhen gebleicht
		float reihe = floor(uv.y / 0.09);
		float f = fract(uv.y / 0.09);
		float e = min(f, 1.0 - f) * 0.09;
		float sicht = clamp(0.03 / px, 0.0, 1.0);
		float naht = (1.0 - smoothstep(0.002, 0.0045 + px * 0.5, e)) * sicht;
		float l = fract(uv.x / 4.1 + hash21(vec2(reihe, 1.0)));
		naht = max(naht, (1.0 - smoothstep(0.0004, 0.0010 + px * 0.25, min(l, 1.0 - l))) * sicht);
		float ton = hash21(vec2(reihe, floor(uv.x / 4.1 + hash21(vec2(reihe, 1.0)))));
		float faser = vnoise(uv * vec2(3.0, 130.0) + ton * 40.0);
		col *= mix(1.0, 0.78 + 0.44 * ton, sicht) * mix(1.0, 0.82 + 0.36 * faser, clamp(0.012 / px, 0.0, 1.0));
		col = mix(col, vec3(0.23, 0.205, 0.17), smoothstep(0.35, 0.75, n1) * 0.45 * alter);
		col = mix(col, vec3(0.012), naht * 0.85);
		g.y = (f < 0.5 ? -1.0 : 1.0) * naht * 0.5 + (faser - 0.5) * 0.12 * feinst;
		rough = 0.66;
	} else if (m == 6 || m == 7 || m == 23) {
		// Klarlackholz: Mahagoni, Latten der Bänke, helle Kiefer
		float faser = vnoise(uv * vec2(2.2, 85.0) + zufall * 60.0);
		float ader = vnoise(uv * vec2(0.8, 17.0) + zufall * 31.0 + faser * 0.6);
		col *= mix(0.62, 1.38, ader * 0.65 + faser * 0.35) * mix(0.82, 1.18, zufall);
		rough = m == 7 ? 0.42 : 0.26;
		if (m == 7) {
			col = mix(col, vec3(0.20, 0.155, 0.12), smoothstep(0.5, 0.85, n1) * 0.35 * alter);
		}
		g.y = (faser - 0.5) * 0.07 * clamp(0.008 / px, 0.0, 1.0);
		klar = m == 7 ? 0.25 : 0.7;
	} else if (m == 8) {
		// Blechbahnen, matt gestrichen, mit Wasserrändern
		float bahn = hash21(vec2(floor(uv.x / 0.62), 2.0));
		float rand = smoothstep(0.03, 0.0, abs(fbm(uv * 1.1 + 4.0) - 0.5));
		col = dachfarbe * mix(0.88, 1.12, bahn) * mix(0.86, 1.10, n1) * (1.0 + 0.10 * rand);
		if (!anleger && zufall > 0.75) {
			// Stehfalze alle 62 cm: nah stehen sie als Bauteil, hier nur der Schmutz daneben und die Linie für die Fernstufen
			float x = abs(fract(uv.x / 0.62 + 0.5) - 0.5) * 0.62;
			float pq = abs(dFdx(uv.x)) + abs(dFdy(uv.x)) + 1e-4;      // nur quer zum Falz, sonst werden die Linien bei flachem Blick breit
			col *= 1.0 - 0.24 * (1.0 - smoothstep(0.014, 0.024 + pq * 0.6, x)) * clamp(0.05 / pq, 0.0, 1.0);
		}
		g = (vec2(vnoise(uv * 3.1), vnoise(uv * 3.1 + 40.0)) - 0.5) * 0.045;
		// Stumpfer Dachanstrich: mit üblichem Glanz spiegelte die Fläche flach gesehen den ganzen Himmel und wirkte weiß
		rough = 0.74 + 0.12 * n1;
		spec = 0.22;
	} else if (m == 9) {
		// Zeltplane: Gewebe, Nähte alle 1,2 m, weiche Falten; Tageslicht scheint durch
		float naht = (1.0 - smoothstep(0.004, 0.010 + px, abs(fract(uv.x / 1.2) - 0.5) * 1.2)) * clamp(0.03 / px, 0.0, 1.0);
		col *= mix(0.92, 1.03, n1) * (1.0 - 0.10 * naht);
		g = (vec2(vnoise(uv * vec2(1.1, 3.3)), vnoise(uv * vec2(1.3, 2.1) + 20.0)) - 0.5) * 0.10;
		g += vec2(sin(uv.x * 2600.0), sin(uv.y * 2600.0)) * 0.05 * clamp(0.0012 / px, 0.0, 1.0);
		rough = 0.78;
		BACKLIGHT = vec3(0.34, 0.33, 0.30);
	} else if (m == 10 || m == 25) {
		col *= mix(0.8, 1.5, n1);
		if (anleger && m == 10) {
			col = vec3(0.035, 0.037, 0.041) * mix(0.85, 1.15, n1);
		}
		rough = m == 25 ? 0.30 : 0.34 + 0.2 * n2;
		g = (vec2(n2, vnoise(uv * 14.0 + 7.0)) - 0.5) * 0.06;
	} else if (m == 24 && zufall > 0.9) {
		// Blattgold der großen Wappen: spiegelt den dunklen Fluss und wirkt deshalb meist bronzefarben
		metal = 1.0;
		col = vec3(0.62, 0.43, 0.17) * mix(0.8, 1.1, n1);
		rough = 0.30 + 0.12 * n1;
	} else if (m == 24 && zufall > 0.4 && zufall < 0.6) {      // gelbe Kunststoffleine im Taukorb der Pillnitz
		col = vec3(0.62, 0.49, 0.025) * mix(0.8, 1.1, n2);
		rough = 0.6;
	} else if (m == 27 && zufall > 0.4 && zufall < 0.6) {      // Lüfterhauben innen
		col = vec3(0.27, 0.018, 0.014) * mix(0.85, 1.05, n1);
		rough = 0.5;
	} else if (m == 27 && zufall > 0.9) {
		col = vec3(0.56, 0.27, 0.17);           // lachsrote Umschläge der Helmdecke
		rough = 0.32;
	} else if (m == 11) {
		metal = 1.0;
		// Messing am Fluss läuft an: braun, nur auf den geputzten Stellen blank
		col = mix(col * vec3(0.66, 0.62, 0.62), vec3(0.19, 0.125, 0.065), smoothstep(0.35, 0.75, n1) * 0.75);
		rough = 0.34 + 0.26 * n1;
	} else if (m == 22) {
		metal = 1.0;
		col *= mix(0.7, 1.05, n1);
		rough = 0.34 + 0.2 * n2;
		if ((anleger && zufall > 0.85) || zufall > 0.97) {
			// Decks und Landgänge: grauer Anstrich mit Rutschhemmung, in der Gehspur nachgedunkelt
			float korn = vnoise(uv * 170.0);
			metal = 0.0;
			col = (anleger ? vec3(0.30, 0.31, 0.31) : vec3(0.205, 0.225, 0.245)) * mix(0.82, 1.10, n1) * mix(1.0, 0.8 + 0.4 * korn, feinst);
			g = (vec2(korn, vnoise(uv * 170.0 + 50.0)) - 0.5) * 0.4 * feinst;
			rough = 0.62;
			spec = 0.25;                         // rauer Belag, sonst liegt er im Schatten weiß wie Schnee da
		} else if (anleger && zufall > 0.7) {
			metal = 0.0;
			col = vec3(0.17, 0.23, 0.29) * mix(0.92, 1.06, n1);
		} else if (anleger) {
			// feuerverzinkt: matter als blanker Stahl, mit Zinkblume
			col = vec3(0.44, 0.45, 0.46) * mix(0.82, 1.08, vnoise(uv * 38.0));
			rough = 0.46 + 0.14 * n2;
		}
	} else if (m == 18) {
		// Salonleuchten; Zufallszahl 0,5: Kugelleuchten an Deck, 1: Strahler, die auch am Liegeplatz jede Nacht brennen
		float an = zufall > 0.9 ? 2.4 : (zufall > 0.4 ? 1.8 * decklicht : salonlicht);
		em = vec3(1.0, 0.72, 0.42) * mix(zufall > 0.4 ? 0.0 : 0.12, 1.0, smoothstep(0.2, 0.7, night)) * an;
		rough = 0.3;
	} else if (m == 29) {
		vec3 lf = zufall < 0.2 ? vec3(1.0, 0.92, 0.78) : (zufall < 0.5 ? vec3(1.0, 0.04, 0.02) : vec3(0.02, 0.9, 0.35));
		col = lf * 0.35;
		em = lf * mix(0.02, 5.0, smoothstep(0.35, 0.6, night)) * smoothstep(0.35, 0.9, salonlicht);
		rough = 0.12;
		if (zufall > 0.9) {                  // Suchscheinwerfer: ausgeschaltet
			col = vec3(0.32, 0.34, 0.35);
			em = vec3(0.0);
		}
	} else if (m == 19) {
		// Radschaufeln: Mennigerot, ständig nass. Unter dem Radkasten kommt kaum Himmelslicht an, auf Fotos ist es dort fast schwarz
		col *= mix(0.7, 1.15, n1) * 0.5;
		col = mix(col, vec3(0.05, 0.045, 0.02), smoothstep(0.55, 0.8, fbm(uv * 3.0)) * 0.6);
		rough = 0.20;
	} else if (m == 20) {
		col *= mix(0.7, 1.15, n1) * 0.45;
		rough = 0.30;
	} else if (m == 14 || m == 15 || m == 16 || m == 17) {
		innen = zufall > 0.95 ? 0.0 : 1.0;      // 1 = heller Stoff im Freien
		col *= mix(0.92, 1.05, n1);
		rough = m == 14 ? 0.45 : 0.85;
		if (m == 17) {
			g = (vec2(vnoise(uv * 5.0), vnoise(uv * 5.0 + 9.0)) - 0.5) * 0.06;
		}
	} else {
		if (!anleger && m == 28 && zufall > 0.97) {
			col = vec3(0.105, 0.185, 0.19);      // Bänke der Salonschiffe, petrolfarben gestrichen (Foto vom 12. Juli 2026)
		}
		if (anleger && m == 28) {
			col = zufall > 0.85 ? vec3(0.012, 0.022, 0.07) : (zufall > 0.68 ? vec3(0.02, 0.05, 0.12) : (zufall > 0.56 ? vec3(0.035, 0.30, 0.56) : vec3(0.025, 0.105, 0.27)));
			if (zufall > 0.68 && zufall < 0.85) {
				em = vec3(0.10, 0.22, 0.42) * mix(0.25, 0.8, smoothstep(0.2, 0.7, night));
			}
		}
		col *= mix(0.92, 1.06, n1);
		rough = 0.36 + 0.12 * n2;
		if (anleger && m == 30 && zufall > 0.85) {
			// Elbsandstein: gelbgrau, an der Wetterseite geschwärzt
			float grob = fbm(uv * 3.3 + zufall * 9.0);
			col = mix(vec3(0.30, 0.25, 0.17), vec3(0.085, 0.078, 0.066), smoothstep(0.38, 0.78, grob) * 0.75) * mix(0.85, 1.12, vnoise(uv * 60.0));
			g = (vec2(vnoise(uv * 55.0), vnoise(uv * 55.0 + 30.0)) - 0.5) * 0.35 * clamp(0.012 / px, 0.0, 1.0);
			rough = 0.88;
		}
	}
	// Schmutz sammelt sich dort, wo Regen und Putzlappen nicht hinkommen
	col = mix(col, col * vec3(0.55, 0.50, 0.42), clamp(schmutz + (1.0 - ao) * 0.28 * alter * (1.0 - innen), 0.0, 1.0));
	// Raumlicht abends: Leuchten hängen in Tischteilung unter der Decke, darunter ist es heller; die Decke bekommt nur Streulicht
	if (innen > 0.5) {
		float kegel = 0.62 + 0.38 * cos(op.z * TAU / 1.8);
		float richtung = mix(1.0, 0.45, smoothstep(0.3, 0.9, -wn.y)) * mix(0.8, 1.25, oben);
		em = col * vec3(1.0, 0.70, 0.40) * smoothstep(0.25, 0.75, night) * salonlicht * (0.25 + 0.75 * ao) * kegel * richtung * 0.17;
	}
	float dunkel = smoothstep(0.25, 0.7, night);
	if (dunkel > 0.0 && !anleger) {
		vec3 licht = vec3(0.0);
		// Zwei Strahler je Seite über dem Namenszug, dazu einer am Namensfeld der Salonschiffe: aufgemalt statt echter Lichter, damit es
		// auch vom anderen Ufer zu sehen ist
		vec3 q = vec3(abs(op.x), op.yz);
		vec3 qn = normalize(vec3(on.x * (op.x < 0.0 ? -1.0 : 1.0), on.yz));
		for (int i = 0; i < 3; i++) {
			vec3 l = strahler[i].xyz - q;
			float d2 = dot(l, l);
			if (strahler[i].w > 0.0 && d2 < 30.0) {
				vec3 r = l * inversesqrt(max(d2, 1e-4));
				float bogen = smoothstep(0.62, 0.90, dot(r, vec3(0.243, 0.970, 0.0)));
				licht += vec3(1.0, 0.84, 0.62) * strahler[i].w * max(dot(qn, r), 0.0) * bogen / (d2 + 0.12) * (1.0 - smoothstep(16.0, 30.0, d2));
			}
		}
		// Schein der Deckleuchten: Was unter einem Dach liegt, ist an der Verdeckung zu erkennen
		licht += vec3(1.0, 0.72, 0.44) * decklicht * (1.0 - innen) * (1.0 - smoothstep(0.45, 0.85, ao)) * smoothstep(1.2, 1.7, op.y)
			* (0.55 + 0.45 * cos(op.z * TAU / 3.6)) * mix(0.55, 1.0, oben);
		em += col * licht * dunkel * (metal > 0.5 ? 0.3 : 1.0);
	}
	// Licht, das Wasser und Deck nach oben werfen: Ohne diesen Anteil stehen die Untersichten der Dächer fast schwarz da
	if (!anleger) {
		em += col * vec3(0.94, 1.0, 0.98) * 0.17 * smoothstep(0.15, 0.9, -wn.y) * (1.0 - innen) * (1.0 - smoothstep(0.0, 0.45, night)) * mix(0.35, 1.0, ao);
	}
	float frei = smoothstep(0.25, 0.75, ao);
	float w = wetness * mix(0.45, 1.0, oben) * mix(0.25, 1.0, frei) * (1.0 - innen);
	for (int i = 0; i < daecher; i++) {
		// Am Rand treibt der Wind den Regen ein Stück hinein. Über Kopfhöhe endet der Abschnitt, denn das Dach selbst wird nass
		float unter = smoothstep(-0.1, 0.7, min(op.z - dach[i].x, dach[i].y - op.z)) * smoothstep(0.1, 0.6, dach[i].w - abs(op.x))
			* (1.0 - step(0.95, abs(op.y - dach[i].z)));
		w *= 1.0 - 0.95 * unter;
	}
	float pfuetze = m == 3 || m == 4 || m == 8 ? smoothstep(0.52, 0.64, fbm(uv * 0.8 + 21.0)) * w * oben : 0.0;
	bool poroes = m == 4 || m == 7 || m == 9 || m == 3;
	col *= mix(1.0, poroes ? 0.62 : 0.88, w);
	rough = mix(rough, min(rough, 0.18), w * 0.8);
	rough = mix(rough, 0.05, pfuetze);
	g *= 1.0 - 0.85 * pfuetze;
	// Neigungen aus den UV-Achsen in den Blickraum drehen, ohne gespeicherte Tangenten
	vec3 p1 = dFdx(VERTEX);
	vec3 p2 = dFdy(VERTEX);
	vec2 u1 = dFdx(uv);
	vec2 u2 = dFdy(uv);
	vec3 a1 = cross(p2, NORMAL);
	vec3 a2 = cross(NORMAL, p1);
	vec3 tu = a1 * u1.x + a2 * u2.x;
	vec3 tv = a1 * u1.y + a2 * u2.y;
	float inv = inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-12));
	NORMAL = normalize(NORMAL + (tu * g.x + tv * g.y) * inv);
	// Glanzpunkte kleiner Teile glätten: gekrümmte Kanten werden in der Ferne rauer statt zu flimmern
	vec3 nd = fwidth(normalize(on));
	rough = sqrt(clamp(rough * rough + min(dot(nd, nd) * 0.5, 0.18), 0.0, 1.0));
	ALBEDO = col * mix(1.0, 0.5, innen);                                 // hinter Glas und unter Decken kommt tags nur wenig Himmelslicht an
	METALLIC = metal;
	ROUGHNESS = rough;
	SPECULAR = spec;
	CLEARCOAT = klar;
	CLEARCOAT_ROUGHNESS = 0.12;
	EMISSION = em;
	// Helle Wände werfen sich das Licht gegenseitig zu: unter Vordächern sind sie heller, als die reine Verdeckung angibt
	float hell = clamp(dot(col, vec3(0.3, 0.6, 0.1)), 0.0, 0.8);
	AO = max(ao, ((ao * (2.0404 * hell - 0.3324) - 4.7951 * hell + 0.6417) * ao + 2.7552 * hell + 0.6903) * ao);
	AO = pow(max(AO, 0.0), mix(1.0, 0.55, smoothstep(0.30, 0.55, hell) * (1.0 - innen)));
	AO_LIGHT_AFFECT = 0.25;
}
