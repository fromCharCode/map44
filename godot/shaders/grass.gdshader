shader_type spatial;
// Gras, Wiese und Kräuter als Karten mit fotografierten Halmen (tools/blender/veg_grass.py). Ein Netz mit zufällig
// verteilten Karten liegt auf jedem 8-m-Feld; Höhe, Pflanzenart, Dichte und Farbe liest der Vertex-Shader aus denselben
// Karten wie der Boden (terrain.gdshader). Dadurch endet der Bewuchs genau an Wegen und trägt die Farbe der Fläche.
// CUSTOM0: Fußpunkt x, z im Feld, Rang (0 = bleibt am weitesten sichtbar), Zufall. VERTEX: Karte der Größe 1 x 1, ungedreht.
render_mode cull_disabled;

#include "res://shaders/veg.gdshaderinc"

global uniform float night;

uniform sampler2DArray grass_col : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D heightmap : filter_linear, repeat_disable;
uniform sampler2D splat0 : filter_linear_mipmap, repeat_disable;
uniform sampler2D splat1 : filter_linear_mipmap, repeat_disable;
uniform sampler2D surf_tex : filter_nearest, repeat_disable;       // R / 4 = Klasse der Grundfläche (terrain.gd), 1 = Rasen
uniform sampler2D ortho : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D garden_tex : filter_nearest, repeat_disable;    // Kleingärten: 0,5 = kurzer Rasen, 1 = Beet, Weg, Laube
uniform bool has_garden = false;
uniform sampler2D aue_tex : filter_linear, repeat_disable, hint_default_black;       // R Auwiese, G Zieranlage, B Abstand zum Wasser (tools/elbwiesen.py)
uniform sampler2D feld_tex : filter_linear, repeat_disable, hint_default_black;      // angelegter Hof: Deckung der Rasenfelder
uniform float feld_y = 0.0;                                      // Höhe der Rasenfläche
uniform vec4 feld_rect = vec4(1e7, 1e7, 1.0, 1.0);               // Ecke x, z und Kehrwert der Größe
uniform float world_size = 2000.0;
uniform vec2 tile_center = vec2(0.0);
uniform sampler2D tunnel_tex : filter_linear, repeat_disable;       // Geländeausschnitt der Straßentunnel (tunnels.gd, mask_image)
uniform bool has_tunnel = false;
uniform float reach = 1.0;                                       // Sichtweite je Grafikstufe

const int RASEN = 0;
const int KLEE = 1;
const int WIESE = 2;
const int RISPEN = 3;
const int KRAUT = 4;
const int NESSEL = 5;
const int AMPFER = 6;
const int WALDGRAS = 7;
const vec2 SIZE[8] = { vec2(0.30, 0.10), vec2(0.30, 0.10), vec2(0.55, 0.55), vec2(0.55, 0.75), vec2(0.55, 0.70), vec2(0.60, 0.85), vec2(0.42, 0.32), vec2(0.50, 0.32) };

// mittlere Farbe der grünen Teile je Karte (linear): Halme werden darauf bezogen und erscheinen in der Farbe der Fläche
const vec3 MEAN[8] = { vec3(0.054, 0.074, 0.021), vec3(0.045, 0.081, 0.021), vec3(0.062, 0.078, 0.022), vec3(0.067, 0.088, 0.025), vec3(0.055, 0.082, 0.023), vec3(0.028, 0.049, 0.012), vec3(0.040, 0.066, 0.016), vec3(0.048, 0.066, 0.020) };

varying flat float v_kind;
varying flat vec3 v_ground;
varying flat vec3 v_tint;
varying flat vec3 v_fresh;
varying flat float v_far;
varying flat float v_lawn;             // 1 = kurzer Rasen: bleibt nah an Farbe und Licht des Bodens
varying vec3 v_n;

float ground(vec2 p) {
	return textureLod(heightmap, (p - tile_center) / world_size + 0.5, 0.0).r;
}

void vertex() {
	vec3 root = (MODEL_MATRIX * vec4(CUSTOM0.x, 0.0, CUSTOM0.y, 1.0)).xyz;
	vec2 huv = (root.xz - tile_center) / world_size + 0.5;
	root.y = ground(root.xz);
	float rank = CUSTOM0.z;
	float d = distance(cam_pos, root);
	vec4 s0 = textureLod(splat0, huv, 0.0);
	vec4 s1 = textureLod(splat1, huv, 0.0);
	vec3 oc = textureLod(ortho, huv, 1.0).rgb;
	float n90 = textureLod(noise_tex, root.xz * 0.011, 0.0).r;
	float n21 = textureLod(noise_tex, root.xz * 0.047 + 0.3, 0.0).r;
	float n4 = textureLod(noise_tex, root.xz * 0.23 + 0.71, 0.0).r;
	float veg = smoothstep(0.012, 0.075, oc.g - max(oc.r, oc.b));
	float hard = max(max(s0.r, s0.g), max(s0.b, max(s0.a, max(s1.b, s1.a * 1.4))));
	float r4 = veg_hash(root.xz * 5.1 + 31.0);
	// Rand am Belag: Der Rasen wächst in Bögen über die Kante, mal bleibt er eine Handbreit zurück, mal hängt er über (die Maske
	// hat 1 m je Bildpunkt: 0,1 sind rund 10 cm). Endeten alle Karten knapp davor, stünde die Kante wie mit dem Messer gezogen.
	// An Fahrbahnen hält der Bordstein sie auf
	float welle = textureLod(noise_tex, root.xz * 1.7, 0.0).r - 0.5;
	float franse = ((r4 - 0.5) * 0.18 + welle * 0.30 + 0.02) * (1.0 - smoothstep(0.1, 0.3, s0.r));
	float open = 1.0 - smoothstep(0.38, 0.54, hard - franse);
	float forest = smoothstep(0.35, 0.6, s1.g);
	float lawn = max(smoothstep(0.35, 0.6, s1.r), smoothstep(0.24, 0.62, veg) * (1.0 - s1.g));
	// Eingeteilte Grundfläche zwischen den Häusern (tools/grundflaechen.py): Klasse 1 ist Rasen, 2 bis 4 sind Beläge. Gewichtet
	// wie im Geländeshader, damit die Halme an derselben Kante enden wie der Boden. Ohne Klasse gelten Karte und Luftbild
	float eingeteilt = 0.0;
	vec4 g4 = floor(textureGather(surf_tex, huv, 0) * 63.75 + 0.5);
	vec4 da = step(vec4(0.5), g4) * step(g4, vec4(7.0));
	if (dot(da, vec4(1.0)) > 0.5) {
		vec2 f = fract(huv * vec2(textureSize(surf_tex, 0)) - 0.5);
		vec4 w4 = vec4((1.0 - f.x) * f.y, f.x * f.y, f.x * (1.0 - f.y), (1.0 - f.x) * (1.0 - f.y));
		float wd = dot(w4, da);
		eingeteilt = clamp((wd - 0.5) * 8.0 + 0.5, 0.0, 1.0);
		lawn = mix(lawn, step(0.5, dot(w4, da * step(g4, vec4(1.5))) / max(wd, 0.001) + franse), eingeteilt);
	}
	vec3 pflege = textureLod(aue_tex, huv, 0.0).rgb;
	float aue = pflege.r;
	float zier = step(0.5, pflege.g);

	float garden = has_garden ? textureLod(garden_tex, huv, 0.0).r : 0.0;
	vec2 fuv = (root.xz - feld_rect.xy) * feld_rect.zw;
	float hof = 0.0;
	if (fuv.x > 0.0 && fuv.y > 0.0 && fuv.x < 1.0 && fuv.y < 1.0) {
		// angelegter Hof: Halme nur auf den Rasenfeldern, in deren Höhe (Fläche: rasenfeld.gdshader)
		hof = 1.0;
		garden = textureLod(feld_tex, fuv, 0.0).r > 0.55 ? 0.5 : 1.0;
		root.y = feld_y;
		open = 1.0;
		lawn = 1.0;
		forest = 0.0;
		zier = 1.0;
	}
	open *= step(garden, 0.75);
	if (has_tunnel) {
		// Wo der Ausschnitt das Gelände wegnimmt, hinge das Gras in der Röhre. 0,4 m Zugabe: Büschel am Rand ragen sonst hinein
		vec4 tw = textureLod(tunnel_tex, huv, 0.0);
		float ueber = root.y - tw.r - tw.b;
		float hoch = tw.a > 1.5 ? tw.a : 4.9;
		open *= 1.0 - step(0.4, tw.g) * step(-3.5, ueber) * step(ueber, hoch + 0.4);
	}

	float r1 = CUSTOM0.w;
	float r2 = veg_hash(root.xz * 13.7);
	float r3 = veg_hash(root.zx * 7.3 + 5.0);
	int kind = RASEN;
	float amount = max(lawn, forest) * open;
	float size = mix(0.55, 1.05, r2) * mix(0.75, 1.25, n4);
	float dens = 1.0;
	float range = 9.0;
	float nahe = 0.0;                    // wie weit ein Büschel in Licht und Farbe dem kurzen Rasen folgt, aus dem es ragt
	// Elbwiese: steht durchgehend hoch, gemäht wird ein Streifen am Weg (zwei bis vier Meter) und einer hinter dem Ufersaum.
	// tall läuft an der Mähkante über ein bis zwei Meter aus und ist zugleich der Anteil der hohen Karten: Höhe und Dichte
	// nehmen gemeinsam ab, eine feste Schwelle ließe den Bestand wie ausgestanzt enden
	float weg = dot(textureLod(splat0, huv, 2.5).rgb, vec3(1.0));
	float wiese = smoothstep(0.35, 0.65, aue + (n21 - 0.5) * 0.3) * step(garden, 0.25) * (1.0 - hof);
	float tall = wiese * (1.0 - smoothstep(0.05, 0.14, weg + (n21 - 0.5) * 0.05));
	float wasser = pflege.b * 63.75 - 8.0;                       // Meter bis zur Uferlinie (tools/elbwiesen.py)
	float ufer = wasser - 5.0 - max(n90 - 0.35, 0.0) * 16.0;
	tall *= smoothstep(0.0, 2.0, ufer);
	// Ufersaum: Vor dem Steinstreifen (river_bank.gd, bis 4,6 m) mäht niemand. Dort stehen hohes Gras und Stauden, zwei bis
	// sechs Meter tief, mit Lücken, durch die man ans Wasser kommt
	float tief = 5.8 + n90 * 4.5 + (n4 - 0.5) * 2.0;
	float saum = wiese * smoothstep(3.5, 4.6, wasser + (n4 - 0.5) * 1.6) * (1.0 - smoothstep(tief, tief + 1.6, wasser));
	saum *= smoothstep(0.36, 0.46, n21 * 0.6 + n90 * 0.4) * (1.0 - smoothstep(0.05, 0.14, weg));
	tall = max(tall, saum);
	// Trittrasen: Der letzte Meter am Weg wird betreten, dort bleibt das Gras niedrig und der Klee gewinnt
	float tritt = smoothstep(0.12, 0.30, dot(textureLod(splat0, huv, 1.5).gb, vec2(1.0))) * (1.0 - hof);
	if (forest > 0.5) {
		// Brennnessel, Ampfer und Efeu stehen als Blattmodelle da (ground_cover.gd, _stauden)
		kind = WALDGRAS;
		dens = 0.20 * smoothstep(0.36, 0.60, n4);
		size = mix(0.6, 1.1, r3);
		range = 22.0;
	} else if (r4 < tall) {
		float herb = smoothstep(0.50, 0.68, n4 * 0.5 + n21 * 0.5);
		float seed = smoothstep(0.40, 0.62, n90 * 0.4 + n4 * 0.6);
		kind = r2 < 0.10 * seed + 0.03 ? RISPEN : (r2 > 0.985 - herb * 0.13 ? KRAUT : WIESE);
		if (r2 > 0.5 && r2 < 0.51 && n21 > 0.5) { kind = AMPFER; }
		dens = 0.46;
		size = mix(0.62, 1.12, r3) * mix(0.72, 1.12, n21) * mix(0.26, 1.0, tall);
		if (r1 < saum) {
			// zwischen Rispengras und Ampfer stehen Brennnesseln als Blattmodelle (ground_cover.gd, _stauden)
			float horst = smoothstep(0.50, 0.62, n4);
			kind = r2 > 0.92 ? AMPFER : (r2 > 0.66 ? RISPEN : (r2 > 0.62 ? KRAUT : WIESE));
			size *= kind == AMPFER ? 1.35 : mix(1.05, 1.30, horst);
		}
		range = 24.0;
	} else {
		// Rasen: Klee in Flecken, in Zieranlagen gleichmäßig kurz. Wildwuchs nur dort, wo Wald in der Nähe ist: Gärten, Höfe
		// und Verkehrsinseln werden gemäht, auch wenn die Karte dort keine Grünfläche verzeichnet
		float wild = smoothstep(0.03, 0.18, textureLod(splat1, huv, 4.5).g) * (1.0 - zier) * step(garden, 0.25) * (1.0 - eingeteilt);
		float rough = (1.0 - smoothstep(0.35, 0.6, s1.r)) * smoothstep(0.45, 0.6, n21) * wild;
		kind = r2 < (smoothstep(0.50, 0.66, n21) * 0.40 + tritt * 0.22) * (1.0 - zier) ? KLEE : RASEN;
		size = mix(size, mix(0.58, 0.72, r2), zier) * mix(1.0, 1.5, wiese) * mix(1.0, mix(0.50, 0.85, zier), tritt);
		size *= 1.0 + rough * 0.9;
		if (rough > 0.4 && r3 > 0.93) { kind = AMPFER; size = 0.7; dens = 0.7; }
		if (rough > 0.4 && r3 < 0.05) { kind = WIESE; size *= 0.36; }
		if (wiese > 0.5 && tritt <= 0.0) {
			// was der Mäher stehen lässt: Gruppen aus Büscheln, eine je 3,5-m-Zelle, von der einzelnen Handbreite bis gut einem
			// Meter und mit verzogenem Umriss. Dicht vor der hohen Wiese öfter, sonst nur in Flecken
			vec2 zelle = floor(root.xz / 3.5);
			float h1 = veg_hash(zelle + 14.0);
			vec2 mitte = (zelle + 0.25 + 0.5 * vec2(veg_hash(zelle + 9.0), veg_hash(zelle.yx + 21.0))) * 3.5;
			float radius = mix(0.18, 1.15, h1 * h1);
			float innen = 1.0 - smoothstep(0.25, 1.0, (distance(root.xz, mitte) + (n4 - 0.5) * 0.9 * h1) / radius);
			float anteil = 0.22 * smoothstep(0.50, 0.64, n21) + 0.35 * (1.0 - smoothstep(0.13, 0.19, weg)) * smoothstep(-2.5, 0.0, ufer);
			if (veg_hash(zelle + 3.0) < anteil && r4 < innen * 0.55) {
				kind = WIESE;
				size = mix(0.16, 0.40, r3) * mix(0.7, 1.25, h1) * mix(0.6, 1.0, innen);
				range = 13.0;
				nahe = 0.75;
			} else if (r4 > 0.993) {
				kind = RISPEN;
				size = mix(0.45, 0.75, r3);
				range = 16.0;
			}
		}
	}
	if (kind <= KLEE) {
		// Aus der Nähe blickt man steil zwischen die Halme: Mit der einfachen Dichte war vor den Füßen mehr Boden als Gras zu sehen
		dens = 1.0 + (1.0 - smoothstep(3.0, 8.0, d)) * step(0.9, reach);
	}
	amount *= mix(1.0, smoothstep(2.6, 4.2, wasser), wiese);     // unter dem Steinstreifen und im Wasser wächst nichts
	if (kind > KLEE && hof < 0.5) {
		// Hohe Karten sind bis zu einen halben Meter breit: nur setzen, wenn der ganze Fußkreis auf Grün liegt
		amount *= 1.0 - smoothstep(0.04, 0.16, hard);
	}
	range *= reach;
	float full = dens * amount;
	float q = d / range;
	float show = full / (1.0 + q * q * q);
	float end = range * 3.2;
	show *= 1.0 - smoothstep(end * 0.75, end, d);
	float grow = smoothstep(0.0, 0.25, 1.0 - rank / max(show, 1e-4));
	vec3 wp = root;
	v_far = smoothstep(0.35, 1.0, d / end);
	if (grow > 0.0) {
		vec2 sz = SIZE[kind] * size;
		// weiter weg stehen weniger, dafür breitere Karten; Blüten würden dabei zu Strichen
		sz.x *= mix(0.9, 1.25, r1) * (kind == KRAUT ? 1.0 : clamp(sqrt(full / max(show, 1e-3)), 1.0, 2.0));
		sz.y *= grow;
		// Die Neigung im Netz (bis 41°) ist für Halme gedacht. Kräuter mit breiten Blättern lägen damit wie umgekippte Tafeln
		vec3 c = VERTEX * vec3(sz.x, sz.y, sz.y * (kind >= KRAUT && kind <= AMPFER ? 0.25 : 1.0));
		float yaw = fract(r1 * 7.13) * TAU;
		vec3 v = vec3(cos(yaw) * c.x - sin(yaw) * c.z, c.y, sin(yaw) * c.x + cos(yaw) * c.z);
		wp += mat3(MODEL_MATRIX) * v;
		// Fuß jeder Kartenecke auf den Boden: sonst schweben breite Karten am Hang
		wp.y += hof > 0.5 ? -0.008 : (ground(wp.xz) - root.y) * (1.0 - UV.y * 0.3) - 0.008;
		float hh = v.y;
		float fx = clamp(hh * 1.6, 0.0, 1.0) * (1.0 - UV.y) * (kind == NESSEL ? 0.5 : 1.0);
		vec3 w = veg_wind(vec3(root.x, root.y, root.z), wp, hh * 6.0, fx, r1, TIME);
		wp += w * vec3(1.0, 0.4, 1.0);
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
	float e = 1.0;
	vec3 gn = normalize(vec3(ground(root.xz - vec2(e, 0.0)) - ground(root.xz + vec2(e, 0.0)), 2.0 * e, ground(root.xz - vec2(0.0, e)) - ground(root.xz + vec2(0.0, e))));
	gn = hof > 0.5 ? vec3(0.0, 1.0, 0.0) : gn;
	vec3 cn = mat3(MODEL_MATRIX) * NORMAL;
	v_n = (VIEW_MATRIX * vec4(normalize(gn + cn * (kind <= KLEE ? 0.22 : mix(0.5, 0.22, nahe)) * (1.0 - v_far)), 0.0)).xyz;
	v_kind = float(kind);
	v_lawn = kind <= KLEE ? 1.0 : nahe;

	// mittlere Bodenfarbe mit denselben großräumigen Änderungen wie im Geländeshader
	float gm = clamp((n90 - 0.5) * 5.0 + (n21 - 0.5) * 3.0 + 0.5, 0.0, 1.0);
	vec3 g = mix(textureLod(albedo_arr, vec3(0.5, 0.5, 6.0), 12.0).rgb, textureLod(albedo_arr, vec3(0.5, 0.5, 7.0), 12.0).rgb, max(gm, tall));
	float dry = smoothstep(0.5, 0.75, n4 * 0.45 + n21 * 0.55);
	g = mix(g, g * vec3(1.35, 1.12, 0.95), dry * 0.55);
	g *= mix(0.72, 1.06, n4) * mix(0.82, 1.04, n90);
	g = mix(vec3(dot(g, vec3(0.2126, 0.7152, 0.0722))), g, 0.86);
	// Rot zu Grün lag im Spiel bei 0,92 bis 1,05, auf Dresdner Sommerfotos bei 0,70 bis 0,89. Gleicher Faktor wie in terrain.gdshader
	g *= vec3(0.88, 1.02, 0.95);
	vec3 oc3 = textureLod(ortho, huv, 3.0).rgb;
	float l3 = dot(oc3, vec3(0.2126, 0.7152, 0.0722));
	float l7 = dot(textureLod(ortho, huv, 7.0).rgb, vec3(0.2126, 0.7152, 0.0722)) + 0.001;
	g *= mix(vec3(1.0), clamp(oc3 / max(l3, 0.02), vec3(0.75), vec3(1.3)), 0.3) * mix(1.0, clamp(l3 / l7, 0.85, 1.2), 0.5);
	if (hof > 0.5) {
		// das Luftbild zeigt hier eine Baustelle: Farbe des Zierrasens wie in rasenfeld.gdshader
		g = textureLod(albedo_arr, vec3(0.5, 0.5, 6.0), 12.0).rgb * 0.92 * mix(0.84, 1.0, n4) * mix(0.90, 1.02, n21) * vec3(1.04, 0.96, 1.29);
	}
	v_ground = g;
	// die Bodenschicht zeigt alte Halme, darüber steht frischer Aufwuchs; im kurzen Rasen schimmern die alten durch
	v_fresh = mix(vec3(1.0), vec3(0.86, 0.98, 0.94), max(tall, 0.45 * (1.0 - 0.6 * dry)));
	v_tint = mix(vec3(0.90, 0.97, 1.02), vec3(1.08, 1.03, 0.97), r2) * mix(0.88, 1.12, r3);
}

void fragment() {
	vec4 c = texture(grass_col, vec3(UV, v_kind));
	if (c.a < 0.5) {
		discard;
	}
	// Zeichnung der Halme auf die Bodenfarbe beziehen; Blüten und Rispen behalten ihre eigene
	vec3 rel = c.rgb / MEAN[int(v_kind + 0.5)];
	float rl = dot(rel, vec3(0.2126, 0.7152, 0.0722));
	rel = mix(vec3(rl), rel, 0.4);                               // dürre Spitzen dämpfen, sonst kippt die Fläche ins Gelbe
	vec3 green = mix(rel, vec3(1.0), 0.35 * v_lawn) * v_ground * v_fresh;
	float own = v_kind > 4.5 ? 1.0 : smoothstep(0.05, 0.16, max(c.r - c.g * 0.92, c.b - c.g * 0.6));
	// Blüten etwas zurücknehmen (sonst weiße Punkte), das dunkle Kraut im Wald aufhellen
	vec3 self_col = c.rgb * (v_kind < 4.5 ? 0.8 : (v_kind < 5.5 ? 1.55 : 1.15));
	// Nachts sind die Blüten geschlossen: Offene weiße Blätter wären viermal so hell wie ein Weg und stünden als Punkte im Dunkeln
	self_col = mix(self_col, v_ground, (v_kind < 4.5 ? own : 0.0) * night * 0.9);
	vec3 a = mix(green, self_col, own) * mix(v_tint, vec3(1.0), own * 0.6);
	float up = 1.0 - UV.y;
	a = mix(a, v_ground * 1.05, v_far * 0.75 * (1.0 - own * 0.5));
	ALBEDO = a * mix(1.0, 0.75, wetness);
	NORMAL = normalize(v_n);
	AO = mix(mix(mix(0.30, 0.72, v_lawn), 1.0, smoothstep(0.0, 0.75, up)), 0.95, v_far);
	AO_LIGHT_AFFECT = 0.7;
	ROUGHNESS = mix(0.72, 0.45, wetness);
	SPECULAR = 0.22 * up;
}

void light() {
	// Halme lassen weniger Licht durch als Laub; das Durchlicht bleibt grün
	float thin = mix(0.55, 0.22, v_lawn) * (1.0 - v_far * 0.7) * veg_trans(LIGHT_IS_DIRECTIONAL);
	float ndl = dot(NORMAL, LIGHT);
	float glow = pow(max(clamp(-dot(VIEW, LIGHT), 0.0, 1.0), 0.0), 4.0);
	float through = clamp(0.35 - ndl * 0.55, 0.0, 1.0) * 0.42 + glow * 0.75;
	vec3 lc = LIGHT_COLOR * ATTENUATION * 0.31831;
	DIFFUSE_LIGHT += lc * (vec3(clamp((ndl + 0.18) / 1.39, 0.0, 1.0)) + vec3(0.92, 1.06, 0.62) * through * thin);
	vec3 h = normalize(LIGHT + VIEW);
	SPECULAR_LIGHT += lc * pow(max(clamp(dot(NORMAL, h), 0.0, 1.0), 0.0), 22.0) * 0.026 * clamp(ndl * 3.0 + 0.3, 0.0, 1.0);
}
