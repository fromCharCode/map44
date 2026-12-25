shader_type spatial;
render_mode cull_disabled;
// Baumscheibe (scripts/baumscheiben.gd): Einfassung und Füllung auf einem Einheitsrechteck, x = in Richtung der Reihe, z = weg von der
// Fahrbahn. INSTANCE_CUSTOM: x = Füllung (0 Erde, 1 Bewuchs, 2 Gitterrost) + 0,9 * Zufall, yz = Ort des Stamms in Metern ab der Mitte,
// w = Stammhalbmesser. Bodenschichten wie in terrain.gdshader.

global uniform float wetness;

uniform sampler2D splat2 : filter_linear, repeat_disable;                 // B Gehwegart
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float world_size = 2000.0;
uniform vec2 tile_center = vec2(0.0);
uniform float tile_m[16];

varying vec2 ort;                   // Meter ab der Mitte
varying flat vec2 halb;             // halbe Maße in Metern
varying flat float rahmen;          // Breite der Einfassung
varying flat float art;
varying flat float zufall;
varying flat vec3 stamm;            // Ort und Halbmesser
varying flat float beton;
varying flat vec3 achse_x;
varying flat vec3 achse_z;
varying float teil;                 // 0 bis 1 Einfassung, 2 Füllung
varying vec3 wpos;

void vertex() {
	art = floor(INSTANCE_CUSTOM.x);
	zufall = fract(INSTANCE_CUSTOM.x) / 0.9;
	stamm = INSTANCE_CUSTOM.yzw;
	achse_x = normalize(MODEL_MATRIX[0].xyz);
	achse_z = normalize(MODEL_MATRIX[2].xyz);
	halb = 0.5 * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
	vec2 huv = (MODEL_MATRIX[3].xz - tile_center + world_size * 0.5) / world_size;
	beton = step(0.3, textureLod(splat2, huv, 0.0).b);
	// Granitkleinpflaster zweireihig, Tiefbord aus Beton oder Winkelrahmen des Rosts
	rahmen = art > 1.5 ? 0.05 : (beton > 0.5 ? 0.08 : 0.20);
	float hoch = art > 1.5 ? 0.022 : (beton > 0.5 ? 0.050 : 0.040);
	float innen = art > 1.5 ? 0.020 : 0.018;
	teil = UV2.y;
	ort = sign(VERTEX.xz) * (halb - rahmen * UV2.x);
	vec3 p = vec3(ort.x / (2.0 * halb.x), 0.0, ort.y / (2.0 * halb.y));
	p.y = UV2.y < 0.5 ? -0.06 : (UV2.y < 1.5 ? hoch : innen);
	vec3 wp = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	// wie Rinne und Flicken in terrain.gdshader: entlang des Sehstrahls zum Auge rücken, sonst flimmert die Fläche in der Ferne
	vec3 to = CAMERA_POSITION_WORLD - wp;
	wp += to * clamp(0.0012 + 0.004 / max(length(to), 1.0), 0.0, 0.006);
	wpos = wp;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
}

float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }

// Ein Stein oder Bordstück: q = Lage in Steinmaßen, liefert Fuge (0 Stein, 1 Fuge) und Neigung der gewölbten Oberfläche
float stein(vec2 q, vec2 fuge, vec2 fw, out vec2 neigung) {
	vec2 f = fract(q);
	vec2 r = min(f, 1.0 - f);
	vec2 j = 1.0 - smoothstep(fuge * 0.5 - fw * 0.5, fuge + fw, r);
	neigung = (step(0.5, f) * 2.0 - 1.0) * (1.0 - smoothstep(vec2(0.0), vec2(0.22), r));
	return max(j.x, j.y);
}

void fragment() {
	vec2 w = wpos.xz;
	vec2 dx = dFdx(w);
	vec2 dy = dFdy(w);
	vec2 fw = max(fwidth(ort), vec2(1e-4));
	float px = max(fw.x, fw.y);
	float n1 = texture(noise_tex, w * 0.23).r;
	float n2 = texture(noise_tex, w * 0.9 + 0.37).r;
	float n3 = texture(noise_tex, w * 3.7 + 0.11).r;
	vec3 c;
	vec2 g = vec2(0.0);                 // Neigung in Richtung achse_x und achse_z
	float rauh = 0.9;
	float ao = 1.0;
	float metall = 0.0;
	vec2 rand = halb - abs(ort);        // Abstand von den Außenkanten
	if (teil < 1.95 && min(rand.x, rand.y) < rahmen + 0.002 && art < 1.5) {
		bool laengs = rand.y < rand.x;
		float u = laengs ? ort.x : ort.y;
		float v = laengs ? rand.y : rand.x;
		float seite = laengs ? (ort.y > 0.0 ? 1.0 : 2.0) : (ort.x > 0.0 ? 3.0 : 4.0);
		vec2 nei;
		if (beton < 0.5) {
			// zwei Reihen Kleinpflaster, 9 bis 11 cm, von Hand gesetzt
			float reihe = floor(v / 0.10);
			float uu = u / 0.105 + reihe * 0.47 + seite * 3.3 + 0.10 * sin(u * 23.0 + reihe * 2.0);
			float id = floor(uu) * 1.7 + reihe * 31.0 + seite * 77.0 + zufall * 13.0;
			float j = stein(vec2(uu, v / 0.10), vec2(0.10), fw.xx / 0.10, nei);
			vec3 k = textureGrad(albedo_arr, vec3(w + h1(id) * 3.0, 14.0), dx, dy).rgb;
			c = k * mix(0.55, 1.15, h1(id)) * mix(vec3(1.0), vec3(1.06, 0.98, 0.90), h1(id + 5.0));
			c = mix(c, vec3(0.045, 0.038, 0.028) * (0.7 + 0.6 * n3), j);
			nei *= (1.0 - j) * 0.55 * clamp(1.0 - px / 0.03, 0.0, 1.0);
			rauh = mix(0.72, 0.95, j);
			ao = 1.0 - 0.45 * j;
		} else {
			// Tiefbord aus Beton, Stücke von 1 m
			float j = 1.0 - smoothstep(0.003, 0.007 + px, abs(fract(u + seite * 0.31) - 0.5));
			c = vec3(0.27, 0.262, 0.245) * mix(0.72, 1.08, n1) * mix(0.90, 1.08, n3);
			c = mix(c, vec3(0.06, 0.055, 0.045), j);
			nei = vec2(0.0, (v < 0.012 ? -0.6 : (v > rahmen - 0.012 ? 0.6 : 0.0)) * clamp(1.0 - px / 0.02, 0.0, 1.0));
			rauh = 0.88;
		}
		// Moos und Schmutz in der Fuge zur Erde
		float schmutz = smoothstep(rahmen * 0.45, rahmen, v) * smoothstep(0.35, 0.65, n2);
		c = mix(c, vec3(0.055, 0.062, 0.026), schmutz * 0.65);
		g = laengs ? vec2(nei.x, -nei.y * sign(ort.y)) : vec2(-nei.y * sign(ort.x), nei.x);
	} else {
		// Erde mit Laub: Waldboden und offene Erde wechseln, Moos am Rand und im Schatten des Stamms
		vec3 wb = vec3(w / tile_m[8], 8.0);
		vec3 er = vec3(w / tile_m[9] + 0.3, 9.0);
		vec3 a8 = textureGrad(albedo_arr, wb, dx / tile_m[8], dy / tile_m[8]).rgb;
		vec3 a9 = textureGrad(albedo_arr, er, dx / tile_m[9], dy / tile_m[9]).rgb;
		vec2 h8 = textureGrad(rh_arr, wb, dx / tile_m[8], dy / tile_m[8]).rg;
		vec2 h9 = textureGrad(rh_arr, er, dx / tile_m[9], dy / tile_m[9]).rg;
		vec2 k8 = textureGrad(normal_arr, wb, dx / tile_m[8], dy / tile_m[8]).xy * 2.0 - 1.0;
		vec2 k9 = textureGrad(normal_arr, er, dx / tile_m[9], dy / tile_m[9]).xy * 2.0 - 1.0;
		float laub = clamp((n1 - 0.5) * 3.0 + (zufall - 0.35) * 1.2 + (h8.y - h9.y) * 0.9 + 0.5, 0.0, 1.0);
		c = mix(a9 * vec3(0.42, 0.38, 0.34), a8 * vec3(0.80, 0.74, 0.66), laub);
		vec2 nw = mix(k9, k8, laub);
		rauh = 0.95;
		float r = length(ort - stamm.xy) - stamm.z;
		float innen = min(rand.x, rand.y) - rahmen;
		float moos = smoothstep(0.50, 0.68, n2 * 0.55 + n1 * 0.25 + 0.30 * (1.0 - smoothstep(0.0, 0.28, min(innen, r))));
		if (art > 0.5 && art < 1.5) {
			moos = max(moos, smoothstep(0.38, 0.58, n1 * 0.6 + n2 * 0.4));
		}
		vec3 ra = textureGrad(albedo_arr, vec3(w / tile_m[6], 6.0), dx / tile_m[6], dy / tile_m[6]).rgb;
		c = mix(c, art > 0.5 && art < 1.5 ? ra * vec3(0.95, 0.92, 0.80) : vec3(0.050, 0.064, 0.022) * (0.6 + 0.9 * n3), moos * 0.85);
		// am Stamm und in der Innenkante der Einfassung liegt Schatten
		ao = mix(0.55, 1.0, smoothstep(0.0, 0.14, innen)) * mix(0.60, 1.0, smoothstep(0.0, 0.25, r));
		vec3 nn = vec3(nw.x, 0.0, -nw.y);
		g = -vec2(dot(nn, achse_x), dot(nn, achse_z)) * 0.8;
		if (art > 1.5) {
			// Gusseiserner Rost: Ringe um den Stamm, acht Rippen, Winkelrahmen; darunter liegt die Erde 4 cm tiefer
			vec2 q = ort - stamm.xy;
			float rr = length(q);
			float loch = stamm.z + 0.14;
			float ring = abs(fract((rr - loch) / 0.045) - 0.5) * 0.045;        // 0 = Mitte des Spalts
			float eisen = smoothstep(0.009 - px * 0.5, 0.009 + px * 0.5, ring);
			float wi = atan(q.y, q.x) / 0.7853982;
			float rippe = abs(fract(wi + 0.5) - 0.5) * 0.7853982 * rr;
			eisen = max(eisen, 1.0 - smoothstep(0.014 - px * 0.5, 0.014 + px * 0.5, rippe));
			eisen = max(eisen, 1.0 - smoothstep(0.050 - px * 0.5, 0.050 + px * 0.5, min(rand.x, rand.y)));
			eisen *= smoothstep(loch - px * 0.5, loch + px * 0.5, rr);
			// weit weg mittelt sich das Muster: 60 % Eisen
			eisen = mix(eisen, rr > loch ? 0.6 : 0.0, smoothstep(0.012, 0.035, px));
			vec3 guss = mix(vec3(0.040, 0.038, 0.036), vec3(0.105, 0.052, 0.024), smoothstep(0.42, 0.70, n2) * 0.7) * mix(0.8, 1.15, n3);
			float naht = 1.0 - smoothstep(0.002, 0.004 + px, abs(q.x));       // zwei Hälften
			guss *= 1.0 - 0.6 * naht;
			c = mix(c * (rr > loch ? 0.30 : 0.8), guss, eisen);
			g = mix(g, vec2(0.0), eisen);
			rauh = mix(rauh, 0.55, eisen);
			metall = 0.35 * eisen;
			ao = mix(ao * (rr > loch ? 0.5 : 1.0), 1.0, eisen);
		}
	}
	vec3 oben = normalize(cross(achse_z, achse_x));
	vec3 n = normalize(oben - achse_x * g.x - achse_z * g.y);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = c * mix(1.0, 0.62, wetness);
	ROUGHNESS = mix(rauh, 0.42, wetness * 0.8);
	METALLIC = metall;
	SPECULAR = 0.35;
	AO = ao;
	AO_LIGHT_AFFECT = 0.4;
}
