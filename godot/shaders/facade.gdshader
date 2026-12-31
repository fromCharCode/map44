shader_type spatial;
// Godots Glanzabdunklung schwärzt Scheiben in Laibungen und am Abend, matte Wände betrifft sie kaum
render_mode specular_occlusion_disabled;

// Fassaden aus Texturfeldern (Putz, Sandstein, Klinker, Beton) mit gerechneten Fenstern, Laibungen und Innenräumen.
// Alle Maße kommen fertig aus dem Fassadenplan (scripts/building_fix.gd, FacadeRelief.grid): Shader und plastische
// Bauteile benutzen dieselben Zahlen und können nicht auseinanderlaufen.
//
// Vertexdaten:
//   UV      Meter entlang des Wandzugs, Meter über der Bezugshöhe des Gebäudes
//   UV2     Achsmaß, Traufhöhe
//   COLOR   Wandfarbe (sRGB); Alpha: Häuserzeile gegenüber, Abstand * 16 + Traufhöhe (Buildings._opposite), 255 = unbekannt
//   CUSTOM0 Ladenkategorie + 16 * Wandzug, Stil + 8 * Epoche, Zufallswert, Länge des Wandzugs
//   CUSTOM1 Geländehöhe bei x = 0, Geländegefälle, Fenster erst ab dieser Höhe (900 = Wand hinter Fotowand, nicht angestrahlt), Tür/Durchfahrt (Mitte in dm * 64 + halbe Breite in dm)
//   CUSTOM2 Geschosshöhe, Sockelhöhe, Eigenschaften (BuildingFix.F_*) + 1024 * Oberfläche + 8192 * Reihen (bis 511), Gliederungsfarbe
//   CUSTOM3 Fensterbreite, -höhe, Brüstungshöhe, Formen (FacadeRelief.shape_code)
// Stile: 0 Gründerzeit, 1 Sandstein/Barock, 2 DDR-Platte, 3 Zeilenbau, 4 Glas/Büro, 5 Industrie, 6 Klinker, 7 Gaube.

global uniform float night;
global uniform float lit_frac;      // Anteil beleuchteter Fenster nach Uhrzeit (env_manager)
global uniform float wetness;

uniform sampler2DArray wall_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray wall_nrh : filter_linear_mipmap_anisotropic, repeat_enable;      // Normale XY, Rauheit in B
uniform sampler2DArray room_tex : source_color, filter_linear_mipmap, repeat_disable;     // leere Räume, tools/blender/facade_rooms.py
uniform sampler2DArray room_fg : source_color, hint_default_white, filter_linear_mipmap, repeat_disable;      // Einrichtung dazu, Alpha = Tiefe * 0,9 (1 = nichts)
uniform sampler2DArray room_dep : hint_default_white, filter_linear_mipmap, repeat_disable;      // dieselbe Tiefe unkomprimiert: Die Blockkompression verfälschte sie an den Rändern, Lampen und Tischbeine fransten aus
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D graffiti_atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform bool has_graffiti = false;
uniform float graffiti_density = 1.0;
uniform vec4 street_shade = vec4(0.0);      // Licht auf Hauswänden im Schatten aus Himmel und Wetter (car_sky.gd), Alpha 1 = gesetzt

const float TILE[8] = float[8](2.0, 4.0, 3.0, 3.0, 1.4, 2.71, 2.0, 2.12);      // Kantenlänge je Oberfläche in Metern
const float ROUGH[8] = float[8](0.918, 0.914, 0.886, 0.882, 0.925, 0.741, 0.737, 0.765);      // mittlere Rauheit je Oberfläche (Mittel des Blaukanals)
const float GSZ[8] = float[8](1.2, 1.1, 1.0, 1.8, 1.7, 0.6, 0.8, 1.6);

varying flat vec4 c0;
varying flat vec4 c1;
varying flat vec4 c2;
varying flat vec4 c3;
// je Haus gleich, deshalb je Eckpunkt statt je Bildpunkt gerechnet
varying flat vec4 v_tint;     // Wandfarbe linear, Alter
varying flat vec4 v_trim;     // Gliederungsfarbe linear, Zufallswert der Rahmenfarbe
varying flat vec4 v_rnd;      // Texturversatz xy, zwei Zufallswerte
varying flat vec4 v_opp;      // Zeile gegenüber: Abstand, Traufhöhe über der Bezugshöhe; Achsmaß und Wandhöhe aus UV2

// an light() übergeben: Wandachsen, Lage in der Fensterachse, Öffnung
varying vec4 l_t;        // Achse entlang der Wand; Höhe des Punkts, den die Scheibe gegenüber spiegelt
varying vec4 l_u;        // Achse nach oben; Höhe des eigenen Hauses
varying vec3 l_n;
varying vec4 l_q;        // x, y in der Achse, Tiefe hinter der Wand, 1 = in der Öffnung
varying vec4 l_w;        // halbe Breite, Unterkante, Oberkante, Form
// Die Grafikkarte reicht höchstens 31 Werte weiter, die eingebauten zählen mit. Deshalb zusammengefasst,
// mehr als 15 eigene sollen es nicht werden (kopflose Prüfungen melden die Grenze nicht)
varying vec4 l_s;        // Ausladung Fensterbank, Ausladung Verdachung, SPECULAR der Fläche (Glas spiegelt stärker als Putz),
                         // Achsmaß in Arkaden (Sonne fällt durch jeden Bogen), sonst 0
varying vec3 l_o;        // Haus gegenüber im Spiegelbild der Scheibe: Farbe mal Spiegelgrad

float hash11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

float hash21(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// Linie der Breite w, über die Pixelbreite a gemittelt: wird mit der Entfernung blasser statt zu flimmern
float line(float x, float w, float a) {
	return clamp((w * 0.5 - abs(x)) / a + 0.5, 0.0, 1.0) * min(1.0, w / a);
}

// Abstand zur Öffnung (negativ innen); q.x von der Achse aus, b = halbe Breite, Unterkante, Oberkante, Form
float opening(vec2 q, vec4 b) {
	float h = (b.z - b.y) * 0.5;
	float cy = (b.y + b.z) * 0.5;
	if (b.w > 1.5) {                                  // Rundbogen
		float r = b.x;
		vec2 d = abs(vec2(q.x, q.y - (cy - r * 0.5))) - vec2(b.x, h - r * 0.5);
		return min(max(d.x, d.y), length(q - vec2(0.0, b.z - r)) - r);
	}
	if (b.w > 0.5) {                                  // flacher Segmentbogen, Stich ein Achtel der Breite
		float rise = b.x * 0.25;
		float R = (b.x * b.x + rise * rise) / (2.0 * rise);
		return max(max(abs(q.x) - b.x, b.y - q.y), length(q - vec2(0.0, b.z - R)) - R);
	}
	vec2 d = abs(vec2(q.x, q.y - cy)) - vec2(b.x, h);
	return max(d.x, d.y);
}

vec3 lin(vec3 c) {
	return pow(max(c, vec3(0.0)), vec3(2.2));
}

vec3 unpack_col(float f) {
	float b = floor(f / 65536.0);
	float g = floor((f - b * 65536.0) / 256.0);
	return lin(vec3(f - b * 65536.0 - g * 256.0, g, b) / 255.0);
}

// Bildpunkt eines Raumpunkts (0..1) in den Raumbildern: Die Kamera stand eine Raumtiefe vor der Fensterebene
vec2 room_uv(vec3 p, bool flip) {
	vec2 uv = vec2(0.5) + (clamp(p.xy, 0.0, 1.0) - 0.5) / (1.0 + clamp(p.z, 0.0, 1.0));
	return vec2(flip ? 1.0 - uv.x : uv.x, 1.0 - uv.y);
}

// Wandfarbe je Raum als Faktor auf die neutrale Hülle: meist gebrochenes Weiß, Creme oder Grau, selten ein gedeckter Ton
vec3 room_wall(float h, bool shop, bool bar) {
	if (bar) {
		return h < 0.30 ? vec3(0.92, 0.84, 0.70) : (h < 0.52 ? vec3(0.46, 0.36, 0.27) : (h < 0.72 ? vec3(0.42, 0.45, 0.35) : (h < 0.86 ? vec3(0.32, 0.42, 0.43) : vec3(0.40, 0.39, 0.38))));
	}
	if (shop) {
		return h < 0.52 ? vec3(1.02, 1.01, 0.99) : (h < 0.72 ? vec3(0.86, 0.85, 0.83) : (h < 0.82 ? vec3(0.90, 0.82, 0.68) : (h < 0.89 ? vec3(0.50, 0.62, 0.70) : (h < 0.95 ? vec3(0.55, 0.66, 0.56) : vec3(0.38, 0.38, 0.39)))));
	}
	return h < 0.34 ? vec3(1.02, 1.0, 0.97) : (h < 0.54 ? vec3(0.98, 0.93, 0.83) : (h < 0.68 ? vec3(0.87, 0.86, 0.84) : (h < 0.79 ? vec3(0.86, 0.79, 0.69) :
		(h < 0.86 ? vec3(0.72, 0.79, 0.71) : (h < 0.93 ? vec3(0.70, 0.78, 0.86) : vec3(0.93, 0.82, 0.55))))));
}

void vertex() {
	c0 = CUSTOM0;
	c1 = CUSTOM1;
	c2 = CUSTOM2;
	c3 = CUSTOM3;
	v_opp.zw = UV2;
	float seed = CUSTOM0.z;
	float rid = floor((CUSTOM0.x + 0.5) / 16.0);
	float era = floor((CUSTOM0.y + 0.5) / 8.0);
	int bits = int(CUSTOM2.z + 0.5);
	int layer = (bits >> 10) & 7;
	float h2 = hash11(seed * 13.1);
	vec3 wc = lin(COLOR.rgb);
	wc *= min(1.0, 0.64 / max(dot(wc, vec3(0.2126, 0.7152, 0.0722)), 0.001));      // auch frischer weißer Putz wirft kaum mehr als 65 % zurück
	vec3 tc = unpack_col(CUSTOM2.w);
	tc *= min(1.0, 0.58 / max(dot(tc, vec3(0.2126, 0.7152, 0.0722)), 0.001));
	// Neubauten und gepflegte Denkmale sind sauberer
	// Putz ist an den meisten Häusern seit 1990 erneuert: nur wenige tragen noch die volle Alterung. Werkstein und Klinker behalten ihre Patina
	bool masonry = layer == 2 || layer == 3 || layer == 4 || layer == 7;
	float age = era > 10.5 && era < 12.5 ? 0.35 : ((bits & 4) != 0 && layer != 2 && layer != 3 && layer != 7 ? 0.14 : (masonry ? mix(0.35, 1.0, h2) : mix(0.18, 1.0, h2 * h2 * h2)));
	v_tint = vec4(wc, age);
	v_trim = vec4(tc, hash11(seed * 8.3));
	v_rnd = vec4(vec2(hash11(seed * 3.3 + rid), hash11(seed * 5.9 + rid * 1.7)) * 7.0, hash11(seed * 91.7), h2);
	int opp = int(COLOR.a * 255.0 + 0.5);
	v_opp.xy = vec2(6.0 * pow(1.16, float(opp >> 4)), 1.0 + 2.0 * float(opp & 15));
	if ((opp & 15) == 0) { v_opp.xy = vec2(75.0, 9.0); }      // Platz, Park, Fluss: nur ferne Häuser und Bäume
	if (opp == 255) { v_opp.xy = vec2(15.0 + 12.0 * h2, 11.0 + 7.0 * hash11(seed * 13.7)); }
}

void fragment() {
	// ---- Plan auspacken -------------------------------------------------------------------------------
	float cat = mod(c0.x + 0.5, 16.0) - 0.5;
	float rid = floor((c0.x + 0.5) / 16.0);
	float st = floor(mod(c0.y + 0.5, 8.0));
	float era = floor((c0.y + 0.5) / 8.0);
	float seed = c0.z;
	int bits = int(c2.z + 0.5);
	bool f_ashlar = (bits & 1) != 0;
	bool f_rust = (bits & 2) != 0;
	bool f_clean = (bits & 4) != 0;
	bool f_sgraf = (bits & 8) != 0 && era > 15.5;
	bool f_niche = (bits & 8) != 0 && era < 15.5;      // Loggien (Großplatte) bzw. Arkaden (1950er)
	bool f_nowin = (bits & 16) != 0;
	bool f_office = (bits & 32) != 0;
	bool f_hall = (bits & 128) != 0;
	bool f_shut = (bits & 256) != 0;
	bool f_corr = (bits & 512) != 0;
	int layer = (bits >> 10) & 7;
	float rows = float((bits >> 13) & 511);
	bool f_dark = (bits & 4194304) != 0;               // Ruine, Leerstand, Baustelle: niemand macht Licht
	float fh = c2.x;
	float y0 = c2.y;
	float pitch = v_opp.z;
	float height = v_opp.w;
	vec2 p = UV;
	float ground = c1.x + c1.y * p.x;
	float h1 = v_rnd.z;
	float h2 = v_rnd.w;
	vec2 fw2 = fwidth(p);
	float fw = max(fw2.x, fw2.y) + 0.0004;            // Meter je Bildpunkt
	float aa = fw * 0.8;

	// ---- Fensterachse ---------------------------------------------------------------------------------
	float row = floor((p.y - y0) / fh);
	float col = floor(p.x / pitch);
	float xc = (col + 0.5) * pitch;
	float gc = c1.x + c1.y * xc;                       // Gelände an der Achse
	vec2 q = vec2(p.x - xc, p.y - y0 - row * fh);
	bool shop = cat > 0.5 && p.y < y0 + fh - 0.05;
	bool vacant = cat > 11.5 || f_dark;
	bool garage = st > 4.5 && st < 5.5 && height < 3.6;
	int code = int(c3.w + 0.5);
	int shp = code & 3;
	if (row < 0.5) { shp = (code >> 2) & 3; }
	else if (row > rows - 1.5) { shp = (code >> 6) & 3; }
	else if (row < 1.5) { shp = (code >> 4) & 3; }
	int mull = (code >> 8) & 7;
	vec4 win = vec4(c3.x * 0.5, c3.z, c3.z + c3.y, float(shp));
	float room_y = 0.0;                                // Fußboden des Raums in der Achse
	bool has_win = !f_nowin && row > -0.5 && row < rows - 0.5 && p.x > 0.0 && p.x < c0.w;
	if (shop) {
		// Schaufenster ab Gelände: Sockel 0,35 m, Oberkante unter dem Schild (street_life.gd setzt es auf 3,1 bis 3,6 m)
		q.y = p.y - gc;
		row = 0.0;
		float top = min(2.95, y0 + fh - gc - 0.30);
		win = vec4(pitch * 0.5 - 0.09, 0.38, top, 0.0);
		room_y = 0.12;
		has_win = !f_nowin && top > 1.6;
		mull = 0;
	} else if (has_win) {
		if (row < 0.5 && era < 15.5 && !garage) {
			// Gehweg höher als der Fußboden: Brüstung bis über das Pflaster anheben. Das Fenster ganz wegzulassen machte aus
			// Neubauten mit bodentiefen Fenstern schon bei 3 cm Gefälle ein blindes Erdgeschoss (gleiche Regel: FacadeRelief.raised)
			float lo = gc + 0.30 - y0;
			if (lo > win.y && lo < win.y + 1.15 && win.z - lo > 1.1) { win.y = lo; }
		}
		float wb = y0 + row * fh + win.y;
		has_win = (wb > gc + 0.25 || garage) && wb > c1.z + 0.15;
		if (row < 0.5 && c1.w >= 0.0) {
			// hinter dem Türmodell und in Durchfahrten sitzt kein Fenster
			float dx = floor(c1.w / 64.0) * 0.1;
			float dw = (c1.w - floor(c1.w / 64.0) * 64.0) * 0.1;
			has_win = has_win && abs(xc - dx) > dw + win.x;
		}
	}

	// Treppenhaus der Platten und Zeilenbauten: über der Haustür kleine Fenster auf halber Höhe zwischen den Geschossen
	bool stairs = mull == 7 && st < 3.5;               // Treppenhausband (Buildings._build_bays)
	if (c1.w >= 0.0 && abs(mod(c1.w, 64.0) - 8.0) < 0.5 && rows > 2.5 && !shop && !f_nowin && ((st > 1.5 && st < 2.5) || (st > 2.5 && st < 3.5 && era > 10.5 && era < 11.5))
			&& col == floor(floor(c1.w / 64.0) * 0.1 / pitch) && p.x > 0.0 && p.x < c0.w) {
		stairs = true;
		row = floor((p.y - y0) / fh - 0.5);
		q.y = p.y - y0 - (row + 0.5) * fh;
		win = vec4(min(win.x, 0.60), 0.42, 1.42, 0.0);
		has_win = row > -0.5 && row < rows - 1.5 && p.y - q.y + win.y > gc + 2.75;
		mull = 0;
	}

	// ---- Blickstrahl im Wandsystem --------------------------------------------------------------------
	vec3 T = normalize(TANGENT);
	vec3 U = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec3 N = normalize(NORMAL);
	vec3 rd = -vec3(dot(VIEW, T), dot(VIEW, U), dot(VIEW, N));
	float rz = max(-rd.z, 0.03);

	// ---- Loggien und Arkaden: Raum hinter der Wandebene, für den Blickstrahl gerechnet -----------------------
	// Danach liegen q, col und win auf der Rückwand, und die Fensterrechnung läuft dort weiter wie auf jeder Wand.
	int n_hit = 0;                                     // 1 Rückwand, 2 Seite oder Bogenleibung, 3 Decke, 4 Boden
	float n_dep = 0.0;
	vec4 nw = vec4(0.0);
	vec3 n_nrm = vec3(0.0, 0.0, 1.0);
	vec2 n_q = vec2(0.0);
	bool arcade = false;
	if (f_niche && !f_nowin && p.x > 0.0 && p.x < c0.w) {
		bool loggia = st > 1.5 && st < 2.5 && !stairs && row > 0.5 && row < rows - 0.5 && hash21(vec2(col * 1.37 + rid * 3.1, seed * 57.0)) <= 0.4;
		arcade = st < 1.5 && shop;
		if (loggia) { nw = vec4(pitch * 0.5 - 0.17, 0.02, fh - 0.20, 0.0); }
		if (arcade) { nw = vec4(pitch * 0.5 - 0.42, -0.5, min(y0 + fh - gc - 0.55, 4.7), 2.0); }
		if ((loggia || arcade) && opening(q, nw) < 0.0) {
			float wall_t = loggia ? 1.25 : 0.55;           // Tiefe der Loggia bzw. Dicke der Pfeiler
			vec2 q1 = q + rd.xy * (wall_t / rz);
			has_win = false;
			if (opening(q1, nw) > 0.0) {
				n_hit = 2;
				vec2 rel = vec2(q.x, q.y - (nw.y + nw.z) * 0.5);
				vec2 tn = abs((sign(rd.xy) * vec2(nw.x, (nw.z - nw.y) * 0.5) - rel) / (abs(rd.xy) + 1e-4));
				n_dep = clamp(min(tn.x, tn.y) * rz, 0.0, wall_t);
				n_nrm = tn.x < tn.y ? vec3(-sign(rd.x), 0.0, 0.0) : vec3(0.0, -sign(rd.y), 0.0);
				vec2 bc = q1 - vec2(0.0, nw.z - nw.x);
				if (arcade && bc.y > 0.0) { n_nrm = vec3(-normalize(bc), 0.0); }
				n_q = vec2(n_dep, q.y);
			} else if (loggia) {
				n_hit = 1;
				n_dep = wall_t;
				q = q1;
				win = vec4(nw.x - 0.28, 0.06, min(2.22, nw.z - 0.12), 0.0);
				has_win = true;
				mull = 1;
			} else {
				// Laubengang hinter den Pfeilern: läuft über die ganze Gebäudelänge durch
				float deep = 3.3;
				float ceil_y = nw.z + 0.25;
				float t = deep / rz;
				n_hit = 1;
				if (q.y + rd.y * t > ceil_y) { t = (ceil_y - q.y) / rd.y; n_hit = 3; }
				else if (q.y + rd.y * t < 0.0) { t = -q.y / rd.y; n_hit = 4; }
				float ex = p.x + rd.x * t;
				if (ex < 0.3 || ex > c0.w - 0.3) {
					t = ((ex < 0.3 ? 0.3 : c0.w - 0.3) - p.x) / rd.x;
					ex = p.x + rd.x * t;
					n_hit = 2;
					n_nrm = vec3(-sign(rd.x), 0.0, 0.0);
				}
				n_dep = t * rz;
				col = floor(ex / pitch);
				q = vec2(ex - (col + 0.5) * pitch, q.y + rd.y * t);
				n_q = vec2(ex, n_hit > 2 ? n_dep : q.y);
				if (n_hit == 1) {
					win = vec4(pitch * 0.5 - 0.16, 0.38, 2.95, 0.0);
					has_win = true;
				} else if (n_hit > 2) {
					n_nrm = vec3(0.0, n_hit == 3 ? -1.0 : 1.0, 0.0);
				}
			}
		}
	}

	if (arcade && n_hit == 0) { has_win = false; }     // Pfeiler: die Schaufenster liegen an der Rückwand des Laubengangs

	float d = opening(q, win);
	float open_m = has_win ? clamp(0.5 - d / aa * 0.5, 0.0, 1.0) : 0.0;
	float far = smoothstep(0.12, 0.45, fw);            // Fenster nur noch wenige Bildpunkte breit: Mittelwerte statt Details

	bool old = era < 7.5 || (era > 12.5 && era < 14.5) || era > 15.5;
	float rec = shop ? 0.12 : (st > 3.5 && st < 4.5 ? 0.06 : (st > 1.5 && st < 2.5 ? 0.13 : (era > 15.5 ? 0.34 : (old ? 0.21 : 0.14))));
	if (garage) { rec = 0.10; }
	vec2 gq = q + rd.xy * (rec / rz);                  // Punkt auf der zurückliegenden Glasebene
	float d2 = opening(gq, win);
	float reveal_m = open_m * clamp(0.5 + d2 / aa * 0.5, 0.0, 1.0);
	float in_m = clamp(open_m - reveal_m, 0.0, 1.0);

	// ---- Wandoberfläche -------------------------------------------------------------------------------
	vec3 tint = v_tint.rgb;
	vec3 trim = v_trim.rgb;
	vec2 off = v_rnd.xy;
	float age = v_tint.a;
	bool stone = layer == 2 || layer == 3 || layer == 7;
	bool new_b = era > 10.5 && era < 12.5;
	bool platte = st > 1.5 && st < 2.5;
	bool framed = (era < 7.5 || (era > 12.5 && era < 13.5) || era > 15.5 || (era > 9.5 && era < 10.5 && st > 0.5 && st < 1.5)) && st < 6.5 && st != 2.0 && st != 4.0 && st != 5.0;
	float wy = win.y;
	float hg = p.y - ground;
	float m2 = 0.5;
	float m4 = 0.5;
	if (hg < 1.3 || open_m > 0.0) { m4 = textureLod(noise_tex, p * 0.57 + off, log2(max(fw * 292.0, 1.0))).r; }      // nur Spritzwasser und Rahmen
	vec3 alb = vec3(1.0);
	vec3 base = tint;
	vec3 trim_c = trim * 0.95;
	vec2 nm = vec2(0.0);
	float rough = 0.85;
	float splash = 0.0;
	float ao = 1.0;
	// Mitten in der Fensteröffnung sieht man von der Wand nichts: Texturen, Quader und Verwitterung entfallen dort. Der Rand von
	// vier Bildpunkten rechnet beides, damit die Texturstufen (Ableitungen im Zweierblock) an der Kante stimmen.
	if (open_m < 1.0 || d2 > -4.0 * fw || mull == 3 || garage) {
		float m1 = 0.5;
		if (stone || layer < 2 || layer == 4) { m1 = texture(noise_tex, p * 0.021 + off).r; }
		m2 = texture(noise_tex, p * 0.093 + off * 1.3).r;
		float m3 = texture(noise_tex, vec2(p.x * 0.31, p.y * 0.022) + off).r;      // senkrechte Läufer
		vec2 uv = (p + off) / TILE[layer];
		float px = 1.0;
		if (platte) {
			// jede Großplatte hat ihren eigenen Texturausschnitt
			vec2 pl = vec2(floor(p.x / (pitch * 2.0)), floor((p.y - y0) / fh));
			uv += vec2(hash21(pl + seed), hash21(pl.yx + seed * 3.0)) * 3.7;
			px = mix(0.94, 1.05, hash21(pl * 1.7 + seed * 9.0));
		}
		alb = texture(wall_alb, vec3(uv, float(layer))).rgb * 2.5;
		float mortar = 0.0;
		rough = ROUGH[layer];
		if (fw < 0.25) {                                   // darüber ist die Normale ausgeblendet und die Rauheit gemittelt
			vec3 nrh = texture(wall_nrh, vec3(uv, float(layer))).rgb;
			nm = nrh.xy * 2.0 - 1.0;
			rough = nrh.z;
		}
		if (layer < 2) {
			// Putzfoto zurücknehmen: Farbstich weg, Flecken nach Alter
			alb = mix(vec3(dot(alb, vec3(0.30, 0.59, 0.11))), alb, 0.45);
			alb = mix(vec3(1.0), alb, mix(0.45, 0.95, age));
			nm *= layer == 0 ? 0.70 : 0.75;                // mehr wirkt bei tiefer Sonne wie Schwamm
		}
		if (layer == 4) {
			// Das Foto ist im Mittel grau, seine Steine sind also röter als die Hausfarbe und wurden mit ihr zusammen zu Lack: Farbton
			// zurücknehmen, die bläulichen Fugen vorher erkennen und als Mörtel färben. Jeder Stein bekommt seinen eigenen Brand,
			// sonst wiederholt sich das Foto alle 1,4 m. Verblender sind eine ruhige Fläche mit feinem Fugennetz: Nur Altziegel an
			// Gewerbebauten und Brandwänden streuen stark und haben fast schwarze Steine.
			bool rough_brick = st > 4.5 && st < 5.5 || c1.w < -1.5;
			float lb = dot(alb, vec3(0.30, 0.59, 0.11));
			mortar = 0.75 * smoothstep(-0.05, 0.14, (alb.b - alb.r) / max(lb, 0.05));
			vec2 bq = uv * vec2(6.0, 20.0);
			bq.x -= mod(floor(bq.y), 2.0) < 0.5 ? 0.234 : 0.70;
			float hb = hash21(floor(bq) + floor(seed * 91.0));
			// Auch ganze Steine der Vorlage sind bläulich und standen als graue Lücken in der Wand: Mörtel gibt es nur in der Fuge
			vec2 bf = 0.5 - abs(fract(bq) - 0.5);
			// In der Ferne sind die Fugen kleiner als ein Bildpunkt. Dort zählt ihr mittlerer Anteil, sonst verschwimmen diese Steine zu Flecken
			mortar *= max(max(1.0 - smoothstep(0.20, 0.30, bf.y), 1.0 - smoothstep(0.07, 0.12, bf.x)), rough_brick ? smoothstep(0.012, 0.035, fw) : 0.0);
			mortar = rough_brick ? mortar : mix(mortar, 0.25, smoothstep(0.008, 0.03, fw));
			float near_b = (1.0 - smoothstep(0.03, 0.09, fw)) * (1.0 - mortar);
			vec3 burn = mix(vec3(1.05, 0.97, 0.90), vec3(0.94, 1.02, 1.12), fract(hb * 13.7));
			if (rough_brick) {
				float own = hb > 0.94 ? 0.52 : (hb < 0.05 ? 1.26 : mix(0.78, 1.14, fract(hb * 7.3)));
				alb = mix(vec3(lb), alb, 0.30) * mix(vec3(0.95), own * burn, near_b);
				alb = mix(vec3(1.0), mix(vec3(dot(alb, vec3(0.30, 0.59, 0.11))), alb, 0.45), 0.85);
			} else {
				alb = mix(vec3(1.0), mix(vec3(lb), alb, 0.12), 0.5) * mix(vec3(0.97), mix(0.90, 1.08, fract(hb * 7.3)) * mix(vec3(1.0), burn, 0.28), near_b);
			}
		}
		if (platte && layer == 5) {
			alb = mix(vec3(1.0), alb, 0.55);               // gestrichene Platte: Beton nur noch als Struktur
			nm *= 0.6;
		}
		if (layer == 3) {
			// Alter Elbsandstein ist grau und ruhig. Die Vorlage bringt gelbe und dunkle Flecken mit, die über die gerechneten Quader
			// hinweglaufen: mit Fugen wirkte die Wand wie ein Tarnmuster. Farbstich und Streuung etwa halbieren
			alb = mix(vec3(dot(alb, vec3(0.30, 0.59, 0.11))), alb, 0.45);
			alb = mix(vec3(1.0), alb, f_ashlar || f_rust ? 0.45 : 0.70);
			nm *= f_ashlar || f_rust ? 0.55 : 0.85;
		}
		if (layer == 7) {
			// Elbsandstein ist feinkörnig und ruhig: Körnung der Vorlage zurücknehmen, dafür schwache waagerechte Bänderung
			alb = mix(vec3(1.0), mix(vec3(dot(alb, vec3(0.30, 0.59, 0.11))), alb, 0.6), 0.50);
			if (fw < 0.35) { alb *= 1.0 + (texture(noise_tex, vec2(p.x * 0.11, p.y * 1.9) + off).r - 0.5) * 0.16; }
			nm *= 0.40;
		}
		base = mix(tint, vec3(0.27, 0.25, 0.22), mortar) * alb * px;
		float relief_ao = 1.0;

		// Putz bleicht ungleichmäßig aus, Sandstein trägt dunkle Patina und einzelne helle Ergänzungen
		if (stone) {
			float pat = smoothstep(0.42, 0.78, m1 * 0.55 + m2 * 0.5 + (m3 - 0.5) * 0.25);
			base = mix(base, base * vec3(0.52, 0.515, 0.51), pat * 0.55 * age);
		} else if (layer < 2) {
			float g = dot(base, vec3(0.3, 0.59, 0.11));
			base = mix(base, mix(vec3(g), base, 0.55) * 1.10, smoothstep(0.45, 0.75, m1) * 0.55 * age);
			base *= mix(1.0, mix(1.06, 0.90, smoothstep(0.35, 0.75, m2)), age);
			// ausgebesserte Stellen: glatter, etwas heller, mit Rand
			if (h2 >= 0.55) {
				float fl = smoothstep(0.70, 0.72, texture(noise_tex, p * 0.043 + off.yx).r) * age;
				base *= 1.0 + 0.10 * fl;
				nm *= 1.0 - 0.5 * fl;
			}
		} else if (layer == 4) {
			base *= mix(1.06, 0.91, m2) * mix(1.03, 0.94, m1);
		}

		// Freie Brandwand (FacadeGables.BRAND): überputzte Kaminzüge mit Rußfahne, Decken der Geschosse, Flicken bis auf den Ziegel
		if (c1.w < -1.5) {
			float cell = floor(p.x / 4.6 + seed * 5.0);
			float r1 = hash21(vec2(cell, seed * 41.0));
			float cx = (fract(p.x / 4.6 + seed * 5.0) - 0.5) * 4.6 - (r1 - 0.5) * 2.0;
			float half_w = mix(0.24, 0.52, fract(r1 * 7.3));
			float flue = step(0.38, r1) * (1.0 - smoothstep(half_w - 0.03, half_w + 0.03 + aa, abs(cx)));
			float soot = smoothstep(0.30, 0.75, m2) * smoothstep(height - 14.0, height + 2.0, p.y);
			base *= 1.0 - flue * (0.07 + 0.30 * soot);
			base *= 1.0 - 0.16 * line((fract((p.y - y0) / fh + 0.5) - 0.5) * fh, 0.16, aa * 2.0) * smoothstep(0.35, 0.6, m1);
			// Gut die Hälfte ist überputzt, ein Viertel hat Schadstellen (unter der Dachkante und am Fuß mehr), der Rest war nie verputzt.
			// Gleichmäßig verteilte Flecken auf jeder Wand sahen aus wie ein Kuhfell.
			float hb = hash11(seed * 37.0 + 3.0);
			float wet = max(smoothstep(height - 4.0, height, p.y), 1.0 - smoothstep(0.4, 2.6, p.y - ground));
			float lim = layer == 4 ? 9.0 : (hb > 0.80 ? 0.20 : (hb > 0.55 ? 0.84 - 0.14 * wet : 9.0));
			float nb = textureLod(noise_tex, p * vec2(0.031, 0.024) + off.yx, log2(max(fw * 32.0, 1.0))).r
				+ (textureLod(noise_tex, p * 0.29 + off, log2(max(fw * 300.0, 1.0))).r - 0.5) * 0.20;
			float bare = smoothstep(lim - 0.012, lim + 0.012, nb);
			base = mix(base, vec3(0.33, 0.31, 0.28), 0.6 * smoothstep(lim - 0.075, lim - 0.045, nb) * (1.0 - bare));      // Unterputz am Rand
			vec2 bk = vec2(p.x / 0.25 + 0.5 * mod(floor(p.y / 0.077), 2.0), p.y / 0.077);
			float jt = max(line((fract(bk.x) - 0.5) * 0.25 - 0.119, 0.012, aa), line((fract(bk.y) - 0.5) * 0.077 - 0.033, 0.012, aa));
			vec3 brick = vec3(0.215, 0.115, 0.080) * mix(0.75, 1.2, mix(hash21(floor(bk)), 0.5, smoothstep(0.03, 0.09, fw)));
			base = mix(base, mix(brick, vec3(0.30, 0.28, 0.25), jt * 0.8), bare);
			float mend = smoothstep(0.60, 0.61, textureLod(noise_tex, p * vec2(0.027, 0.036) + off, log2(max(fw * 36.0, 1.0))).r) * (1.0 - bare);
			base *= 1.0 + 0.13 * mend;                      // neuer Putz über alten Schäden
		}

		// Quader: Fugen gerechnet, jeder Stein mit eigenem Ton (Dresdner Sandstein: alte dunkle neben neuen hellen Steinen)
		float eg_top = y0 + fh - 0.20;
		bool rust = f_rust && p.y < eg_top && p.y > ground - 0.5 && !shop;
		float far_q = smoothstep(0.35, 0.50, fw);          // Steine und Fugen kleiner als ein Bildpunkt: nur noch ihr Mittelwert
		vec3 plain = base * (stone ? 0.95 : 1.0) * (rust ? 0.945 : 0.99);
		if ((f_ashlar || rust) && far_q >= 1.0) { base = plain; }
		else if (f_ashlar || rust) {
			float qh = rust ? (fh - 0.20) / max(floor((fh - 0.20) / 0.50), 1.0) : 0.44;
			float yy = rust ? p.y - y0 : p.y;
			float qr = floor(yy / qh);
			float qw = (rust ? 1.30 : 1.05) * mix(0.85, 1.2, hash11(qr * 1.37 + seed * 5.0));
			float qx = p.x / qw + hash11(qr * 3.1 + seed) * 0.35 + mod(qr, 2.0) * 0.5;
			bool strips = rust && !stone;                   // Bandrustika im Putz: nur waagerechte Fugen
			vec2 qf = vec2((fract(qx) - 0.5) * qw, (fract(yy / qh) - 0.5) * qh);
			vec2 ed = vec2(qw * 0.5 - abs(qf.x), qh * 0.5 - abs(qf.y));
			if (strips) { ed.x = 1.0; }
			float gw = rust ? 0.045 : 0.008;                // Fugenbreite
			float jy = line(ed.y, gw, aa * 1.4);
			float jx = strips ? 0.0 : line(ed.x, gw, aa * 1.4);
			float joint = max(jx, jy);
			if (stone) {
				float hv = hash21(vec2(floor(qx), qr) + seed * 7.0);
				float each = layer == 3 ? 0.5 : 1.0;
				base *= mix(0.95, mix(0.80, 1.10, hv) * (hv > 0.93 ? 1.22 : 1.0), each);
				base = mix(base, base * mix(vec3(1.05, 0.98, 0.88), vec3(0.93, 0.98, 1.03), hash11(hv * 91.0)), 0.6 * each);
			}
			base *= 1.0 - joint * (rust ? 0.55 : 0.42);
			base = mix(base, plain, far_q);
			relief_ao *= 1.0 - joint * 0.45;
			if (rust) {
				// gefaste Kanten: Normale kippt zur Fuge
				float bev = 0.05;
				float fade = clamp(1.6 - fw / 0.03, 0.0, 1.0);
				nm.y += -sign(qf.y) * -1.0 * (1.0 - smoothstep(0.0, bev, ed.y)) * 0.75 * fade;
				nm.x += strips ? 0.0 : sign(qf.x) * (1.0 - smoothstep(0.0, bev, ed.x)) * 0.75 * fade;
			}
		}
		if (f_sgraf) {
			// Diamantquaderfries in Kratzputz unter der Traufe, wie an den Schlossfassaden
			float fy = p.y - (y0 + rows * fh - 0.02);
			float fhh = height - 1.05 - (y0 + rows * fh - 0.02);
			if (fy > 0.0 && fhh > 0.35) {
				float ch = min(fhh, 0.62);
				vec2 cq = vec2(fract(p.x / (ch * 1.7)) - 0.5, clamp(fy / ch, 0.0, 1.0) - 0.5);
				float up = step(abs(cq.x), abs(cq.y));
				float tone = up > 0.5 ? (cq.y > 0.0 ? 1.04 : 0.62) : (cq.x > 0.0 ? 0.74 : 0.90);
				float ins = step(fy, ch) * (1.0 - smoothstep(0.02, 0.08, fw));
				base *= mix(1.0, tone, ins);
			}
		}

		// Großplatten (WBS 70): Fugenraster, Farbachsen am Treppenhaus
		if (platte) {
			float jx = line((fract(p.x / (pitch * 2.0) + 0.5) - 0.5) * pitch * 2.0, 0.028, aa);
			float jy = line((fract((p.y - y0) / fh + 0.5) - 0.5) * fh, 0.028, aa);
			float j = max(jx, jy) * step(y0 - 0.1, p.y);
			if (layer != 6) {
				float panel = floor(p.x / (pitch * 2.0));
				if (hash21(vec2(panel, floor(seed * 33.0) + rid)) > 0.80) {
					vec3 acc = h2 < 0.33 ? vec3(0.50, 0.21, 0.07) : (h2 < 0.66 ? vec3(0.20, 0.31, 0.12) : vec3(0.52, 0.36, 0.08));
					base = mix(base, acc * alb, 0.8);
				}
			} else {
				// Waschbeton: dunkle Läufer unter den Fugen. Manche Platten sind fast sauber, sonst wirkt die Wand wie gestreift
				float own = hash21(vec2(floor(p.x / (pitch * 2.0)) * 1.3 + seed * 7.0, floor((p.y - y0) / fh) * 0.7));
				base *= 1.0 - mix(0.03, 0.24, own * own) * smoothstep(0.42, 0.75, m3) * exp(-fract(-(p.y - y0) / fh) * 1.5);
			}
			if (layer == 1) {
				// keramische Fliesen, 15 cm, jede mit leicht eigenem Ton und Glanz
				vec2 tq = p / 0.15;
				vec2 tf = (fract(tq) - 0.5) * 0.15;
				float near = 1.0 - smoothstep(0.02, 0.07, fw);
				float tv = hash21(floor(tq) + seed * 9.0);
				base = tint * px * mix(1.0, mix(0.90, 1.07, tv), near) * mix(1.02, 0.90, m2);
				base *= 1.0 - 0.32 * max(line(0.075 - abs(tf.x), 0.006, aa), line(0.075 - abs(tf.y), 0.006, aa));
				nm = (vec2(tv, fract(tv * 7.3)) - 0.5) * 0.05 * near;
				rough = 0.32;
			}
			base *= 1.0 - 0.5 * j;
			relief_ao *= 1.0 - 0.4 * j;
			if (p.y < y0 - 0.05) {
				base = vec3(0.24, 0.235, 0.22) * mix(vec3(1.0), alb, 0.8);     // Kellersockel
			}
		}

		// Glasbauten: Brüstungs- und Lisenenfelder aus Blech
		if (st > 3.5 && st < 4.5) {
			base = mix(tint * 0.75, vec3(dot(tint, vec3(0.333))) * 0.7, 0.4) * mix(vec3(1.0), alb, 0.2);
			float j = max(line(p.x - floor(p.x / pitch + 0.5) * pitch, 0.02, aa), line(q.y, 0.02, aa));
			base *= 1.0 - 0.5 * j;
			nm *= 0.15;
			rough = 0.42;
		}
		if (f_corr) {
			// Trapezblech
			float w = fract(p.x / 0.25);
			float s = smoothstep(0.10, 0.22, w) - smoothstep(0.55, 0.67, w);
			float ds = (step(0.10, w) * step(w, 0.22) - step(0.55, w) * step(w, 0.67)) * (1.0 - smoothstep(0.02, 0.09, fw));
			base = tint * mix(0.86, 1.0, s) * mix(1.0, 0.86, m3);
			nm = vec2(-ds * 0.8, 0.0);
			rough = 0.5;
			base *= 1.0 - 0.35 * line((fract((p.y - y0) / 4.2) - 0.5) * 4.2, 0.02, aa);
		}

		// ---- Gliederung in der Fläche: Gewände, Fensterbank (auch dort, wo die plastischen Teile fern ausgeblendet sind) -------
		trim_c = trim * mix(vec3(1.0), alb, stone ? 1.0 : (layer == 4 ? 0.0 : 0.6)) * mix(1.05, 0.85, m2);
		if (n_hit == 0 && !f_nowin && rows > 1.5 && st < 6.5 && (era < 6.5 || (era > 12.5 && era < 13.5) || (era > 18.5 && era < 19.5) || (era > 9.5 && era < 10.5 && st > 0.5 && st < 1.5))) {
			float by = p.y - y0 - fh * (era > 18.5 ? clamp(floor((p.y - y0) / fh + 0.5), 1.0, rows - 1.0) : 1.0);
			float bl = line(by, 0.20, aa);
			if ((era > 3.5 && era < 6.5) || (era > 12.5 && era < 13.5)) { bl = max(bl, line(q.y - wy + 0.085, 0.07, aa) * step(0.5, row) * step(row, rows - 0.5) * (1.0 - open_m)); }
			base = mix(base, trim_c, bl);
			// Schatten unter dem Gesims, sobald das plastische Bauteil fehlt
			base *= 1.0 - 0.35 * line(by + 0.16, 0.12, aa) * smoothstep(0.06, 0.14, fw);
		}
		if (has_win && !shop && !garage) {
			if (framed) {
				float jm = clamp((0.15 - d) / aa * 0.5 + 0.5, 0.0, 1.0) * step(wy - 0.02, q.y) * (1.0 - open_m);
				base = mix(base, trim_c, jm);
			}
			float sl = line(q.y - wy + 0.03, 0.08, aa) * clamp((win.x + 0.14 - abs(q.x)) / aa, 0.0, 1.0);
			base = mix(base, framed ? trim_c : trim * 0.9, sl * (1.0 - open_m));
		}

		if (n_hit > 0) {
			vec3 st_c = trim * mix(vec3(1.0), alb, 0.5);
			vec3 side_c = arcade ? st_c : min(tint * 1.15, vec3(0.62));
			base = side_c;
			if (n_hit == 3) { base = vec3(0.50, 0.485, 0.45); }
			if (n_hit == 4) {
				vec2 fq = abs(fract(n_q / vec2(0.6, 0.4)) - 0.5) * vec2(0.6, 0.4);
				base = vec3(0.20, 0.19, 0.175) * mix(0.85, 1.1, hash21(floor(n_q / vec2(0.6, 0.4)))) * (1.0 - 0.4 * max(line(0.3 - fq.x, 0.008, aa * 2.0), line(0.2 - fq.y, 0.008, aa * 2.0)));
			}
			nm = vec2(0.0);
			rough = 0.85;
			relief_ao = 1.0;
		}

		// ---- Verwitterung ---------------------------------------------------------------------------------
		// Läufer: auf Werkstein überall, auf Putz nur unter der Traufe. Freie Putzflächen bleiben ruhig
		float grime = (stone ? 0.13 : 0.20 * mix(0.12, 1.0, smoothstep(height - 3.2, height - 0.8, p.y))) * smoothstep(0.38, 0.72, m3) * age;
		grime += 0.28 * smoothstep(height - 2.2, height - 0.5, p.y) * smoothstep(0.3, 0.7, m2) * age;      // Ruß unter dem Gesims
		splash = smoothstep(0.75, 0.0, hg - m4 * 0.45);                                  // Spritzwasser am Boden
		if (has_win && !shop) {
			// Regenläufer unter der Fensterbank, am stärksten an ihren Enden
			float below = wy - 0.07 - q.y;
			if (below > 0.0) {
				float ex = abs(q.x);
				float ends = exp(-abs(ex - win.x - 0.05) * 9.0) + 0.35 * step(ex, win.x);
				float ns = textureLod(noise_tex, vec2(p.x * 1.9 + seed * 7.0, p.y * 0.11), log2(max(max(fw2.x * 973.0, fw2.y * 56.0), 1.0))).r;
				grime += 0.40 * ends * exp(-below * 1.3) * smoothstep(0.32, 0.65, ns) * mix(0.35, 1.0, age);
			}
		}
		if (st > 3.5 && st < 4.5) { grime *= 0.3; }
		if (platte) { grime *= 0.55; }                    // Kiesel und Fliesen waschen sich gleichmäßiger ab als Putz
		if (n_hit > 0) { grime = 0.0; splash = 0.0; }
		base *= 1.0 - clamp(grime, 0.0, 0.65) * (stone ? vec3(0.95, 0.97, 1.0) : vec3(0.80, 0.86, 0.95));
		base = mix(base, base * vec3(0.52, 0.51, 0.46) + vec3(0.006, 0.008, 0.003), splash * 0.62);
		rough = mix(rough, 0.95, splash * 0.5);
		ao = relief_ao * mix(0.62, 1.0, smoothstep(-0.05, 0.7, hg)) * mix(1.0, 0.72, smoothstep(height - 1.3, height - 0.45, p.y));

	}
	if (n_hit > 0) {
		// Himmelslicht nimmt mit der Tiefe ab; Decke und Rückwand der Loggia bleiben durch die offene Front heller
		ao = mix(1.0, arcade ? 0.34 : 0.50, smoothstep(0.0, arcade ? 2.4 : 1.2, n_dep));
	}

	// ---- Graffiti: nie an Schloss, Kirchen und Denkmalen -------------------------------------------------
	if (has_graffiti && n_hit == 0 && !f_clean && !shop && hg > 0.0 && hg < 2.6 && st < 6.5) {
		// meist an Hallen, Trafohäuschen, Garagen und fensterlosen Seitenwänden; an gepflegten Wohnfassaden die Ausnahme
		float prob = st > 4.5 && st < 5.5 || height < 3.8 ? 0.35 : (f_nowin ? 0.16 : (platte || (st > 2.5 && st < 3.5) ? 0.03 : (era < 3.5 || new_b ? 0.0 : 0.012)));
		float blk = floor(p.x / 4.5);
		float g0 = hash21(vec2(blk * 1.7 + rid * 3.0, seed * 71.0));
		if (g0 < prob * graffiti_density) {
			float gcell = floor(hash11(g0 * 131.0 + blk) * 7.999);
			float gsz = GSZ[int(gcell)] * mix(0.9, 1.15, hash11(g0 * 17.0));
			float gx0 = blk * 4.5 + hash11(g0 * 29.0) * (4.5 - gsz);
			float gy0 = max(mix(0.9, 1.5, hash11(g0 * 41.0)) - gsz * 0.5, 0.3);
			vec2 g = vec2(1.0 - (p.x - gx0) / gsz, 1.0 - (hg - gy0) / gsz);      // UV.x läuft von außen gesehen nach links
			if (g.x > 0.0 && g.x < 1.0 && g.y > 0.0 && g.y < 1.0) {
				vec2 guv = (g + vec2(mod(gcell, 4.0), floor(gcell / 4.0))) / vec2(4.0, 2.0);
				vec4 gt = textureLod(graffiti_atlas, guv, log2(max(fw / gsz * 512.0, 1.0)));
				base = mix(base, gt.rgb * 0.75 * mix(vec3(1.0), alb, 0.5), gt.a * 0.85 * (1.0 - open_m));
			}
		}
	}

	// ---- Fenster ------------------------------------------------------------------------------------------
	vec3 nv = vec3(nm * (1.0 - smoothstep(0.03, 0.25, fw)), 1.0);
	vec3 emis = vec3(0.0);
	if (n_hit > 1) { nv = normalize(n_nrm + vec3(0.0, 0.0, 0.06)); }
	if (arcade && n_hit > 0) {
		// Deckenleuchten im Laubengang, eine je Achse; ihr Licht liegt auf Boden, Decke und Rückwand
		vec2 lc = vec2((fract(n_q.x / pitch) - 0.5) * pitch, n_dep - 1.9);
		float fall = exp(-dot(lc, lc) * 0.35);
		vec3 warm = vec3(1.0, 0.82, 0.58) * night * smoothstep(0.02, 0.12, lit_frac);
		emis += base * warm * (0.05 + 0.17 * fall);         // bleibt unter den Schaufenstern (0,3 bis 0,6)
		if (n_hit == 3) { emis += warm * 0.70 * (1.0 - smoothstep(0.13, 0.15 + aa, length(lc))); }
	}
	vec3 emis_n = emis;
	float spec = 0.35;
	float depth = 0.0;
	float glass = 0.0;
	float pane = 0.0;                                  // Glasanteil des Bildpunkts, ohne die Abschwächung in der Ferne
	l_o = vec3(0.0);
	l_t = vec4(T, 0.0);
	l_u = vec4(U, 0.0);
	if (open_m > 0.0) {
		float wid = hash21(vec2(col, row) + seed * 17.0 + rid * 5.3);
		// Laibung: welche Seite trifft der Blick, und wie tief
		vec2 half_o = vec2(win.x, (win.z - win.y) * 0.5);
		vec2 rel = vec2(q.x, q.y - (win.y + win.z) * 0.5);
		vec2 tt = (sign(rd.xy) * half_o - rel) / (abs(rd.xy) + 1e-4) * sign(rd.xy);
		tt = abs(tt);
		bool side = tt.x < tt.y;
		float hit = clamp(min(tt.x, tt.y) * rz, 0.0, rec);
		vec3 rev_c = (framed || stone ? trim_c : tint * mix(vec3(1.0), alb, 0.5) * 0.95) * (side ? 0.92 : (rd.y > 0.0 ? 0.80 : 0.72));
		vec3 rev_n = side ? vec3(-sign(rd.x), 0.0, 0.12) : vec3(0.0, -sign(rd.y), 0.12);

		// Rahmen: Blendrahmen, Flügel, Kämpfer, Sprossen
		vec2 g = vec2(gq.x, gq.y - win.y);
		vec2 gs = vec2(win.x * 2.0, win.z - win.y);
		float faa = aa * 1.1;
		float fr = clamp((d2 + 0.055) / faa + 0.5, 0.0, 1.0);
		float bars = 0.0;
		vec2 leaf = vec2(0.0);
		float edge_x = 1.0;                              // Abstand zur nächsten Rahmenkante, für die Profilkante
		float stone_bar = 0.0;
		if (shop) {
			float ty = gs.y - 0.55;
			fr = max(fr, line(g.y - ty, 0.05, faa) * step(2.2, gs.y));
			leaf = vec2(0.0, step(ty, g.y));
			edge_x = min(abs(g.y - ty), win.x - abs(g.x));
		} else if (mull == 1) {
			float ky = gs.y * 0.69;
			float wing = step(0.75, gs.x);                 // schmale Erkerfenster: ein Flügel unter dem Kämpfer
			bars = max(line(g.y - ky, 0.095, faa), line(g.x, g.y < ky ? 0.105 : 0.06, faa) * wing);
			leaf = vec2(step(0.0, g.x) * wing, step(ky, g.y));
			edge_x = min(abs(g.y - ky), mix(9.0, abs(g.x), wing));
		} else if (mull == 2) {
			bars = line(g.x, 0.105, faa);
			leaf.x = step(0.0, g.x);
			edge_x = abs(g.x);
		} else if (mull == 3) {
			stone_bar = max(line(g.x, 0.17, faa), line(g.y - gs.y * 0.64, 0.15, faa));
			vec2 c4 = vec2(abs(abs(g.x) - 0.085 - 0.025), abs(abs(g.y - gs.y * 0.64) - 0.075 - 0.025));
			bars = max(max(line(c4.x, 0.05, faa), line(c4.y, 0.05, faa)), line((fract(g.y / 0.42) - 0.5) * 0.42, 0.022, faa));
			leaf = vec2(step(0.0, g.x), step(gs.y * 0.64, g.y));
			edge_x = min(c4.x, c4.y);
		} else if (mull == 4) {
			float nb = max(floor(gs.y / 0.48 + 0.5), 2.0);
			float cy = (fract(g.y / gs.y * nb + 0.5) - 0.5) * gs.y / nb;
			float inner = step(0.05, g.y) * step(g.y, gs.y - 0.05);
			bars = max(line(g.x, 0.10, faa), max(line(cy, 0.026, faa) * inner, line(abs(g.x) - win.x * 0.52, 0.026, faa) * step(1.0, gs.x)));
			leaf = vec2(step(0.0, g.x), floor(g.y / gs.y * nb));
			edge_x = min(abs(g.x), abs(cy));
		} else if (mull == 5) {
			float sx = win.x * (wid > 0.5 ? 0.30 : -0.30) * (platte ? 1.0 : 0.0) + (platte ? 0.0 : (gs.x > 1.25 ? 0.001 : 9.0));
			bars = line(g.x - sx, 0.115, faa);
			leaf.x = step(sx, g.x);
			edge_x = abs(g.x - sx);
		} else if (mull == 6 || mull == 7) {
			vec2 cs = mull == 6 ? vec2(0.46, 0.52) : vec2(0.50, 0.55);
			cs = gs / max(floor(gs / cs + 0.5), vec2(1.0));
			vec2 cc = (fract(vec2(g.x + win.x, g.y) / cs + 0.5) - 0.5) * cs;
			bars = max(line(cc.x, 0.034, faa), line(cc.y, 0.034, faa));
			leaf = floor(vec2(g.x + win.x, g.y) / cs);
			edge_x = min(abs(cc.x), abs(cc.y));
		}
		// Flügelrahmen innen um jede Scheibe
		if (!shop && mull > 0 && mull < 6) {
			fr = max(fr, clamp((d2 + 0.095) / faa + 0.5, 0.0, 1.0));
		}
		float frame = max(fr, bars);
		if (st > 3.5 && st < 4.5) { frame = max(clamp((d2 + 0.035) / faa + 0.5, 0.0, 1.0), line(g.y - gs.y * 0.30, 0.045, faa) * step(1.9, gs.y)); }
		vec3 frame_c = vec3(0.60, 0.59, 0.55);
		float fc = v_trim.a;
		if (shop) { frame_c = fc < 0.5 ? vec3(0.035, 0.037, 0.04) : (fc < 0.75 ? vec3(0.16, 0.09, 0.05) : vec3(0.42, 0.42, 0.40)); }
		else if (st > 3.5 && st < 5.5) { frame_c = fc < 0.6 ? vec3(0.05, 0.055, 0.06) : vec3(0.32, 0.33, 0.33); }
		else if (new_b && fc > 0.5) { frame_c = vec3(0.075, 0.08, 0.085); }
		else if (old && era < 15.5) { frame_c = fc < 0.66 ? vec3(0.62, 0.60, 0.54) : (fc < 0.80 ? vec3(0.045, 0.085, 0.055) : (fc < 0.92 ? vec3(0.13, 0.055, 0.03) : vec3(0.22, 0.21, 0.19))); }
		else if (era > 15.5) { frame_c = fc < 0.7 ? vec3(0.50, 0.48, 0.42) : vec3(0.09, 0.065, 0.045); }
		frame_c *= mix(0.86, 1.05, m4);

		// Glas: jede Scheibe sitzt minimal schief, altes Glas zieht Schlieren; dadurch bricht das Spiegelbild von Scheibe zu Scheibe
		vec2 pid = vec2(col * 7.0 + leaf.x * 3.0 + rid, row * 5.0 + leaf.y);
		vec2 tilt = (vec2(hash21(pid + seed), hash21(pid.yx + seed * 3.0)) - 0.5) * (old ? 0.0175 : 0.0087);      // bis 0,5 bzw. 0,25 Grad
		// Verzerrung gerechnet statt aus einer Textur: 8 Bit Auflösung gaben sichtbare Stufen im Spiegelbild
		vec2 wv = gq * vec2(2.3, 1.7) + pid * 1.37;
		vec2 wn = vec2(sin(wv.y * 1.9 + 1.7 * sin(wv.x * 1.1)) + 0.5 * sin(wv.x * 3.7 + wv.y), sin(wv.x * 1.6 + 1.3 * sin(wv.y * 1.3)) + 0.5 * sin(wv.y * 3.1 - wv.x));
		tilt = shop ? tilt * 0.4 : tilt;
		// Wellen in der Ferne auslaufen lassen: Godot rechnet Normalensprünge zwischen Bildpunkten sonst in Rauheit um
		tilt += wn * ((shop ? 0.0010 : (old ? 0.0030 : 0.0010)) * (1.0 - smoothstep(0.04, 0.12, fw)));
		float shutter = 0.0;
		float shut_dn = 0.0;
		if (f_shut && !shop && !stairs) {
			float sk = hash21(vec2(col * 1.3 + rid, row * 4.1) + seed * 11.0);
			float dn = sk < 0.10 ? 1.0 : (sk < 0.30 ? hash11(sk * 77.0) * 0.7 : 0.06);
			dn = mix(dn, max(dn, step(sk, 0.35)), night);                       // abends sind mehr Läden unten
			shut_dn = dn;
			shutter = step(1.0 - dn, (gq.y - win.y) / gs.y) * in_m * step(gq.y, win.z - 0.15);
			// Kasten unter dem Sturz, in Rahmenfarbe; die Führungsschienen sitzen auf dem Blendrahmen
			float kb = clamp((gq.y - win.z + 0.15) / faa + 0.5, 0.0, 1.0);
			frame = max(frame, kb);
			frame_c *= 1.0 - 0.45 * line(gq.y - win.z + 0.155, 0.02, faa);
		}
		glass = garage || shutter > 0.0 ? 0.0 : in_m * (1.0 - frame) * (1.0 - stone_bar);
		float cloth = 0.0;
		vec3 glass_a = vec3(0.008);
		emis = vec3(0.0);
		if (glass > 0.004) {                             // Rahmen und Laibung brauchen keinen Raum
			float day = 1.0 - night;

			// Raum dahinter: ein Bild je Raum, für den Blickstrahl auf den Raumkasten zurückgerechnet (echte Parallaxe)
			// Zwei Achsen je Raum, solange er damit nicht breiter als die aufgenommenen 5,4 m wirkt (gestauchte Möbel fallen sofort auf)
			// Erkerseiten, Turmseiten und Glasfassaden sind schmaler: dort liegen entsprechend mehr Achsen vor einem Raum (FacadeBays._axes)
			float two = stairs ? 1.0 : (pitch < 1.6 && !shop ? max(floor(5.6 / pitch), 2.0) : (pitch < (shop ? 3.6 : 3.4) ? 2.0 : 1.0));
			float rcol = floor(col / two);
			float rh = shop ? max(win.z + 0.45, 3.0) : fh - 0.12;
			float rw = !shop && pitch > 6.4 && win.x < 1.6 ? 5.6 : pitch * two;   // einzelne Achse im breiten Giebel: Zimmer in üblicher Breite
			vec3 rs = vec3(rw, rh, clamp(rw * 0.95, 3.6, 6.0));
			float r_id = hash21(vec2(rcol * 3.1 + 5.0 + rid * 2.3, row * 1.7) + seed * 23.0);
			// Gardinen, Stores, Lamellen und Rollläden
			vec2 cq = q + rd.xy * ((rec + 0.07) / rz);
			vec2 cr = vec2((cq.x + win.x) / gs.x, (cq.y - win.y) / gs.y);
			float sheer = 0.0;                               // Durchsicht
			vec3 cloth_c = vec3(0.62, 0.60, 0.55);
			float ck = hash21(vec2(rcol * 1.7 + rid, row * 2.3) + seed * 31.0);
			float fold = 0.80 + 0.20 * sin(cq.x * 46.0 + 3.0 * sin(cq.x * 9.0 + wid * 20.0)) * (1.0 - smoothstep(0.01, 0.05, fw));
			if (!shop && !garage && !stairs && !f_dark && !(st > 4.5 && st < 5.5)) {
				if (f_office || f_hall || (st > 3.5 && st < 4.5)) {
					if (ck < 0.38) {                         // Lamellenvorhang, verschieden weit heruntergelassen
						float dn = 1.0 - hash11(ck * 71.0 + wid) * 0.9;
						cloth = step(dn, cr.y);
						fold = 0.72 + 0.28 * smoothstep(0.2, 0.8, fract(cq.y / 0.06)) * (1.0 - smoothstep(0.012, 0.03, fw));
						cloth_c = vec3(0.50, 0.50, 0.48);
						sheer = 0.12;
					}
				} else if (ck < 0.30) {                      // Store über das ganze Fenster
					cloth = 1.0;
					sheer = 0.38;
				} else if (ck < 0.46) {                      // Scheibengardine unten
					cloth = step(cr.y, 0.52);
					sheer = 0.30;
				} else if (ck < 0.74) {                      // seitliche Vorhänge
					float wd = mix(0.13, 0.30, hash11(ck * 21.0));
					cloth = 1.0 - step(wd, cr.x) * step(cr.x, 1.0 - wd);
					float cc = hash11(ck * 13.0);
					cloth_c = cc < 0.5 ? vec3(0.50, 0.46, 0.38) : (cc < 0.65 ? vec3(0.20, 0.24, 0.27) : (cc < 0.8 ? vec3(0.30, 0.20, 0.13) : vec3(0.36, 0.36, 0.33)));
				} else if (ck < 0.82) {                      // Rollo
					cloth = step(1.0 - hash11(ck * 71.0) * 0.8, cr.y);
					fold = 1.0;
					cloth_c = vec3(0.55, 0.52, 0.44);
					sheer = 0.08;
				}
			}
			// Licht: tags dunkle Räume mit etwas Tageslicht am Fenster, nachts Lampen. Nebeneinanderliegende Räume bilden eine Wohnung:
			// Ist niemand da, bleibt sie dunkel, sonst brennt in gut der Hälfte der Räume Licht, meist im selben Farbton.
			bool office = f_office || (st > 3.5 && st < 4.5);
			float flat_n = floor((rcol + floor(seed * 7.0)) / (two > 1.5 ? 2.0 : 3.0));
			float lp = hash21(vec2(flat_n * 0.37 + 11.0 + rid, row * 0.73) + seed * 53.0);      // Wohnung
			float rp = hash21(vec2(rcol * 1.9 + 3.0, row * 1.31 + rid) + seed * 29.0);              // Raum
			float frac = lit_frac * (office ? 0.45 : (f_hall ? 0.35 : 1.0));
			float home = min(frac * 1.6, 0.96);
			float on = shop ? (vacant ? 0.0 : 1.0) : step(1.0 - home, lp) * step(rp * home, frac);
			float kind = hash11(rp * 131.0);
			vec3 lamp = mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.50, 0.17), hash11(lp * 77.0));      // 2.700 bis 3.000 K
			float br = mix(0.12, 1.0, pow(hash11(rp * 191.0), 2.0));
			if (stairs) {
				// Treppenlicht läuft über eine Zeitschaltuhr: alle Fenster des Aufgangs gemeinsam an oder aus
				on = step(hash21(vec2(rid * 1.7, seed * 83.0)), lit_frac * 0.9);
				lamp = vec3(0.92, 0.66, 0.40);
				br = 0.42;
			} else if (office || f_hall) {
				lamp = vec3(0.74, 0.58, 0.41);
				br = 0.45 + 0.35 * br;
			} else if (kind > 0.95) {
				// nur der Fernseher: bläulich, springt mit den Bildschnitten
				float cut = TIME * 0.9 + rp * 300.0;
				float now = mix(hash11(floor(cut)), hash11(floor(cut) + 1.0), smoothstep(0.0, 0.12, fract(cut)));
				lamp = mix(vec3(0.34, 0.55, 1.0), vec3(0.66, 0.76, 1.0), now);
				br = 0.10 + 0.24 * now;
			} else if (kind > 0.72) {
				lamp = vec3(1.0, 0.66, 0.38);                // Küche, Bad: 4.000 K
				br = 0.25 + 0.6 * br;
			}
			float glow = mix(0.32, 0.66, sheer * 2.0);        // so viel Raumlicht tragen Gardinen nach außen
			if (f_dark) { on = 0.0; }
			if (night > 0.2 && !office && !f_hall && !stairs && !shop && !garage && !f_dark) {
				// Abends ziehen viele die Vorhänge zu, nicht alle zur selben Zeit: Das Fenster glimmt nur noch in der Farbe des Stoffs
				float dh = hash11(rp * 211.0);
				if (dh < 0.42 && night > 0.25 + 1.6 * dh) {
					float cc = hash11(rp * 57.0);
					cloth = 1.0;
					sheer = 0.0;
					glow = 0.34;
					cloth_c = cc < 0.34 ? vec3(0.55, 0.48, 0.36) : (cc < 0.56 ? vec3(0.42, 0.42, 0.40) : (cc < 0.74 ? vec3(0.42, 0.22, 0.13) : (cc < 0.88 ? vec3(0.34, 0.36, 0.22) : vec3(0.27, 0.33, 0.40))));
				}
			}
			if (shop) {
				float shl = hash11(r_id * 41.0 + 0.3);
				lamp = cat > 5.5 && cat < 6.5 ? mix(vec3(1.0, 0.62, 0.34), vec3(1.0, 0.80, 0.55), shl) : mix(vec3(1.0, 0.82, 0.62), vec3(0.95, 0.98, 1.0), shl);
				br = mix(0.80, 1.08, hash11(r_id * 61.0));
			}
			// Raum hinter dichten Vorhängen und nachts hinter dunklen Fenstern bleibt unsichtbar
			vec3 room = vec3(0.0);
			float dz = 1.0;
			if ((cloth < 0.999 || sheer > 0.01) && (day > 0.002 || on > 0.5)) {
				vec3 o = vec3((gq.x + rw * 0.5 + (col - rcol * two - (two - 1.0) * 0.5) * pitch) / rs.x, (gq.y - room_y) / rs.y, 0.0);
				vec3 dirr = vec3(rd.xy / rs.xy, rz / rs.z);
				vec3 tb = vec3(((dirr.x > 0.0 ? 1.0 : 0.0) - o.x) / (abs(dirr.x) < 1e-4 ? 1e-4 : dirr.x), ((dirr.y > 0.0 ? 1.0 : 0.0) - o.y) / (abs(dirr.y) < 1e-4 ? 1e-4 : dirr.y), 1.0 / dirr.z);
				float tm = min(tb.z, min(tb.x, tb.y));
				vec3 hp = o + dirr * max(tm, 0.0);
				dz = clamp(hp.z, 0.0, 1.0);
				bool flip = r_id > 0.5 && !shop;
				vec2 ruv = room_uv(hp, flip);
				float ri = floor(hash11(r_id * 57.0 + seed) * 8.999);
				if (stairs) { ri = 22.0; }
				else if (f_hall) { ri = r_id < 0.6 ? 23.0 : 8.0; }
				else if (f_office || (st > 3.5 && st < 4.5)) { ri = 9.0 + floor(hash11(r_id * 31.0) * 3.999); }
				if (shop) {
					ri = cat < 1.5 ? 13.0 : (cat < 2.5 ? 14.0 : (cat < 3.5 ? 15.0 : (cat < 4.5 ? 16.0 : (cat < 5.5 ? 17.0 : (cat < 6.5 ? 18.0 :
						(cat < 8.5 ? 19.0 : (cat < 9.5 ? 20.0 : (cat < 10.5 ? 21.0 : (cat < 11.5 ? (h1 < 0.5 ? 16.0 : 17.0) : 22.0)))))))));
				}
				float lod = log2(max(fw * 768.0 / rs.x, 1.0));
				room = textureLod(room_tex, vec3(ruv, ri), lod).rgb;
				if (ri < 22.5 && tb.y > tm + 1e-5) {            // Wände (Decke und Boden bleiben), mal ringsum, mal nur die Rückwand farbig
					float wk = hash11(r_id * 83.0 + 0.7);
					vec3 wcol = room_wall(hash11(r_id * 47.0 + seed * 3.0), shop, shop && ri > 17.5 && ri < 18.5);
					room *= tb.z <= tm + 1e-5 || wk > 0.30 || shop && ri > 17.5 && ri < 18.5 ? wcol : vec3(1.0, 0.99, 0.96);
				}
				// Einrichtung: steht frei im Raum und wird über ihre Tiefe entlang des Blickstrahls gesucht. Auf die Hülle projiziert läge
				// sie bei schrägem Blick langgezogen auf dem Fußboden. Ab 24 m sieht man den Unterschied nicht mehr.
				float vd = length(VERTEX);
				float far_f = smoothstep(17.0, 24.0, vd);
				vec4 fb = textureLod(room_fg, vec3(ruv, ri), lod);
				float fa = 1.0 - smoothstep(0.915, 0.96, fb.a);
				if (far_f < 1.0 && glass > 0.01) {
					vec3 dn = dirr * max(tm, 0.0);
					// dicht vor dem Schaufenster feiner, sonst werden Stuhlbeine und Lampenkabel zu Treppen
					float close = 1.0 - smoothstep(3.5, 10.0, vd);
					float steps = clamp(ceil(length(dn) * mix(26.0, 90.0, close)), 6.0, mix(14.0, 84.0, close));
					float dlod = max(lod - 1.0, 0.0);
					float na = 0.0;
					vec3 nc = vec3(0.0);
					for (int sj = 1; sj <= int(steps); sj++) {
						float si = float(sj);
						vec3 pr = o + dn * (si / steps);
						float fd = textureLod(room_dep, vec3(room_uv(pr, flip), ri), dlod).r / 0.9;
						if (fd > 1.03 || pr.z < fd || pr.z - fd > dn.z / steps + 0.10) {
							continue;
						}
						float k0 = (si - 1.0) / steps;
						float k1 = si / steps;
						for (int j = 0; j < 4; j++) {
							float km = (k0 + k1) * 0.5;
							vec3 pm = o + dn * km;
							float fm = textureLod(room_dep, vec3(room_uv(pm, flip), ri), dlod).r / 0.9;
							if (fm < 1.03 && pm.z >= fm) { k1 = km; } else { k0 = km; }
						}
						vec3 ph = o + dn * k1;
						vec2 uh = room_uv(ph, flip);
						vec4 fhit = textureLod(room_fg, vec3(uh, ri), lod);
						// Am Umriss mittelt der Filter Möbel und Rückwand. Es zählt die vordere Tiefe, sonst zerfallen Seitenflächen in Streifen,
						// und nur, wo sie nach den Filtergewichten knapp die Hälfte deckt, sonst franst der Rand aus
						uh += vec2(0.002 / 768.0, 0.002 / 512.0);
						vec4 fg4 = textureGather(room_dep, vec3(uh, ri), 0);
						float fe = min(min(fg4.x, fg4.y), min(fg4.z, fg4.w));
						vec4 near = step(fg4, vec4(fe + 0.10));
						vec2 tf = fract(uh * vec2(768.0, 512.0) - 0.5);
						float cov = mix(mix(near.w, near.z, tf.x), mix(near.x, near.y, tf.x), tf.y);
						// Lampenkabel (ein bis zwei Texel) haben keine Tiefe, alles andere gilt als gut einen halben Meter tief
						float beside = min(textureLod(room_dep, vec3(uh + vec2(0.0022, 0.0), ri), 0.0).r, textureLod(room_dep, vec3(uh - vec2(0.0022, 0.0), ri), 0.0).r);
						if (cov < 0.25 || ph.z - fe / 0.9 > (beside > fe + 0.05 ? 0.01 : 0.10)) {         // hinter dem Möbel vorbei
							continue;
						}
						na = smoothstep(0.25, 0.55, cov);               // weicher Rand, sonst zeichnen sich die Texel der Vorlage als Zacken ab
						nc = fhit.rgb;
						dz = mix(ph.z, dz, far_f);
						break;
					}
					fb.rgb = mix(na > 0.0 ? nc : fb.rgb, fb.rgb, far_f);
					fa = mix(na, fa, far_f);
				}
				room = mix(room, fb.rgb, fa);
				if (!shop) { room *= mix(vec3(1.03, 0.99, 0.94), vec3(0.95, 0.99, 1.04), hash11(r_id * 7.7)); }
			}

			vec3 room_day = room * mix(0.16, 0.030, sqrt(dz)) * (shop && !vacant ? 2.4 : 1.0) * day;
			// Leuchtdichten (linear): Wohnräume im Mittel etwa 0,08 bis 0,3, Lichter bis 0,55, Läden 0,3 bis 0,6. Hellere Fenster
			// bestimmen die Belichtungsautomatik und verdunkeln die ganze Straße.
			vec3 room_night = room * lamp * on * br * night * 2.0;
			float fres = 0.13 + 0.87 * pow(max(1.0 - clamp(rz, 0.0, 1.0), 0.0), 5.0);      // Doppelverglasung: vier Glasflächen
			float through = 0.86 * (1.0 - fres);
			vec3 behind = (room_day + room_night) * through;
			vec3 cl_e = cloth_c * fold * lamp * on * br * night * glow * through;
			cloth *= in_m;
			emis = mix(behind, behind * sheer + cl_e, cloth) * glass;
			glass_a = mix(vec3(0.008), cloth_c * fold * through * 0.50 * (1.0 - sheer * 0.7), cloth);
		}

		// Zusammensetzen
		vec3 wc = mix(glass_a, frame_c, frame);
		wc = mix(wc, trim_c * 0.9, stone_bar);
		if (shutter > 0.0) {
			float lam = fract(gq.y / 0.045);
			float sf = 1.0 - smoothstep(0.012, 0.03, fw);
			wc = mix(vec3(0.44, 0.43, 0.40), frame_c * 0.9, 0.3) * mix(0.90, lam < 0.16 ? 0.45 : 0.82 + 0.20 * lam, sf);
			float rail = clamp((abs(gq.x) - win.x + 0.05) / faa + 0.5, 0.0, 1.0);
			wc = mix(wc, frame_c * 0.85, max(rail, line(gq.y - win.y - (1.0 - shut_dn) * gs.y, 0.05, faa)));
			frame = 1.0;
		}
		if (garage) {
			// Garagentor: Blech mit Sicken, jede Garage in eigener Farbe
			float gi = hash21(vec2(col, floor(seed * 77.0)));
			vec3 gcol = gi < 0.18 ? vec3(0.06, 0.13, 0.07) : (gi < 0.34 ? vec3(0.06, 0.10, 0.20) : (gi < 0.48 ? vec3(0.22, 0.04, 0.03) :
				(gi < 0.62 ? vec3(0.15, 0.09, 0.05) : (gi < 0.72 ? vec3(0.42, 0.28, 0.07) : vec3(0.33, 0.33, 0.31)))));
			float rib = line((fract(gq.x * 5.0) - 0.5) * 0.2, 0.03, aa);
			wc = mix(gcol, vec3(0.12, 0.05, 0.02), smoothstep(0.55, 0.8, m2) * 0.4) * (1.0 - 0.35 * rib) * mix(1.0, 0.7, splash);
			frame = 1.0;
		}
		base = mix(base, mix(wc, rev_c, clamp(reveal_m / max(open_m, 0.001), 0.0, 1.0)), open_m);
		float rm = clamp(reveal_m / max(open_m, 0.001), 0.0, 1.0);
		vec3 gn = vec3(tilt, 1.0);
		// Profilkante der Rahmen: leichte Kippung an den Rändern
		vec3 fn = vec3(0.0, 0.0, 1.0);
		nv = normalize(mix(nv, mix(mix(gn, fn, frame), rev_n, rm), open_m));
		depth = mix(rec, hit, rm) * open_m;
		rough = mix(rough, mix(mix(0.21, 0.42, max(frame, stone_bar)), 0.85, rm), open_m);
		spec = mix(spec, mix(0.92, 0.4, max(frame, rm)), open_m);       // 0,92 -> 13 % bei senkrechtem Blick
		glass *= 1.0 - rm;
		pane = glass;
		// tiefer in der Laibung kommt weniger Himmelslicht an
		float deep = depth / 0.34;
		emis += emis_n * (1.0 - glass);
		ao = mix(ao, (n_hit > 0 ? ao : 1.0) * mix(1.0, 0.52, clamp(deep, 0.0, 1.0)), open_m);
		ao *= 1.0 - 0.30 * frame * in_m * (1.0 - smoothstep(0.0, 0.03, -d2));

		// Spiegelbild: Über der Dachkante gegenüber spiegelt Godot den Himmel. Darunter lieferte SDFGI fast schwarze Würfel und
		// deckte auch RADIANCE zu. Dort steht deshalb eine gerechnete Häuserzeile als eigenes Licht, und SPECULAR geht auf null.
		// Den Sonnenanteil ergänzt light(), wo Richtung und Stärke der Sonne bekannt sind.
		if (glass > 0.01) {
			vec3 R = reflect(rd, normalize(vec3(tilt, 1.0)));
			float rzz = max(R.z, 0.05);
			// aufgesetzte Fensterflächen zählen ab ihrer eigenen Unterkante, der Versatz steckt in der Geländehöhe
			float lift = c1.x < -49.0 ? -50.0 - c1.x : 0.0;
			vec2 op = vec2(p.x, p.y + lift) + R.xy * v_opp.x / rzz;
			float ofw = fw * (1.0 + v_opp.x / max(rzz * length(VERTEX), 1.0));      // Meter je Bildpunkt auf der Wand gegenüber
			vec2 lot = vec2(floor(op.x / 17.0), floor(seed * 41.0));
			float hb = hash21(lot);
			float hc = hash21(lot.yx + 3.7);
			float eave = v_opp.y + (hb - 0.5) * 1.8;
			float soft = 0.30 + ofw;
			float mk = 1.0 - smoothstep(eave + 2.6 - soft, eave + 2.6 + soft, op.y);
			if (mk > 0.0) {
				vec3 oc = mix(vec3(0.43, 0.37, 0.28), vec3(0.34, 0.34, 0.32), hc) * mix(0.82, 1.16, hash21(lot + 9.1));
				vec2 cell = op / vec2(2.8, 3.6);
				vec2 oq = fract(cell) - 0.5;
				// An jedem zweiten Haus wechseln breite und schmale Fenster ab, sonst wirkt das Spiegelbild wie ein Karomuster
				vec2 ow = abs(oq) - vec2(0.21 - 0.075 * step(0.5, hc) * mod(floor(cell.x), 2.0), 0.29);
				float pat = 1.0 - smoothstep(0.35, 1.1, ofw);      // Fensterreihen feiner als ein Bildpunkt: Mittelwert
				// Öffnung mit hellem Fensterkreuz, aus der Nähe erkennbar
				float bars = 1.0 - smoothstep(0.010, 0.030 + ofw * 0.3, min(abs(oq.x), abs(oq.y - 0.09)));
				float wm = mix(0.24, (1.0 - smoothstep(0.0, 0.03 + ofw * 0.3, max(ow.x, ow.y))) * (1.0 - 0.7 * bars), pat);
				float roofs = smoothstep(eave - soft, eave + soft, op.y);
				float above = smoothstep(-0.3, 0.3, op.y - max(ground, -3.0));
				wm *= (1.0 - roofs) * above;                         // unter dem Pflaster liegen auch nachts keine Fenster
				oc *= 1.0 - 0.75 * wm;
				oc = mix(oc, mix(vec3(0.17, 0.085, 0.060), vec3(0.10, 0.10, 0.105), step(0.7, hb)), roofs);
				oc = mix(vec3(0.15, 0.145, 0.14), oc, above);
				// Isolierglas wirft rund 13 % zurück, Sonnenschutzglas der Glasbauten etwa das Doppelte
				float r0 = st > 3.5 && st < 4.5 ? 0.24 : 0.13;
				// Hinter Schaufenstern soll die Auslage lesbar bleiben
				float k = mk * glass * (r0 + (1.0 - r0) * pow(max(1.0 - clamp(rz, 0.0, 1.0), 0.0), 5.0)) * (shop ? 0.67 : 1.0);
				// Ersatzwerte: klares Wetter um 13:30 und 23 Uhr, gemessen in car_sky.gd
				vec3 shade = street_shade.a > 0.5 ? street_shade.rgb : mix(vec3(0.164, 0.203, 0.262), vec3(0.028, 0.021, 0.014), night);
				vec3 seen = oc * shade;
				// Ruinen und Lagerhallen stehen abseits der Laternen: Gegenüber ist es nachts so dunkel wie an der eigenen Wand
				if (f_dark || (st > 4.5 && st < 5.5)) { seen *= 1.0 - 0.75 * night; }
				// Bei freiem Blick (Fluss, Gleise, Park) stehen gegenüber nur ferne Häuser, und in Ruinen täuschte das Spiegelbild Licht im Haus vor
				if (night > 0.02 && !f_dark) { seen += vec3(1.0, 0.48, 0.15) * ((v_opp.x > 74.0 ? 0.04 : 0.13) * night * wm * mix(lit_frac, step(1.0 - lit_frac, hash21(floor(cell) + hb * 57.0)), pat)); }
				emis += seen * k;
				l_o = oc * k;
				l_t.w = op.y;
				l_u.w = (height > 59.0 ? 17.0 : height) + 1.5;
				spec *= 1.0 - mk * step(0.4, pane);
			}
		}
	}

	// Fernbereich: ganze Fensterachse auf Mittelwerte zusammenziehen, damit nichts flimmert
	if (far > 0.0 && has_win) {
		glass *= mix(1.0, 0.6, far);
	}

	// ---- Nachts angestrahlte Bauten (Zwinger, Kirchen, Schloss) ----------------------------------------------
	if (era > 15.5 && f_clean && !f_dark) {
		float flood = step(c1.z, 500.0) * night * smoothstep(0.02, 0.12, lit_frac) * mix(1.0, 0.55, smoothstep(0.05, 0.9, clamp(p.y / max(height, 1.0), 0.0, 1.0)));
		emis += base * vec3(1.0, 0.76, 0.46) * 0.036 * flood * (1.0 - glass);
	}

	// ---- Ausgabe ----------------------------------------------------------------------------------------------
	float wet = wetness * (1.0 - glass) * mix(0.35, 0.85, smoothstep(1.2, 0.0, hg));
	ALBEDO = clamp(base * (1.0 - 0.32 * wet), 0.0, 0.8);
	// Zwei getrennte Bereiche: Scheiben ganz glatt, alles andere über 0,2. Dazwischen verfolgt SDFGI einen eigenen Spiegelstrahl, der
	// Wände schon aus einigem Abstand trifft und den Himmel im Glas durch fast schwarze Sonden ersetzt.
	ROUGHNESS = pane > 0.4 ? 0.0 : clamp(mix(rough, 0.32, wet * 0.6), 0.21, 1.0);
	SPECULAR = spec;
	METALLIC = 0.0;
	EMISSION = emis;
	AO = ao;
	AO_LIGHT_AFFECT = 0.25;
	NORMAL = normalize(T * nv.x + U * nv.y + N * nv.z);

	l_s.z = spec;
	l_n = N;
	l_q = vec4(depth > 0.02 ? mix(q, gq, depth / max(rec, 0.01)) : q, depth, open_m);
	l_w = vec4(win.xyz, has_win ? win.w : -1.0);
	l_s.w = 0.0;
	if (n_hit > 0) {
		// Schatten kommt vom Rand der Nische, nicht vom Fenster darin
		l_q = vec4(q, max(n_dep, 0.021), 1.0);
		l_w = nw;
		l_s.w = arcade ? pitch : 0.0;
	}
	l_s.xy = vec2(n_hit == 0 && has_win && !shop && !garage ? 0.13 : 0.0, framed && has_win && !shop && row > 0.5 ? 0.15 : 0.0) * (1.0 - far);
}

float pow5(float x) {
	float x2 = x * x;
	return x2 * x2 * x;
}

void light() {
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	if (LIGHT_IS_DIRECTIONAL) {
		// Rückstrahlung vom besonnten Pflaster: hellt Schattenseiten und Unterseiten warm auf
		float up = dot(NORMAL, l_u.xyz);
		DIFFUSE_LIGHT += LIGHT_COLOR * vec3(1.0, 0.95, 0.86) * (0.10 * (0.5 - 0.5 * up) * max(dot(LIGHT, l_u.xyz), 0.0) / PI);
		// Häuserzeile im Spiegelbild: Liegt diese Wand im Schatten, steht die gegenüber in der Sonne, unten verdeckt vom eigenen Haus
		float opp = -dot(LIGHT, l_n);
		if (l_o.g > 0.0 && opp > 0.02) {
			float shade_y = l_u.w - v_opp.x * dot(LIGHT, l_u.xyz) / opp;
			SPECULAR_LIGHT += LIGHT_COLOR * l_o * (opp * smoothstep(shade_y - 0.5, shade_y + 0.5, l_t.w) / PI);
		}
		// Steht diese Wand in der Sonne, hellt sie zusammen mit dem Pflaster die verschattete Zeile gegenüber auf
		SPECULAR_LIGHT += LIGHT_COLOR * l_o * (0.4 * step(opp, 0.0) * (0.25 * max(dot(LIGHT, l_u.xyz), 0.0) - 0.30 * opp) / PI);
	}
	if (nl * ATTENUATION > 1e-5) {                      // im Schatten und außerhalb der Lampenreichweite ist nichts zu rechnen
		float sh = 1.0;
		if (LIGHT_IS_DIRECTIONAL && l_w.w > -0.5) {
			vec3 l = vec3(dot(LIGHT, l_t.xyz), dot(LIGHT, l_u.xyz), dot(LIGHT, l_n));
			float lz = max(l.z, 0.06);
			if (l_q.w > 0.5) {
				// in der Öffnung: Trifft der Sonnenstrahl auf dem Weg nach draußen die Laibung?
				vec2 at = l_q.xy + l.xy * (l_q.z / lz);
				if (l_s.w > 0.0) { at.x = (fract(at.x / l_s.w + 0.5) - 0.5) * l_s.w; }
				float e = opening(at, l_w);
				sh = 1.0 - smoothstep(-0.012, 0.012, e);
			} else if (l_s.x + l_s.y > 0.0) {
				// auf der Wand: Schlagschatten von Fensterbank und Verdachung
				vec2 t = (vec2(l_w.y - 0.06, l_w.z + 0.30) - l_q.y) * lz / max(l.y, 0.02);
				vec2 hx = abs(l_q.x + l.x / lz * t) - (l_w.x + 0.15);
				vec2 thrown = (1.0 - smoothstep(l_s.xy - 0.012, l_s.xy + 0.012, t)) * (1.0 - smoothstep(vec2(-0.012), vec2(0.012), hx)) * step(1e-5, t) * step(1e-5, l_s.xy);
				sh = (1.0 - thrown.x) * (1.0 - thrown.y);
			}
		}
		float att = ATTENUATION * sh;
		// Diffus nach Burley, Glanz nach GGX (wie im Standardmaterial)
		vec3 H = normalize(LIGHT + VIEW);
		float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0) + 1e-4;
		float lh = clamp(dot(LIGHT, H), 0.0, 1.0);
		float nh = clamp(dot(NORMAL, H), 0.0, 1.0);
		float f90 = 2.0 * lh * lh * ROUGHNESS - 0.5;
		float fd = (1.0 + f90 * pow5(1.0 - nv)) * (1.0 + f90 * pow5(1.0 - nl));
		DIFFUSE_LIGHT += LIGHT_COLOR * (att * nl * fd / PI);
		float a = max(ROUGHNESS, 0.045);                  // sonst bliebe vom Sonnenglanz auf der Scheibe nichts übrig
		a *= a;
		float k = nh * a;
		k = a / max(1.0 - nh * nh + k * k, 1e-6);
		float D = k * k / PI;
		float G = 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 1e-4);
		float f0 = 0.16 * l_s.z * l_s.z;
		float F = f0 + (1.0 - f0) * pow5(1.0 - lh);
		SPECULAR_LIGHT += LIGHT_COLOR * (min(D * G * F, 64.0) * nl * att * SPECULAR_AMOUNT);
	}
}
