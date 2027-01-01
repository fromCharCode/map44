shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Gelände: Höhe aus der Höhenkarte (Vertex-Shader), Material aus Bodenmasken + PBR-Texturarrays.
// Dasselbe Material zeichnet auch Bordstein, Rinne und den angehobenen Gehwegstreifen (roads.gd _curbs): dort steht die
// fertige Höhe im Netz, und UV läuft entlang der Straße (u) und quer dazu (v, 0 = Bordsteinkante, + = Gehweg).
//   COLOR.r = Schürze gegen Risse zwischen Detailstufen, COLOR.g = 1: eigenes Netz mit absoluter Höhe,
//   COLOR.b = Bauteil: 0 Gehwegstreifen, 0.25 Asphaltflicken (UV = Lage, UV2 = Größe in m, COLOR.a = Ton), 0.5 Rinne,
//   1 Bordstein
//
// Schichten (scripts/terrain.gd LAYERS): 0 Asphalt fein, 1 Asphalt grob, 2 Granitplatten, 3 Großpflaster,
//   4 Segmentbogenpflaster, 5 Schotter, 6 Rasen, 7 Wiese, 8 Waldboden, 9 Ufer/Erde, 10 Betonplatten, 11 Quadermauer,
//   12 Mosaikpflaster, 13 Schäden (R Risse, G Fugenverguss, B Flecken), 14 Bordsteingranit

global uniform float wetness;

uniform sampler2D heightmap : filter_linear, repeat_disable;
uniform sampler2D splat0 : filter_linear_mipmap_anisotropic, repeat_disable;   // R Straße, G Gehweg, B Platz, A Gleisbett
uniform sampler2D splat1 : filter_linear_mipmap_anisotropic, repeat_disable;   // R Wiese, G Wald, B Parkplatz, A Wasser
uniform sampler2D splat2 : filter_linear_mipmap_anisotropic, repeat_disable;   // R Flicken, G Randschmutz, B Gehwegart
// R Pflaster/unbefestigt; G auf Fahrbahnen die Richtung (terrain.gd), sonst der Belag der Wege als 128 + 4 * Kennzahl
// (tools/wegebelag.py): 1 wassergebunden, 2 Kies, 3 Erde, 4 Asphalt, 5 Kleinpflaster, 6 Platten, 7 Rasen,
// 8 wassergebundene Hoffläche, 9 Kopfstein, 10 Beton, 11 heller Asphalt, 12 Beet
uniform sampler2D surf_tex : filter_linear_mipmap, repeat_disable;
// Anteile der Grundflächen je 4 m (tools/fernkarte.py): R Rasen, G Waldboden, B Pflaster und Splitt, A eingeteilt
uniform sampler2D fern_tex : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_transparent;
uniform bool has_fern = false;
uniform sampler2D ortho : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;      // R Rauheit, G Höhe
uniform sampler2D rock_col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_nor : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_rgh : filter_linear_mipmap, repeat_enable;
uniform float world_size = 2000.0;
uniform vec2 tile_center = vec2(0.0);
uniform float tile_m[16];
uniform int detail = 2;            // Grafikstufe: 2 = Parallaxe und Tropfenringe
// Tunnelband (scripts/tunnels.gd mask_image): R = Fahrbahnhöhe, G = 1 im Band
uniform sampler2D tunnel_tex : filter_linear, repeat_disable;
uniform bool has_tunnel = false;
// Öffnungen kurzer Brücken (short_decks.gd): Mitte und Achse; halbe Länge, halbe Breite, Straßenhöhe in der Mitte, Steigung
uniform int pit_n = 0;
uniform vec4 pit_at[16];
uniform vec4 pit_size[16];
uniform float pit_skew[16];        // Versatz der Widerlager je Meter quer

varying vec3 wpos;
varying vec3 w_n;
varying vec3 w_t;
varying flat float own;            // 1 = eigenes Netz (Bordstein, Rinne, Gehwegstreifen)
varying float part;
varying flat float tone;
varying flat vec2 psize;
varying flat float deck;           // 1 = Fahrbahn und Gehweg auf einer kurzen Brücke
varying float pit;                 // 1 = Bachbett unter einer kurzen Brücke

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	own = COLOR.g * step(COLOR.r, 0.5);    // R und G zugleich: eigene Höhe mit gewöhnlichem Belag (kurze Brücken, short_decks.gd)
	deck = COLOR.g * step(0.5, COLOR.r);
	pit = 0.0;
	part = COLOR.b;
	tone = COLOR.a;
	psize = UV2;
	if (COLOR.g > 0.5) {
		wpos = wp;
		w_n = NORMAL;
		w_t = vec3(cos(UV2.x), 0.0, sin(UV2.x));
		// Rinne liegt nur 1 cm über dem Gelände: entlang des Sehstrahls zum Auge rücken (Bildlage unverändert)
		vec3 to = CAMERA_POSITION_WORLD - wp;
		float bias = COLOR.b > 0.1 && COLOR.b < 0.4 ? 3.0 : 1.0;
		VERTEX += to * clamp(0.0012 + 0.004 / max(length(to), 1.0), 0.0, 0.006) * bias;
	} else {
		vec2 huv = (wp.xz - tile_center + world_size * 0.5) / world_size;
		float px = 1.0 / world_size;
		float h = textureLod(heightmap, huv, 0.0).r;
		float hl = textureLod(heightmap, huv - vec2(px, 0.0), 0.0).r;
		float hr = textureLod(heightmap, huv + vec2(px, 0.0), 0.0).r;
		float hu = textureLod(heightmap, huv - vec2(0.0, px), 0.0).r;
		float hd = textureLod(heightmap, huv + vec2(0.0, px), 0.0).r;
		float wmask = textureLod(splat1, huv, 0.0).a;
		VERTEX.y = h - wmask * 2.4 - COLOR.r * 4.0 - COLOR.b;      // B = Senkung des gröberen Rasters (terrain.gd SENKUNG)
		// Unter der Autobahndecke (scripts/autobahn.gd, Kennzahl 196 im Belagsbild) liegt das Gelände tiefer, sonst flimmern beide.
		// In der Ferne ist das Raster gröber, dort braucht es mehr Abstand
		float decke = texelFetch(surf_tex, clamp(ivec2(huv * vec2(textureSize(surf_tex, 0))), ivec2(0), textureSize(surf_tex, 0) - 1), 0).g * 255.0;
		if (abs(decke - 196.0) < 1.5) {
			VERTEX.y -= clamp(0.12 + 0.0025 * distance(CAMERA_POSITION_WORLD.xz, wp.xz), 0.12, 1.2);
		}
		w_n = normalize(vec3(hl - hr, 2.0, hu - hd));
		w_t = vec3(1.0, 0.0, 0.0);
		wpos = vec3(wp.x, h, wp.z);
		for (int i = 0; i < pit_n; i++) {
			vec2 d = wp.xz - pit_at[i].xy;
			vec2 q = vec2(dot(d, pit_at[i].zw), dot(d, vec2(-pit_at[i].w, pit_at[i].z)));
			if (abs(q.x - q.y * pit_skew[i]) < pit_size[i].x + 0.5 && abs(q.y) < pit_size[i].y) {
				pit = max(pit, smoothstep(0.25, 0.6, pit_size[i].z + q.x * pit_size[i].w - h));
			}
		}
	}
	NORMAL = w_n;
}

struct Layer {
	vec3 a;      // Albedo
	vec2 n;      // Normale x/y im Kartensystem (y nach oben im Bild)
	float r;     // Rauheit
	float h;     // Höhe 0..1
};

const mat2 ROT = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8));

float lum(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

float hash1(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Trockener Stein und Asphalt glänzen kaum. Die Vorlagen liegen bei einer Rauheit von 0,5 bis 0,8, damit standen Fahrbahnen bei tiefer
// Sonne fast weiß da. Je Schicht (Reihenfolge wie LAYERS in terrain.gd) der Anteil, um den die Rauheit an 1 heranrückt; heraus kommt
// überall 0,84 bis 0,90. Den Glanz bei Regen macht die Nässe
const float MATT[15] = { 0.70, 0.68, 0.45, 0.67, 0.67, 0.0, 0.0, 0.0, 0.0, 0.0, 0.60, 0.0, 0.65, 0.0, 0.35 };
// Steine der Fahrbahn: Im Luftbild vom März 2026 ist besonntes Straßenpflaster so hell wie der Asphalt daneben (37 Orte in der ganzen
// Stadt, Verhältnis 1,01, mittlere Hälfte 0,92 bis 1,20). Die Vorlage zeigt frisch gereinigte Steine, ohne Faktor war das Verhältnis 2.
// Gehwege und Plätze sind anders gealtert, siehe darunter
const float FAHRBAHNSTEIN = 0.53;
// Betonplatten waren auf Gehwegen und Plätzen zu hell. Dasselbe Luftbild, besonnte Stellen gegen Asphalt im Umkreis von 15 m: Gehweg aus Betonstein
// 1,57 (16 Orte), befestigte Fußwege und Plätze aus Betonstein 1,1 bis 1,25 (17 Orte). Granitplatten und Mosaik der Gehwege (1,94 an 5 Orten) sowie Segment-
// und Großpflaster der Plätze und Wege (1,4 bis 1,55 an 15 Orten) trafen den Ton schon
const float GEHWEGBETON = 0.75;
const float PLATTENWEG = 0.55;
const float PLATZGRANIT = 0.68;      // geschätzt nach dem Postplatz, für Plattenflächen fehlen Messorte

// Ableitungen werden einmal in fragment() gebildet: die Schichten werden in Verzweigungen gelesen
Layer lay_uv(int i, vec2 uv, vec2 dx, vec2 dy) {
	Layer L;
	vec3 c = vec3(uv, float(i));
	L.a = textureGrad(albedo_arr, c, dx, dy).rgb;
	L.n = textureGrad(normal_arr, c, dx, dy).xy * 2.0 - 1.0;
	vec2 rh = textureGrad(rh_arr, c, dx, dy).rg;
	L.r = mix(rh.x, 1.0, MATT[i]);
	L.h = rh.y;
	return L;
}

Layer lay(int i, vec2 p, vec2 dx, vec2 dy) {
	float t = 1.0 / tile_m[i];
	return lay_uv(i, p * t, dx * t, dy * t);
}

// Ungerichtete Beläge (Asphalt, Gras, Schotter): die halbe Fläche liest die Textur gedreht und versetzt, k wählt.
// Der Übergang folgt der Höhe der Körner statt weich zu überblenden, so bleibt die Struktur überall gleich scharf.
Layer lay_r(int i, vec2 p, vec2 dx, vec2 dy, float k) {
	float t = 1.0 / tile_m[i];
	if (k < 0.02) { return lay_uv(i, p * t, dx * t, dy * t); }
	vec2 q = ROT * p + vec2(3.7, 1.3);
	Layer B = lay_uv(i, q * t, ROT * dx * t, ROT * dy * t);
	B.n = transpose(ROT) * (B.n * vec2(1.0, -1.0)) * vec2(1.0, -1.0);
	if (k > 0.98) { return B; }
	Layer A = lay_uv(i, p * t, dx * t, dy * t);
	float f = clamp((k - 0.5) * 3.0 + (B.h - A.h) * 0.8 + 0.5, 0.0, 1.0);
	A.a = mix(A.a, B.a, f);
	A.n = mix(A.n, B.n, f);
	A.r = mix(A.r, B.r, f);
	A.h = mix(A.h, B.h, f);
	return A;
}

// Parallaxe: Schnittpunkt des Sichtstrahls mit der Steinoberfläche (nur nah, nur auf „Hoch“)
vec2 parallax(int i, vec2 p, vec2 dx, vec2 dy, vec2 dir, float depth) {
	float t = 1.0 / tile_m[i];
	const int N = 7;
	vec2 st = dir * depth / float(N);
	vec2 q = p;
	float lvl = 1.0;
	float prev_d = 0.0;
	for (int s = 0; s < N; s++) {
		float h = textureGrad(rh_arr, vec3(q * t, float(i)), dx * t, dy * t).g;
		float d = h - lvl;
		if (d >= 0.0) {
			q += st * (d / max(d + prev_d, 1e-3));
			break;
		}
		prev_d = -d;
		q -= st;
		lvl -= 1.0 / float(N);
	}
	return q;
}

// Normale aus einer gedrehten Kachel (u-Achse U, v-Achse W, beide x/z) ins Weltsystem (x Ost, y Nord)
vec2 to_world(vec2 n, vec2 U, vec2 W) {
	return vec2(U.x * n.x - W.x * n.y, W.y * n.y - U.y * n.x);
}

// Gepflasterter Straßenbelag: Reihen quer zur Fahrtrichtung (Richtung aus surf_tex, 32 Stufen auf 180°)
Layer paved(int i, vec2 p, vec2 dx, vec2 dy, float ang, float sc, bool pom, vec2 vdir, float depth) {
	vec2 W = vec2(cos(ang), sin(ang));             // Fahrtrichtung
	vec2 U = vec2(W.y, -W.x);                      // quer dazu laufen die Reihen
	vec2 q = vec2(dot(p, U), dot(p, W)) * sc;
	vec2 qx = vec2(dot(dx, U), dot(dx, W)) * sc;
	vec2 qy = vec2(dot(dy, U), dot(dy, W)) * sc;
	if (pom) { q = parallax(i, q, qx, qy, vec2(dot(vdir, U), dot(vdir, W)), depth * sc); }
	Layer L = lay(i, q, qx, qy);
	L.n = to_world(L.n, U, W);
	return L;
}

Layer over(Layer a, Layer b, float w) {
	a.a = mix(a.a, b.a, w);
	a.n = mix(a.n, b.n, w);
	a.r = mix(a.r, b.r, w);
	a.h = mix(a.h, b.h, w);
	return a;
}

// Belag eines Weges nach seiner Kennzahl (siehe surf_tex)
Layer path_layer(int c, vec2 p, vec2 dx, vec2 dy, float k, float n4, float n21, bool pom, vec2 vdir, float pf) {
	Layer L;
	if (c == 1 || c == 2 || c == 8) {
		// Wassergebunden: verdichteter, feiner Splitt in warmem Ton; begangene Bahnen glatter und heller, lose Körner am Rand
		float sc = c == 2 ? 1.3 : 2.6;
		L = lay_r(5, p * sc, dx * sc, dy * sc, k);
		float g = lum(L.a);
		float worn = smoothstep(0.35, 0.7, n21 * 0.6 + n4 * 0.4);
		vec3 col = c == 2 ? vec3(0.300, 0.262, 0.215) : vec3(0.330, 0.245, 0.172);
		// Zwingerhof: rötlicher Splitt, derselbe Ton wie im Hofmodell (landmarks.gd, „Splitt“), das knapp darüber liegt
		if (c == 8) { col = vec3(0.265, 0.158, 0.112); }
		L.a = col * mix(clamp(0.35 + g * 3.1, 0.45, 1.5), 1.0, 0.25 + 0.35 * worn) * mix(0.84, 1.10, n4) * mix(0.90, 1.06, n21);
		L.n *= mix(0.75, 0.35, worn);
		L.r = 0.94;
		L.h = mix(L.h, 0.5, 0.5);
		return L;
	}
	if (c == 3) {
		L = lay_r(9, p, dx, dy, k);
		L.a *= vec3(1.05, 0.96, 0.84) * mix(0.8, 1.2, n21);
		return L;
	}
	if (c == 4 || c == 11) {
		L = lay_r(c == 11 ? 1 : 0, p, dx, dy, k);
		L.a *= mix(0.94, 1.08, n21) * mix(0.96, 1.04, n4);
		// Hauptallee: heller, beigegrauer Splitt in der Deckschicht
		if (c == 11) { L.a = mix(vec3(lum(L.a)), L.a, 0.4) * vec3(2.35, 2.22, 1.98); }
		return L;
	}
	if (c == 5 || c == 9) {
		int i = c == 5 ? 4 : 3;
		vec2 q = p;
		if (pom) { q = parallax(i, p, dx, dy, vdir, (i == 3 ? 0.030 : 0.017) * pf); }
		L = lay(i, q, dx, dy);
		L.a *= mix(0.66, 0.94, n21) * mix(0.92, 1.06, n4);
		if (i == 3) { L.a *= mix(0.58, 1.0, smoothstep(0.10, 0.55, L.h)); }
		return L;
	}
	L = lay(10, p, dx, dy);
	L.a *= mix(0.70, 0.95, n21) * mix(0.92, 1.05, n4) * PLATTENWEG;
	// roter Betonstein, Verhältnis zum grauen Belag daneben aus dem Luftbild geschätzt
	if (c == 13) { L.a *= vec3(1.25, 0.70, 0.62); }
	return L;
}

// Bikubisch (B-Spline) aus vier bilinearen Abtastungen: aus der 1-m-Maske wird eine stetig gekrümmte Kante ohne Treppen
vec4 cubic(sampler2D t, vec2 uv) {
	vec2 sz = vec2(textureSize(t, 0));
	vec2 p = uv * sz - 0.5;
	vec2 f = fract(p);
	p -= f;
	vec2 f2 = f * f;
	vec2 f3 = f2 * f;
	vec2 w0 = (1.0 - f) * (1.0 - f) * (1.0 - f) / 6.0;
	vec2 w1 = (4.0 - 6.0 * f2 + 3.0 * f3) / 6.0;
	vec2 w3 = f3 / 6.0;
	vec2 w2 = 1.0 - w0 - w1 - w3;
	vec2 g0 = w0 + w1;
	vec2 g1 = w2 + w3;
	vec2 h0 = (p - 0.5 + w1 / g0) / sz;
	vec2 h1 = (p + 1.5 + w3 / g1) / sz;
	return g0.y * (g0.x * textureLod(t, h0, 0.0) + g1.x * textureLod(t, vec2(h1.x, h0.y), 0.0))
		+ g1.y * (g0.x * textureLod(t, vec2(h0.x, h1.y), 0.0) + g1.x * textureLod(t, h1, 0.0));
}

// Tropfenringe in Pfützen: je Rasterzelle ein Ring, der sich ausbreitet und verblasst
vec2 ripples(vec2 p, float t) {
	vec2 g = vec2(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 q = p * (k == 0 ? 3.1 : 4.7) + float(k) * 17.3;
		vec2 c = floor(q);
		float r0 = hash1(c + float(k) * 7.0);
		float ph = t * (1.1 + 0.5 * r0) + r0 * 7.0;
		vec2 ctr = 0.3 + 0.4 * vec2(hash1(c + floor(ph)), hash1(c.yx + floor(ph) + 3.0));
		vec2 d = fract(q) - ctr;
		float l = length(d);
		float a = fract(ph);
		float w = l - a * 0.42;
		g += d / max(l, 0.01) * sin(w * 62.0) * exp(-w * w * 320.0) * (1.0 - a) * step(l, 0.5);
	}
	return g;
}

void fragment() {
	vec2 wuv = wpos.xz;
	vec2 huv = (wpos.xz - tile_center + world_size * 0.5) / world_size;
	//@TUNNEL_CUT
	vec2 dx = dFdx(wuv);
	vec2 dy = dFdy(wuv);
	vec3 wdx = dFdx(wpos);
	vec3 wdy = dFdy(wpos);
	vec2 sdx = dFdx(UV);
	vec2 sdy = dFdy(UV);
	float dist = -VERTEX.z;
	float px_m = max(length(dx), length(dy));             // Meter je Bildpunkt (längere Achse)
	bool strip = own > 0.5;
	bool is_patch = strip && part > 0.1 && part < 0.4;
	bool is_gutter = strip && part > 0.4 && part < 0.75;
	bool is_curb = strip && part >= 0.75;

	float n90 = texture(noise_tex, wuv * 0.011).r;        // Rauschen mit 90 m, 21 m und 4 m Kachel
	float n21 = texture(noise_tex, wuv * 0.047 + 0.3).r;
	float n4 = texture(noise_tex, wuv * 0.23 + 0.71).r;
	float k = smoothstep(0.44, 0.56, n21);

	vec4 s0 = dist < 90.0 ? cubic(splat0, huv) : texture(splat0, huv);
	vec4 s1 = dist < 60.0 ? cubic(splat1, huv) : texture(splat1, huv);
	vec4 s2 = texture(splat2, huv);
	vec3 oc = texture(ortho, huv).rgb;

	// Kanten: Schwelle bei 50 %, Übergang so breit wie ein Bildpunkt. Grünflächen fransen leicht aus.
	vec4 aa0 = max(fwidth(s0) * 0.75, vec4(0.012));
	vec4 m0 = clamp((s0 - 0.5) / aa0 * 0.5 + 0.5, 0.0, 1.0);
	m0 *= 1.0 - pit;                                      // die Maske beschreibt das Deck, nicht das Bachbett darunter
	float fr = (n4 - 0.5) * 0.22 + (texture(noise_tex, wuv * 1.7).r - 0.5) * 0.2;
	// Belag der Wege und Flächen: von den vier Nachbarpixeln gewinnt der mit dem größten Gewicht, das gibt glatte Grenzen
	int pc = 0;
	float lawn = 0.0;
	float bed = 0.0;
	if ((!strip || (!is_gutter && !is_curb && !is_patch)) && dist < 700.0) {
		vec4 c4 = textureGather(surf_tex, huv, 1) * 255.0;
		c4 = floor((c4 - 126.0) * 0.25) * step(vec4(127.0), c4) * step(c4, vec4(180.0));
		if (c4.x + c4.y + c4.z + c4.w > 0.5) {
			vec2 f = fract(huv * vec2(textureSize(surf_tex, 0)) - 0.5);
			vec4 w4 = vec4((1.0 - f.x) * f.y, f.x * f.y, f.x * (1.0 - f.y), (1.0 - f.x) * (1.0 - f.y));
			float best = 0.0;
			for (int i = 0; i < 4; i++) {
				float w = dot(w4, 1.0 - min(abs(c4 - vec4(c4[i])), vec4(1.0)));
				if (w > best) { best = w; pc = int(c4[i] + 0.5); }
			}
			lawn = dot(w4, 1.0 - min(abs(c4 - vec4(7.0)), vec4(1.0)));
			bed = dot(w4, 1.0 - min(abs(c4 - vec4(12.0)), vec4(1.0)));
		}
	}
	// gepflegte Anlagen: Rasenkante gestochen statt ausgefranst
	if (pc > 0 && pc != 3) { fr *= 0.12; }
	vec4 aa1 = max(fwidth(s1) * 0.75, vec4(0.05));
	vec4 m1 = clamp((s1 - 0.5 + fr) / aa1 * 0.5 + 0.5, 0.0, 1.0);
	// Wiese und Wald reichen bis an den Weg. Ihre Masken sind in 1-m-Stufen gerastert, die Wegkante läuft glatt: Dazwischen schien
	// der Grundboden als Reihe heller Zacken durch. Dicht am Weg genügt darum schon ein kleiner Anteil
	float am_weg = strip ? 0.0 : smoothstep(0.01, 0.08, max(s0.g, s0.b)) * (1.0 - smoothstep(0.02, 0.2, s0.r + s0.a));
	m1.rg = max(m1.rg, smoothstep(vec2(0.03), vec2(0.12), s1.rg) * am_weg);
	m1.r = max(m1.r, clamp((lawn - 0.5) / max(fwidth(lawn) * 1.5, 0.05) + 0.5, 0.0, 1.0));
	m1.g = max(m1.g, clamp((bed - 0.5 + fr) / max(fwidth(bed) * 1.5, 0.05) + 0.5, 0.0, 1.0));
	// Klasse der Grundfläche (tools/grundflaechen.py): 1 Rasen, 2 Pflaster, 3 Asphalt, 4 Splitt, 5 Waldboden, 7 dunkler Hofasphalt. Sie ersetzt dort die
	// Wiesenmaske, die in Gärten und Höfen aus einzelnen Punkten besteht. Ohne Klasse entscheiden Maske und Luftbild
	float splitt = 0.0;
	float platz = 0.0;
	float hof = 0.0;                                        // Hofasphalt (tools/wertstoff/belag.py), im Ton der Fahrbahn
	float kl = 0.0;                                         // 1 = eingeteilt
	// Zur Ferne lösen die gemittelten Anteile die Kennzahlen ab. Weich über 240 m, damit kein Ring entsteht
	float weit = strip ? 0.0 : smoothstep(450.0, 690.0, dist);
	float wald_karte = m1.g;
	float rasen_karte = m1.r;
	if (!strip && dist < 700.0) {
		vec4 g4 = floor(textureGather(surf_tex, huv, 0) * 63.75 + 0.5);
		g4 *= step(g4, vec4(7.0));
		vec4 da = step(vec4(0.5), g4);
		if (da.x + da.y + da.z + da.w > 0.5) {
			vec2 f = fract(huv * vec2(textureSize(surf_tex, 0)) - 0.5);
			vec4 w4 = vec4((1.0 - f.x) * f.y, f.x * f.y, f.x * (1.0 - f.y), (1.0 - f.x) * (1.0 - f.y));
			float wd = max(dot(w4, da), 0.001);
			vec3 w = vec3(dot(w4, 1.0 - min(abs(g4 - 1.0), vec4(1.0))), dot(w4, 1.0 - min(abs(g4 - 2.0), vec4(1.0))), dot(w4, 1.0 - min(abs(g4 - 4.0), vec4(1.0)))) / wd;
			float saum = dot(w4, 1.0 - min(abs(g4 - 6.0), vec4(1.0))) / wd;      // gemähter Seitenraum der Autobahn (autobahn.gd): Rasen auch unter Bäumen
			w.x += saum;
			vec2 breit = vec2(0.22, 0.05) + px_m;               // Rasen franst aus, Pflaster hat eine Kante
			float rasen = clamp((w.x - 0.5 + fr) / breit.x + 0.5, 0.0, 1.0);
			platz = clamp((w.y - 0.5) / breit.y + 0.5, 0.0, 1.0);
			splitt = w.z;
			hof = clamp((dot(w4, 1.0 - min(abs(g4 - 7.0), vec4(1.0))) / wd - 0.5) / breit.y + 0.5, 0.0, 1.0);
			kl = clamp((wd - 0.5) * 8.0 + 0.5, 0.0, 1.0) * (has_fern ? 1.0 : 1.0 - weit);      // ohne Fernkarte läuft die Klasse aus
			platz *= kl;
			m1.r = mix(m1.r, rasen, kl);
			float wald = dot(w4, 1.0 - min(abs(g4 - 5.0), vec4(1.0))) / wd;
			m1.g *= 1.0 - kl * clamp((saum - 0.5 + fr) / 0.4 + 0.5, 0.0, 1.0);
			m1.g = max(m1.g, clamp((wald - 0.5 + fr) / breit.x + 0.5, 0.0, 1.0) * kl);
		}
	}
	if (has_fern && weit > 0.0) {
		// Der Wald liegt über dem Rasen, der Rasen über dem Pflaster: Jeder Anteil bezieht sich auf das, was die Schicht darüber frei lässt
		vec4 fa = textureGrad(fern_tex, huv, dx / world_size, dy / world_size);
		float frei = max(1.0 - fa.g, 0.02);
		m1.g = mix(m1.g, max(wald_karte, fa.g), weit);
		m1.r = mix(m1.r, min(rasen_karte * (1.0 - fa.a) + fa.r / frei, 1.0), weit);
		platz = mix(platz, min(fa.b / max(frei - fa.r, 0.02), 1.0), weit);
		splitt *= 1.0 - weit;
		kl = mix(kl, fa.a, weit);
	}
	// Trampelpfad: kein Rand, das Gras wächst herein
	if (pc == 3 && !strip) { m0.g = smoothstep(0.25, 0.75, s0.g + fr * 1.6); }
	if (pc == 7 || pc == 12) { pc = 0; }
	// Steigung der Masken je Bildpunkt für die Einfassung weiter unten (Ableitungen gehören nicht in Verzweigungen)
	float hard_s = max(s0.g, s0.b);
	vec2 dhard = vec2(dFdx(hard_s), dFdy(hard_s));
	vec2 dlawn = vec2(dFdx(s1.r), dFdy(s1.r));
	// Straße ohne Bordstein (Landstraße, Zufahrt): Bankett statt Messerkante
	if (strip) {
		m0.r = 0.0;
		// Gleise im Pflaster laufen über den Streifen, am Bord selbst bleibt der Gehweg (dort ragt die Gleismaske der Fahrbahn herein)
		m0.a *= is_gutter || is_curb || max(s0.g, s0.b) < 0.45 ? 0.0 : smoothstep(0.28, 0.40, UV.y);
		float have = max(max(s0.g, s0.b), max(s1.r, s1.g));
		m0.g = max(m0.g, 1.0 - smoothstep(0.25, 0.5, have));
	}
	if (is_patch) { m0 = vec4(1.0, 0.0, 0.0, 0.0); }

	// Wirksames Gewicht von oben nach unten: verdeckte Schichten werden nicht gelesen
	bool paved_track = m0.a > 0.003 && max(max(s0.r, s0.b), s0.g) > 0.5;
	float cov = 1.0 - m0.a;
	float e_road = m0.r * cov;   cov *= 1.0 - m0.r;
	float e_walk = m0.g * cov;   cov *= 1.0 - m0.g;
	float e_cob = m0.b * cov;    cov *= 1.0 - m0.b;
	float e_park = m1.b * cov;   cov *= 1.0 - m1.b;
	float e_forest = m1.g * cov; cov *= 1.0 - m1.g;
	float e_grass = m1.r * cov;  cov *= 1.0 - m1.r;
	float e_base = cov;
	if (is_gutter || is_curb) { e_road = 0.0; e_walk = 0.0; e_cob = 0.0; e_park = 0.0; e_forest = 0.0; e_grass = 0.0; e_base = 0.0; }
	const float EPS = 0.004;

	vec3 hn = normalize(w_n);
	float slope = strip ? 0.0 : 1.0 - hn.y;
	float veg = smoothstep(0.012, 0.075, oc.g - max(oc.r, oc.b));
	veg *= 1.0 - kl;                                      // eingeteilte Grundfläche: Der Rasen steht schon in m1.r
	vec3 V = normalize((INV_VIEW_MATRIX * vec4(-VERTEX, 0.0)).xyz);     // vom Boden zum Auge
	bool pom = detail >= 2 && dist < 14.0 && V.y > 0.08;
	float pom_f = pom ? 1.0 - smoothstep(9.0, 14.0, dist) : 0.0;
	vec2 vdir = V.xz / max(V.y, 0.25);

	// Helligkeitsflecken der Pflaster- und Plattenflächen: Wo die Fugen im Bildpunkt verschwinden, blieben sonst nur sie übrig
	float calm = 0.55 * smoothstep(6.0, 28.0, dist);
	float f21 = mix(n21, 0.5, calm);
	float f4 = mix(n4, 0.5, calm);

	Layer O = Layer(vec3(0.1), vec2(0.0), 0.85, 0.5);
	vec2 T2 = normalize(w_t.xz);                          // Laufrichtung (Bordsteinnetz) bzw. x-Achse
	vec2 N2 = vec2(T2.y, -T2.x);                          // links davon: zum Gehweg
	bool along = false;                                   // Normale liegt im Bordsteinsystem statt im Weltsystem

	// Grundboden: Rasen, wo das Luftbild grün ist, sonst Hof- und Gewerbefläche; Hang = Erde, steil = Mauer
	if (e_base > EPS && pc == 8) {
		O = path_layer(8, wuv, dx, dy, k, n4, n21, false, vdir, 0.0);
	} else if (e_base > EPS) {
		Layer L = lay_r(1, wuv, dx, dy, k);
		// zwischen Gleisen und daneben liegt Schotter, kein Asphalt
		float near_rail = max(smoothstep(0.03, 0.16, textureLod(splat0, huv, 3.6).a), pit);
		float yard = max(mix(smoothstep(0.42, 0.6, n21 * 0.6 + n4 * 0.4), splitt * 1.25, kl), near_rail * 1.25);
		if (yard > 0.02) {
			Layer G = lay_r(5, wuv, dx, dy, k);
			G.a *= mix(vec3(0.86), vec3(0.74, 0.69, 0.65) * mix(0.8, 1.15, n4), near_rail);
			L = over(L, G, min(yard * 0.8, 1.0));
		}
		vec3 ton = vec3(1.12, 1.08, 1.0) * mix(0.85, 1.25, n90);
		if (hof > 0.01) {
			// dieselben Bauabschnitte wie auf der Fahrbahn, sonst läge die Zufahrt als Band im Hof
			float alt = clamp((n90 - 0.52) * 14.0 + (n4 - 0.5) * 2.0 + 0.5, 0.0, 1.0);
			if (alt < 0.98) { L = over(L, lay_r(0, wuv, dx, dy, k), hof * (1.0 - alt)); }
			ton = mix(ton, vec3(mix(0.80, 0.93, smoothstep(0.25, 0.75, n21)) * mix(0.98, 1.02, n4)), hof);
		}
		L.a *= ton;
		if (platz > 0.01) {
			Layer G = path_layer(pc == 13 ? 13 : 5, wuv, dx, dy, k, f4, f21, pom, vdir, pom_f);
			L = over(L, G, platz);
		}
		if (veg > 0.01) {
			Layer G = lay_r(n90 > 0.5 ? 6 : 7, wuv, dx, dy, k);
			G.a *= mix(0.8, 1.15, n21);
			L = over(L, G, clamp(veg * 1.6 + (G.h - 0.5) * 0.5 - 0.2, 0.0, 1.0) * step(0.02, veg));
		}
		if (slope > 0.07 || wpos.y < -4.8) {
			Layer M = lay_r(9, wuv, dx, dy, k);
			float ms = clamp(smoothstep(0.07, 0.16, slope) * (1.0 - veg * 0.8) + step(wpos.y, -4.8) * 0.7, 0.0, 1.0);
			L = over(L, M, ms);
		}
		if (slope > 0.2) {
			// Uferbefestigung, Terrassenmauern: Quader, senkrecht projiziert
			bool xz = abs(hn.x) > abs(hn.z);
			Layer Q = lay(11, xz ? vec2(wpos.z, -wpos.y) : vec2(wpos.x, -wpos.y),
				xz ? vec2(wdx.z, -wdx.y) : vec2(wdx.x, -wdx.y), xz ? vec2(wdy.z, -wdy.y) : vec2(wdy.x, -wdy.y));
			Q.a *= mix(0.7, 1.05, n21);
			L = over(L, Q, smoothstep(0.2, 0.32, slope));
		}
		O = L;
	}
	// Luftbild: großräumige Helligkeit und Farbstich der Wiesen, keine Details und keine Schatten
	vec3 oc_blur = textureLod(ortho, huv, 3.0).rgb;
	float l1 = lum(oc_blur);
	float l2 = lum(textureLod(ortho, huv, 7.0).rgb) + 0.001;
	float macro = clamp(l1 / l2, 0.85, 1.2);
	if (pc != 8) { O.a *= mix(1.0, macro, 0.6 * (1.0 - veg) * (1.0 - platz)); }

	if (e_grass > EPS) {
		// Rasen und höhere Wiese im Wechsel; trockene Stellen gelblich, Klee dunkler
		float gm = clamp((n90 - 0.5) * 5.0 + (n21 - 0.5) * 3.0 + 0.5, 0.0, 1.0);
		Layer L;
		if (gm < 0.02) { L = lay_r(6, wuv, dx, dy, k); }
		else if (gm > 0.98) { L = lay_r(7, wuv, dx, dy, k); }
		else {
			L = lay_r(6, wuv, dx, dy, k);
			Layer L7 = lay_r(7, wuv, dx, dy, k);
			L = over(L, L7, clamp((gm - 0.5) * 2.0 + (L7.h - L.h) + 0.5, 0.0, 1.0));
		}
		float dry = smoothstep(0.5, 0.75, n4 * 0.45 + n21 * 0.55);
		L.a = mix(L.a, L.a * vec3(1.35, 1.12, 0.95), dry * 0.55);
		// Tiefe zwischen den Halmen: unten dunkler, Spitzen heller (die Vorlage ist fast schattenfrei)
		L.a *= mix(mix(0.42, 1.34, smoothstep(0.15, 0.85, L.h)), 0.92, smoothstep(12.0, 60.0, dist));
		L.a *= mix(0.72, 1.06, n4) * mix(0.82, 1.04, n90);
		L.a = mix(vec3(lum(L.a)), L.a, 0.86);
		// Elf Fotos Dresdner Rasenflächen: Rot zu Grün 0,70 bis 0,89, die Vorlage lag bei 0,92 bis 1,05. Derselbe Faktor steht für die Halme in
		// grass.gdshader
		L.a *= vec3(0.88, 1.02, 0.95);
		vec3 tint = oc_blur / max(l1, 0.02);
		L.a *= mix(vec3(1.0), clamp(tint, vec3(0.75), vec3(1.3)), 0.3) * mix(1.0, macro, 0.5);
		// Elbwiesen: Mahdstreifen und feuchte Rinnen nach Luftbild, Grünkanal 181 bis 255 um 218 (tools/blasewitz/raum/wiese.py)
		vec4 mt = textureGather(surf_tex, huv, 1) * 255.0;
		if (min(min(mt.x, mt.y), min(mt.z, mt.w)) > 180.5) {
			vec2 f = fract(huv * vec2(textureSize(surf_tex, 0)) - 0.5);
			float mahd = (mix(mix(mt.w, mt.z, f.x), mix(mt.x, mt.y, f.x), f.y) - 218.0) / 37.0;
			L.a *= mix(vec3(1.0), mahd > 0.0 ? vec3(1.34, 1.16, 1.00) : vec3(0.70, 0.83, 0.80), abs(mahd));
		}
		L.r = 0.95;
		// Halme greifen über den Rand: Übergang nach Höhe statt durchscheinender Schleier
		float gw = m1.r + (L.h - 0.5) * 0.8 * (1.0 - abs(m1.r * 2.0 - 1.0));
		O = over(O, L, mix(smoothstep(0.38, 0.62, gw), m1.r, smoothstep(25.0, 70.0, dist)));
	}
	if (e_forest > EPS) {
		Layer L = lay_r(8, wuv, dx, dy, k);
		float moss = smoothstep(0.42, 0.78, n21) * smoothstep(0.35, 0.65, n4);
		L.a = mix(L.a * mix(0.7, 1.1, n4), vec3(0.055, 0.066, 0.024) * (0.6 + 0.8 * L.h), moss * 0.6);
		O = over(O, L, m1.g);
	}
	// Gewachsener Fels an steilen Waldhängen und hohen Wänden (Plauenscher Grund: Syenit). Stützmauern und Kais bleiben
	// Mauern: Sie sind höchstens 10 m hoch, ein Felshang fällt auf 28 m Weg um mehr als 14 m.
	// Auch im Wald erst ab etwa 5 m Wandhöhe: Steile Bachufer (Prießnitz) sind Erde und Laub.
	float rock = 0.0;
	vec3 rock_n = hn;
	if (slope > 0.1 && !strip) {
		vec2 fall = normalize(hn.xz + vec2(1e-5, 0.0)) / world_size;       // hangabwärts
		float h0 = wpos.y;
		float wide = max(textureLod(heightmap, huv - fall * 14.0, 0.0).r - textureLod(heightmap, huv + fall * 14.0, 0.0).r,
			max(textureLod(heightmap, huv - fall * 28.0, 0.0).r - h0, h0 - textureLod(heightmap, huv + fall * 28.0, 0.0).r));
		float near = max(textureLod(heightmap, huv - fall * 4.0, 0.0).r - textureLod(heightmap, huv + fall * 4.0, 0.0).r,
			max(textureLod(heightmap, huv - fall * 8.0, 0.0).r - h0, h0 - textureLod(heightmap, huv + fall * 8.0, 0.0).r));
		float cliff = smoothstep(14.0, 19.0, wide);
		// Absätze und Böschungen im Felshang tragen Gras und Kraut statt Hofbelag
		float turf = cliff * smoothstep(0.02, 0.3, e_base) * smoothstep(0.1, 0.14, slope);
		if (turf > 0.01) {
			Layer U = lay_r(7, wuv, dx, dy, k);
			U.a *= mix(vec3(0.62, 0.66, 0.50), vec3(0.86, 0.80, 0.66), smoothstep(0.4, 0.7, n21 * 0.6 + n4 * 0.4));
			U.r = 0.95;
			O = over(O, U, turf);
		}
		rock = smoothstep(0.2, 0.34, slope + (n4 - 0.5) * 0.12) * (1.0 - max(m0.r, m0.a))
			* max(smoothstep(0.08, 0.24, textureLod(splat1, huv, 5.0).g) * smoothstep(4.5, 6.5, near), cliff * smoothstep(6.0, 8.5, near));
		if (rock > 0.01) {
			// zwei senkrechte Ansichten nach der Blickrichtung des Hangs gemischt, je mit 5,75 m und 27 m Kachel
			vec2 bw = pow(abs(hn.xz) + 1e-3, vec2(5.0));
			bw /= bw.x + bw.y;
			vec3 c = vec3(0.0);
			float big = 0.0;
			float rr = 0.0;
			for (int i = 0; i < 2; i++) {
				float wi = i == 0 ? bw.x : bw.y;
				if (wi < 0.04) { continue; }
				vec2 q = vec2(i == 0 ? wpos.z : wpos.x + 1.9, -wpos.y) + (n21 - 0.5) * 1.2;
				vec2 qx = vec2(i == 0 ? wdx.z : wdx.x, -wdx.y);
				vec2 qy = vec2(i == 0 ? wdy.z : wdy.x, -wdy.y);
				c += wi * textureGrad(rock_col, q / 5.75, qx / 5.75, qy / 5.75).rgb;
				big += wi * lum(textureGrad(rock_col, q / 27.0 + 0.37, qx / 27.0, qy / 27.0).rgb);
				rr += wi * textureGrad(rock_rgh, q / 5.75, qx / 5.75, qy / 5.75).r;
				vec2 a = textureGrad(rock_nor, q / 5.75, qx / 5.75, qy / 5.75).xy * 2.0 - 1.0;
				vec2 b = textureGrad(rock_nor, q / 27.0 + 0.37, qx / 27.0, qy / 27.0).xy * 2.0 - 1.0;
				vec2 nn2 = (a * 1.1 + b * 1.3) * wi;
				rock_n += (i == 0 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0)) * nn2.x + vec3(0.0, 1.0, 0.0) * nn2.y;
			}
			rock_n = normalize(rock_n);
			float lc = lum(c);
			Layer R;
			// Syenit: grau mit rötlichem Feldspat statt des gelben Tons der Vorlage; große Klüfte aus der 27-m-Lage
			R.a = mix(vec3(lc), c, 0.25) * mix(vec3(0.93, 0.92, 0.90), vec3(1.10, 0.90, 0.82), smoothstep(0.35, 0.7, n21))
				* clamp(0.35 + big * 2.7, 0.45, 1.35) * 0.92;
			// dunkle Wasserläufe die Wand hinunter
			float seep = textureLod(noise_tex, vec2((wpos.x + wpos.z) * 0.11, wpos.y * 0.012), 0.0).r;
			R.a *= mix(1.0, 0.55, smoothstep(0.56, 0.72, seep) * 0.8);
			// Moos und Kraut auf Absätzen
			float ledge = smoothstep(0.42, 0.78, rock_n.y + (n4 - 0.5) * 0.5);
			R.a = mix(R.a, vec3(0.058, 0.074, 0.026) * (0.7 + lc), ledge * 0.85);
			R.n = vec2(0.0);
			R.r = mix(clamp(rr, 0.6, 0.95), 0.95, ledge);
			R.h = clamp(lc * 2.4, 0.0, 1.0);
			O = over(O, R, rock);
		}
	}
	if (e_park > EPS) {
		Layer L = lay_r(1, wuv, dx, dy, k);
		L.a *= mix(0.82, 1.15, n21) * mix(0.93, 1.07, n4);
		O = over(O, L, m1.b);
	}
	if (e_cob > EPS && pc > 0) {
		Layer L;
		if (pc == 6 && s2.b < 0.3) {
			L = lay(2, wuv, dx, dy);                              // Granitplatten in den alten Vierteln
			L.a *= mix(0.70, 0.94, f21) * mix(0.92, 1.05, f4) * PLATZGRANIT;
		} else {
			L = path_layer(pc, wuv, dx, dy, k, f4, f21, pom, vdir, pom_f);
		}
		O = over(O, L, m0.b);
	} else if (e_cob > EPS) {
		// Platzbelag großräumig wählen (~400 m), Wechsel hart auf einer Linie: Segmentbogen oder Großpflaster in Reihen
		// (geglättet gelesen: sonst entstehen Inseln der einen Sorte in der anderen)
		float ps = textureLod(noise_tex, wuv * 0.0025 + vec2(0.31, 0.17), 5.5).r;
		int pi = ps > 0.54 || textureLod(splat0, huv, 2.6).a > 0.2 ? 3 : 4;      // Gleisbereich: durchgehend Großpflaster
		vec2 q = wuv;
		if (pom) { q = parallax(pi, wuv, dx, dy, vdir, (pi == 3 ? 0.030 : 0.017) * pom_f); }
		Layer L = lay(pi, q, dx, dy);
		L.a *= mix(0.66, 0.92, f21) * mix(0.92, 1.06, f4);
		// Fugen des Großpflasters liegen tief und sind verschmutzt. Beim Segmentbogen tragen die hellen Sandfugen das Muster
		// bis in die Ferne (tools/segmentpflaster.py)
		if (pi == 3) { L.a *= mix(0.58, 1.0, smoothstep(0.10, 0.55, L.h)); }
		// Kaugummi, Ölreste, dunkle Laufwege
		vec3 D = textureGrad(albedo_arr, vec3(wuv / 8.0, 13.0), dx / 8.0, dy / 8.0).rgb;
		L.a *= 1.0 - 0.4 * D.b;
		O = over(O, L, m0.b);
	}
	bool band = strip && !is_gutter && !is_curb && !is_patch;
	if (pc > 0 && pc != 6 && (e_walk > EPS || (band && e_cob > EPS))) {
		O = over(O, path_layer(pc, wuv, dx, dy, k, f4, f21, pom, vdir, pom_f), m0.g);
	} else if (e_walk > EPS || (band && e_cob > EPS)) {
		// Gehwegbelag je Viertel (splat2.b): 0 Granitplatten mit Mosaikpflaster (Gründerzeit, Altstadt),
		// 0,5 Betonplatten 40 × 40 (DDR-Wohngebiete), 1 Betonpflaster 20 × 20 (Nachwende, Einfamilienhäuser)
		float sty = s2.b;
		Layer W;
		float ww = m0.g;
		if (sty < 0.3) {
			// Dresdner Regelaufbau: Mosaik am Bordstein, Plattenbahn in Laufrichtung, dahinter wieder Mosaik
			bool slab = band && UV.y > 0.52 && UV.y < 2.02;
			if (slab) {
				vec2 q = vec2(UV.x, UV.y - 0.52);
				W = lay(2, q, sdx, sdy);
				W.n = to_world(W.n, T2, N2);
				float e = min(q.y, 1.5 - q.y);
				float jl = 1.0 - smoothstep(0.004, 0.010 + px_m * 0.7, e);
				W.a = mix(W.a, vec3(0.055, 0.05, 0.04), jl * 0.8);
				ww = 1.0;
			} else {
				vec2 q = wuv;
				if (pom) { q = parallax(12, wuv, dx, dy, vdir, 0.010 * pom_f); }
				W = lay(12, q, dx, dy);
				if (band && UV.y <= 0.52) { ww = 1.0; }
			}
		} else {
			float sc = sty < 0.7 ? 1.0 : 2.0;
			if (band && UV.y < 2.4) {
				vec2 q = vec2(UV.x, UV.y - 0.16) * sc;
				W = lay(10, q, sdx * sc, sdy * sc);
				W.n = to_world(W.n, T2, N2);
				float e = 2.4 - UV.y;
				W.a = mix(W.a, W.a * 0.45, 1.0 - smoothstep(0.006, 0.012 + px_m * 0.7, e));
				ww = 1.0;
			} else {
				W = lay(10, wuv * sc, dx * sc, dy * sc);
			}
			W.a *= GEHWEGBETON;
		}
		W.a *= mix(0.66, 0.92, f21) * mix(0.90, 1.05, f4);
		O = over(O, W, ww);
	}
	float seal = 0.0;
	// Belag der Fahrbahn aus OSM: Pflaster (Gründerzeit Granit, Neubau Beton) oder unbefestigt
	float sw = 0.0;
	float dir = 0.0;
	bool unpaved = false;
	bool motorway = false;
	if (e_road > EPS || m0.a > 0.003) {
		sw = is_patch ? 0.0 : clamp((texture(surf_tex, huv).r - 0.55) / max(px_m, 0.12) + 0.5, 0.0, 1.0);
		float g = texelFetch(surf_tex, ivec2(huv * vec2(textureSize(surf_tex, 0))), 0).g * 255.0;
		unpaved = g > 200.0;
		motorway = g > 180.0 && !unpaved;                     // Schnellstraßen sind gleichmäßig und unbeschädigt
		dir = floor(g / 4.0 + 0.5) * 0.0981748;
	}
	if (e_road > EPS && sw > 0.01) {
		Layer L;
		if (unpaved) {
			L = path_layer(1, wuv, dx, dy, k, n4, n21, false, vdir, 0.0);
			L = over(L, lay_r(9, wuv, dx, dy, k), smoothstep(0.55, 0.75, n4) * 0.6);
		} else if (s2.b < 0.7) {
			L = paved(3, wuv, dx, dy, dir, 1.0, pom, vdir, 0.030 * pom_f);
			L.a *= FAHRBAHNSTEIN;
		} else {
			L = paved(10, wuv, dx, dy, dir, 4.0, false, vdir, 0.0);      // Betonpflaster, rund 20 cm
			L.a *= 0.72 * FAHRBAHNSTEIN;
		}
		L.a *= mix(0.78, 1.14, f21) * mix(0.90, 1.08, f4);
		O = over(O, L, m0.r);
	}
	if ((e_road > EPS && sw < 0.99) || (is_gutter && s2.b >= 0.3)) {
		// Bauabschnitte: feiner Splittmastixbelag, daneben gröberer, heller ausgeblichener Asphaltbeton
		float wsel = clamp((n90 - 0.52) * 14.0 + (n4 - 0.5) * 2.0 + 0.5, 0.0, 1.0);
		Layer L;
		if (wsel < 0.02) { L = lay_r(0, wuv, dx, dy, k); }
		else if (wsel > 0.98) { L = lay_r(1, wuv, dx, dy, k); }
		else { L = over(lay_r(0, wuv, dx, dy, k), lay_r(1, wuv, dx, dy, k), wsel); }
		L.a *= mix(0.80, 0.93, smoothstep(0.25, 0.75, n21)) * mix(0.98, 1.02, n4);
		float road_w = is_gutter ? 1.0 : m0.r * (1.0 - sw);
		if (is_patch) {
			// Flicken, Leitungsgraben: frischer, dunkler Asphalt mit vergossener Naht; sehr schmale Stücke sind nur Naht
			L.a *= tone;
			vec2 ed = min(UV, psize - UV);
			float e = min(ed.x, ed.y) + (n4 - 0.5) * 0.02;
			seal = (1.0 - smoothstep(0.030, 0.042 + px_m * 0.7, e)) * (1.0 - smoothstep(0.03, 0.14, px_m)) * mix(0.45, 0.9, n21);
		}
		if (dist < 70.0) {
			vec3 D = textureGrad(albedo_arr, vec3(wuv / 8.0, 13.0), dx / 8.0, dy / 8.0).rgb;
			vec2 Dn = textureGrad(normal_arr, vec3(wuv / 8.0, 13.0), dx / 8.0, dy / 8.0).xy * 2.0 - 1.0;
			float fade = (1.0 - smoothstep(45.0, 70.0, dist)) * (is_patch ? 0.0 : 1.0);
			// gerissene Bereiche hängen großräumig zusammen
			float bad = motorway ? 0.0 : smoothstep(0.50, 0.60, n90);
			float crack = D.r * mix(motorway ? 0.0 : 0.10, 0.9, bad) * fade;
			L.a *= 1.0 - 0.62 * crack;
			L.a *= 1.0 - 0.13 * D.b * fade;
			L.r = mix(L.r, 0.6, D.b * 0.3 * fade);
			L.n += Dn * crack * 0.8;
			L.h = mix(L.h, 0.1, crack);
		}
		L.a = mix(L.a, vec3(0.030, 0.029, 0.029) * (0.8 + 0.5 * L.h), seal * 0.9);
		L.r = mix(L.r, 0.5, seal);
		O = over(O, L, road_w);
	}
	if (slope > 0.05 && m0.r < 0.5 && e_walk + e_cob > 0.02) {
		// Kein Gehweg liegt steiler als etwa 18°. Was die Karte darüber hinaus auf eine Böschung malt, ist begrünt, ab etwa 37° steht
		// dort eine Mauer. Gepflasterte Uferböschungen bleiben. Treppen sind Körper (roads.gd, walls.gd)
		Layer P = lay_r(7, wuv, dx, dy, k);
		P.a *= mix(vec3(0.62, 0.66, 0.50), vec3(0.86, 0.80, 0.66), smoothstep(0.4, 0.7, n21 * 0.6 + n4 * 0.4));
		P.r = 0.95;
		O = over(O, P, smoothstep(0.05, 0.075, slope + (n4 - 0.5) * 0.02) * e_walk / (e_walk + e_cob) * (1.0 - m0.r));
		if (slope > 0.2) {
			bool xz = abs(hn.x) > abs(hn.z);
			Layer Q = lay(11, xz ? vec2(wpos.z, -wpos.y) : vec2(wpos.x, -wpos.y),
				xz ? vec2(wdx.z, -wdx.y) : vec2(wdx.x, -wdx.y), xz ? vec2(wdy.z, -wdy.y) : vec2(wdy.x, -wdy.y));
			Q.a *= mix(0.7, 1.05, n21);
			O = over(O, Q, smoothstep(0.2, 0.3, slope));
		}
	}
	// Einfassung der Wege gegen Rasen und Beete: Kantenstein, an wassergebundenen Wegen und Höfen ein schmales Metallband.
	// Abstand zur Kante aus der Steigung der Maske, in Metern
	if (!strip && dist < 45.0 && px_m < 0.09 && pc != 3 && platz < 0.5 && max(s0.r, s0.a) < 0.3) {
		bool court = pc == 8;
		float s = court ? 1.0 - s1.r - fr : hard_s;
		vec2 ds = court ? -dlawn : dhard;
		float det = dx.x * dy.y - dx.y * dy.x;
		vec2 gr = vec2(ds.x * dy.y - ds.y * dx.y, ds.y * dx.x - ds.x * dy.x) / (abs(det) > 1e-9 ? det : 1e-9);
		float gl = length(gr);
		float d = (0.5 - s) / max(gl, 0.12);                  // positiv: außerhalb des Weges
		bool metal = pc == 1 || pc == 2 || court;
		float wd = metal ? 0.012 : 0.07;
		float px = px_m * 0.6;
		float in_edge = smoothstep(-px, px, d) * (1.0 - smoothstep(wd - px, wd + px, d)) * step(0.12, gl);
		in_edge *= min(1.0, wd / max(px_m, 0.001)) * (1.0 - smoothstep(30.0, 45.0, dist)) * (1.0 - smoothstep(0.05, 0.09, px_m));
		if (in_edge > 0.01) {
			Layer K = lay(14, wuv, dx, dy);
			if (metal) { K.a = vec3(0.075, 0.060, 0.050); K.r = 0.7; }
			else { K.a *= mix(0.75, 0.95, n4); }
			K.h = 0.75;
			O = over(O, K, in_edge);
		}
		// Halme und Erde liegen an der Kante im Schatten
		O.a *= 1.0 - 0.35 * smoothstep(wd + 0.10, wd, d) * step(0.0, d) * step(0.12, gl) * (1.0 - smoothstep(0.03, 0.09, px_m)) * (1.0 - in_edge);
	}
	// Staub und Sand am Fahrbahnrand (heller, bräunlich), Schmutz auf angrenzenden Gehwegen
	{
		float edge = s2.g;
		float hard = clamp(e_road + e_walk + e_cob, 0.0, 1.0);
		float dust = edge * hard * smoothstep(0.25, 0.7, n4 * 0.5 + (1.0 - O.h) * 0.5);
		O.a = mix(O.a, vec3(0.098, 0.088, 0.073), dust * (e_road > 0.5 ? 0.45 : 0.3));
		O.r = mix(O.r, 0.97, dust * 0.5);
	}
	if (m0.a > 0.003) {
		// Gleisbett: im Straßenraum bündig gepflastert, auf eigenem Bahnkörper Schotter
		Layer L;
		if (paved_track) {
			L = paved(3, wuv, dx, dy, dir, 1.12, pom, vdir, 0.026 * pom_f);
			L.a *= vec3(0.86, 0.86, 0.88) * mix(0.8, 1.1, n21) * mix(1.0, FAHRBAHNSTEIN * 1.15, sw);      // zwischen Pflaster gleiche Steine
		} else {
			L = lay_r(5, wuv, dx, dy, k);
			L.a *= vec3(0.78, 0.72, 0.68) * mix(0.8, 1.15, n4);          // Flugrost vom Radabrieb
		}
		O = over(O, L, m0.a);
		if (paved_track && e_road > 0.5) {
			// vergossene Fuge zwischen Pflaster und Asphalt; der Alphakanal fällt dort um 1 je 3 m
			float vf = (1.0 - smoothstep(0.010, 0.018 + px_m, abs(s0.a - 0.5) * 3.0)) * (1.0 - smoothstep(0.02, 0.07, px_m));
			O.a = mix(O.a, vec3(0.022, 0.021, 0.020), vf * 0.85);
			O.r = mix(O.r, 0.62, vf);
			O.h = mix(O.h, 0.3, vf);
		}
	}
	if (is_gutter && s2.b < 0.3) {
		// Rinne aus zwei Reihen Granitgroßpflaster, längs zur Straße
		vec2 q = vec2(UV.x, UV.y + 0.30);
		float row = floor(q.y / 0.15);
		float u = q.x / 0.19 + row * 0.43;
		float id = floor(u);
		vec2 f = vec2((fract(u) - 0.5) * 0.19, (fract(q.y / 0.15) - 0.5) * 0.15);
		vec2 hs = vec2(0.095, 0.075) - 0.006 - 0.004 * hash1(vec2(id, row));
		vec2 ov = max(abs(f) - hs + 0.022, 0.0);
		float ed = length(ov) - 0.022;                    // Abstand zur gerundeten Steinkante
		float aa = 0.003 + px_m * 0.6;
		float st = 1.0 - smoothstep(-aa, aa, ed);
		Layer L = lay(14, q * 0.7 + hash1(vec2(id, row)) * 3.0, sdx * 0.7, sdy * 0.7);
		L.a *= mix(0.62, 1.0, hash1(vec2(id * 1.7, row + 5.0))) * FAHRBAHNSTEIN * 1.2;      // Annahme: eine Spur heller als die Fahrbahn
		L.a = mix(vec3(0.05, 0.046, 0.038) * mix(0.7, 1.3, n4), L.a, st);
		float fv = 1.0 - smoothstep(0.004, 0.03, px_m);
		L.n = L.n * 0.6 + sign(f) * ov / 0.022 * 0.55 * st * fv * vec2(1.0, -1.0);
		L.h = mix(0.15, 0.75, st);
		L.r = mix(0.95, 0.74, st);
		L.a *= mix(0.72, 1.05, n4);
		L.n = to_world(L.n, T2, N2);
		O = L;
	}
	if (is_gutter) {
		// Fuge und Feuchtschmutz direkt am Bordstein
		float g = smoothstep(-0.10, 0.0, UV.y);
		O.a = mix(O.a, vec3(0.052, 0.046, 0.036), g * mix(0.35, 0.8, n4));
		O.r = mix(O.r, 0.95, g);
	}
	if (is_curb) {
		// Bordstein: Granit (in Neubauvierteln Beton), Steinlängen um 1 m mit Stoßfuge
		float stn = floor(UV.x);
		float jit = hash1(vec2(stn, 3.0)) * 0.16;
		float jn = abs(fract(UV.x) - jit);
		jn = min(jn, abs(fract(UV.x) - 1.0 - hash1(vec2(stn + 1.0, 3.0)) * 0.16));
		float id = fract(UV.x) < jit ? stn - 1.0 : stn;
		Layer L = lay(14, vec2(UV.x, UV.y * 1.0) + hash1(vec2(id, 9.0)) * 5.0, sdx, sdy);
		float stone = mix(0.80, 1.12, hash1(vec2(id, 1.0)));
		vec3 col = L.a * stone * (tone * 2.0);                // COLOR.a: 0.5 = Bordstein, heller = Freitreppe
		if (s2.b > 0.7) { col = mix(vec3(lum(L.a)), L.a, 0.3) * 1.08 * mix(0.94, 1.04, hash1(vec2(id, 1.0))); }
		// Rand oben heller abgestoßen, Fuß dunkel von Spritzwasser und Reifen
		float up = UV2.y;
		col *= mix(0.78, 1.0, smoothstep(0.0, 0.7, up + (n4 - 0.5) * 0.4));
		float scuff = smoothstep(0.55, 0.8, texture(noise_tex, vec2(UV.x * 0.35, UV.y * 3.0)).r) * step(up, 0.98);
		col = mix(col, vec3(0.03), scuff * 0.3);
		float j = 1.0 - smoothstep(0.003, 0.006 + px_m * 0.8, jn);
		L.a = mix(col, vec3(0.045, 0.042, 0.036), j * 0.85) * mix(0.85, 1.08, n21);
		L.r = mix(0.80, 0.95, j);
		L.n = L.n * 0.8;
		L.h = 0.8 - 0.6 * j;
		O = L;
		along = true;
	}

	// --- Nässe ---------------------------------------------------------------------------------------------
	// Wasserfilm dunkelt poröse Beläge ab und glättet sie. Pfützen stehen dort, wo das Gelände tiefer liegt als seine
	// Umgebung, in den Spurrinnen und in der Rinne. Bis zu einer Nässe von 0,4 ist der Belag nur feucht, dann füllen sich
	// die tiefsten Stellen zuerst; beim Abtrocknen ziehen sich die Pfützen wieder dorthin zurück.
	float hard = clamp(e_road + e_walk + e_cob + m0.a * (paved_track ? 1.0 : 0.0) + (is_gutter || is_curb ? 1.0 : 0.0) + e_park + e_base * max(platz, hof), 0.0, 1.0);
	if (pc == 1 || pc == 2 || pc == 3 || pc == 8) { hard = max(e_road, 0.55 * (hard + (pc == 8 ? e_base : 0.0))); }
	float pud = 0.0;
	float film = 0.0;
	if (wetness > 0.01) {
		// Saugfähigkeit aus der Rauheit der Vorlage, die bei Stein und Asphalt angehoben ist (MATT)
		float por = mix(0.38, 0.70, clamp(mix(O.r, (O.r - 0.65) / 0.35, hard) * 1.3 - 0.25, 0.0, 1.0));
		// Blätter dunkeln bei Nässe kaum nach: sonst liegt der Rasenboden fast schwarz unter helleren Halmen
		float gras = clamp(max(m1.r, veg), 0.0, 1.0) * (1.0 - hard);
		por = mix(por, 0.28, gras);
		// ungleichmäßiges Abtrocknen: erhöhte Körner zuerst, Senken zuletzt
		float dry_at = 0.35 + 0.35 * (O.h - 0.5) + 0.5 * (n4 - 0.5) + 0.4 * (n21 - 0.5);
		film = smoothstep(dry_at - 0.3, dry_at + 0.25, wetness * 1.15) * mix(0.75, 1.0, hard);
		O.a *= 1.0 - por * film;
		O.a = mix(O.a, O.a * O.a * 3.2, 0.25 * film * (1.0 - hard) * (1.0 - gras));
		O.r = mix(O.r, mix(0.62, 0.36, hard), film);
		// Pegel: weite Senken, Spurrinnen am Fahrbahnrand und die Rinne; feine Körnung formt nur den Saum
		// Senke in m gegen den Mittelwert in 4 m Umkreis; das Rauschen steht für Setzungen, die das 1-m-Gelände nicht kennt
		const float DS = 4.0 / 2000.0;
		float around = 0.25 * (textureLod(heightmap, huv + vec2(DS, 0.0), 0.0).r + textureLod(heightmap, huv - vec2(DS, 0.0), 0.0).r
			+ textureLod(heightmap, huv + vec2(0.0, DS), 0.0).r + textureLod(heightmap, huv - vec2(0.0, DS), 0.0).r);
		// Tiefer als eine Pfütze ist es ein Graben oder das Bachbett unter einer kurzen Brücke. Das Deck selbst kennt die Höhenkarte nicht
		float mulde = around - textureLod(heightmap, huv, 0.0).r;
		float sink = strip || deck > 0.5 ? 0.0 : clamp(mulde * 7.0, -0.35, 0.35) * (1.0 - smoothstep(0.3, 0.6, abs(mulde)));
		// Spurrinne: gut einen Meter neben dem Fahrbahnrand (s2.g fällt vom Rand zur Mitte ab)
		float rut = e_road * smoothstep(0.12, 0.35, s2.g) * (1.0 - smoothstep(0.55, 0.85, s2.g)) * 0.14;
		float basin = sink + rut + (n21 - 0.5) * 1.05 + (n4 - 0.5) * 0.16;
		float curbside = is_gutter ? 0.50 + 0.6 * UV.y : (is_curb ? -1.0 : s2.g * e_road * 0.32 - 0.05);
		float lvl = basin + curbside + (0.5 - O.h) * 0.035 - (1.0 - hn.y) * 9.0;
		float th = mix(0.66, 0.27, smoothstep(0.38, 1.0, wetness));
		float fill = smoothstep(0.36, 0.48, wetness);
		// Wasser läuft flach aus: Am Rand ist der Film dünner als das Korn des Belags, einzelne Körner stehen heraus, und die
		// Spiegelung wird erst mit der Tiefe klar. Davor liegt ein breiter, dunkler Saum aus vollgesogenem Belag
		if (fill > 0.0 && dist < 60.0) { lvl += (textureLod(noise_tex, wpos.xz * 0.83 + 0.37, 0.0).r - 0.5) * 0.13 * (1.0 - smoothstep(25.0, 60.0, dist)); }
		float tief = lvl - th;
		float korn = (O.h - 0.5) * 0.11 * (1.0 - smoothstep(6.0, 25.0, dist));
		float rim = smoothstep(-0.27, 0.03, tief) * hard * fill;
		pud = smoothstep(-0.02, 0.12 + fwidth(tief), tief - korn) * hard * fill;
		O.a *= 1.0 - 0.24 * rim;
		O.r = mix(O.r, 0.19, rim * rim * 0.85);
		O.n *= 1.0 - 0.60 * rim;
		O.a *= 1.0 - 0.10 * pud;
		O.r = mix(O.r, 0.02, pud);
		O.n *= 1.0 - pud;
		if (detail >= 1 && dist < 22.0 && wetness > 0.85) {
			vec2 rp = ripples(wuv, TIME) * smoothstep(0.85, 1.0, wetness) * (1.0 - smoothstep(10.0, 22.0, dist));
			O.n += rp * (0.05 + 0.20 * pud) * hard;
		}
	}

	ALBEDO = O.a;
	// Normale im Weltsystem zusammensetzen (Kartenbild: +y zeigt nach Norden bzw. zur Fahrbahn)
	vec3 T = along ? vec3(T2.x, 0.0, T2.y) : vec3(1.0, 0.0, 0.0);
	T = normalize(T - hn * dot(hn, T));
	vec3 B = cross(hn, T) * (along ? -1.0 : 1.0);
	vec2 nn = O.n * (1.0 - 0.6 * smoothstep(20.0, 120.0, dist));
	vec3 nw = normalize(T * nn.x + B * nn.y + hn * sqrt(max(0.05, 1.0 - dot(nn, nn))));
	if (rock > 0.01) { nw = normalize(mix(nw, rock_n, rock)); }
	// Bordsteine und Stufen sind kleiner als das Raster der indirekten Beleuchtung und lägen sonst fast schwarz im
	// Schatten: die Normale zeigt etwas nach oben und bekommt so Himmelslicht wie der Boden davor
	if (is_curb) { nw = normalize(nw + vec3(0.0, (tone > 0.6 ? 0.35 : 0.75) * (1.0 - abs(nw.y)), 0.0)); }
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ROUGHNESS = clamp(O.r, 0.02, 1.0);
	// trockene, raue Beläge spiegeln kaum; Wasser hat ebenfalls nur 2 % Grundreflexion (SPECULAR 0,25)
	SPECULAR = 0.27;
	// Hohlräume zwischen Steinen und Halmen
	AO = mix(1.0, clamp(0.35 + O.h * 0.9, 0.0, 1.0), 0.55 * (1.0 - pud));
	// Straßen und Plätze sehen zwischen Häusern und Bäumen nur einen Teil des Himmels. Auf Fotos ist besonntes Pflaster 8- bis 11-mal so
	// hell wie das im Schatten daneben, in der Burgkstraße hier rund das 7-Fache. Der Wert schwankt von Lauf zu Lauf stärker
	// als zwischen 15 und 25 Prozent Abzug, deshalb bleibt es beim kleineren
	AO *= mix(1.0, 0.85, max(hard, e_base * (1.0 - veg) * (1.0 - splitt) * (1.0 - smoothstep(0.07, 0.16, slope))));
	AO_LIGHT_AFFECT = 0.25;
}
