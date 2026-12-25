shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Fahrbahnbelag auf den Elbbrücken: dieselben Schichten, Bauabschnitte, Risse und Pfützen wie die Straße davor
// (terrain.gdshader), in Weltkoordinaten gerechnet. Am Deckende laufen Körnung, Ton und Nässe deshalb ohne Kante weiter.
// Texturen setzt elb_bridges.gd aus dem Gelände. COLOR.r = Verdeckung.

global uniform float wetness;

uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;      // R Rauheit, G Höhe
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 tile_m = vec3(2.2, 1.6, 8.0);         // Kachelgröße: Asphalt fein, Asphalt grob, Schäden
uniform float tone = 1.0;                          // Ton gegenüber der Straße, nur wo Fotos frischen Belag zeigen
uniform int detail = 2;                            // Grafikstufe
uniform int stone = -1;                            // Pflasterschicht statt Asphalt (10 Betonplatten, 12 Mosaikpflaster, wie auf den Gehwegen)
uniform vec2 stone_dir = vec2(1.0, 0.0);           // Laufrichtung der Platten
uniform float stone_m = 3.4;                       // deren Kachelgröße

varying vec3 wpos;
varying vec3 w_n;

struct Layer {
	vec3 a;
	vec2 n;
	float r;
	float h;
};

const mat2 ROT = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8));

float hash1(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

Layer lay_uv(int i, vec2 uv, vec2 dx, vec2 dy) {
	Layer L;
	vec3 c = vec3(uv, float(i));
	L.a = textureGrad(albedo_arr, c, dx, dy).rgb;
	L.n = textureGrad(normal_arr, c, dx, dy).xy * 2.0 - 1.0;
	vec2 rh = textureGrad(rh_arr, c, dx, dy).rg;
	L.r = rh.x;
	L.h = rh.y;
	return L;
}

Layer mixed(Layer a, Layer b, float w) {
	a.a = mix(a.a, b.a, w);
	a.n = mix(a.n, b.n, w);
	a.r = mix(a.r, b.r, w);
	a.h = mix(a.h, b.h, w);
	return a;
}

// halbe Fläche gedreht und versetzt lesen, Übergang entlang der Körnerhöhe (wie lay_r im Geländeshader)
Layer lay_r(int i, vec2 p, vec2 dx, vec2 dy, float k) {
	float t = 1.0 / (i == 0 ? tile_m.x : tile_m.y);
	if (k < 0.02) { return lay_uv(i, p * t, dx * t, dy * t); }
	vec2 q = ROT * p + vec2(3.7, 1.3);
	Layer B = lay_uv(i, q * t, ROT * dx * t, ROT * dy * t);
	B.n = transpose(ROT) * (B.n * vec2(1.0, -1.0)) * vec2(1.0, -1.0);
	if (k > 0.98) { return B; }
	Layer A = lay_uv(i, p * t, dx * t, dy * t);
	return mixed(A, B, clamp((k - 0.5) * 3.0 + (B.h - A.h) * 0.8 + 0.5, 0.0, 1.0));
}

vec2 ripples(vec2 p, float t) {
	vec2 g = vec2(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 q = p * (k == 0 ? 3.1 : 4.7) + float(k) * 17.3;
		vec2 c = floor(q);
		float r0 = hash1(c + float(k) * 7.0);
		float ph = t * (1.1 + 0.5 * r0) + r0 * 7.0;
		vec2 d = fract(q) - 0.3 - 0.4 * vec2(hash1(c + floor(ph)), hash1(c.yx + floor(ph) + 3.0));
		float l = length(d);
		float a = fract(ph);
		float w = l - a * 0.42;
		g += d / max(l, 0.01) * sin(w * 62.0) * exp(-w * w * 320.0) * (1.0 - a) * step(l, 0.5);
	}
	return g;
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_n = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

void fragment() {
	vec2 p = wpos.xz;
	vec2 dx = dFdx(p);
	vec2 dy = dFdy(p);
	float dist = -VERTEX.z;
	vec3 hn = normalize(w_n);
	float n90 = texture(noise_tex, p * 0.011).r;
	float n21 = texture(noise_tex, p * 0.047 + 0.3).r;
	float n4 = texture(noise_tex, p * 0.23 + 0.71).r;
	float k = smoothstep(0.44, 0.56, n21);
	float wsel = clamp((n90 - 0.52) * 14.0 + (n4 - 0.5) * 2.0 + 0.5, 0.0, 1.0);
	Layer L;
	if (stone >= 0) {
		mat2 M = mat2(vec2(stone_dir.x, -stone_dir.y), vec2(stone_dir.y, stone_dir.x)) / stone_m;
		L = lay_uv(stone, M * p, M * dx, M * dy);
		L.n = transpose(M) * stone_m * (L.n * vec2(1.0, -1.0)) * vec2(1.0, -1.0);
		L.a *= mix(0.66, 0.92, n21) * mix(0.90, 1.05, n4);        // Ton wie der Gehweg im Geländeshader
	}
	else if (wsel < 0.02) { L = lay_r(0, p, dx, dy, k); }
	else if (wsel > 0.98) { L = lay_r(1, p, dx, dy, k); }
	else { L = mixed(lay_r(0, p, dx, dy, k), lay_r(1, p, dx, dy, k), wsel); }
	if (stone < 0) { L.a *= tone * mix(0.80, 0.93, smoothstep(0.25, 0.75, n21)) * mix(0.98, 1.02, n4); }
	if (stone < 0 && dist < 70.0) {
		// Brückenbelag reißt seltener als die Straße: halbe Stärke
		vec3 D = textureGrad(albedo_arr, vec3(p / tile_m.z, 13.0), dx / tile_m.z, dy / tile_m.z).rgb;
		vec2 Dn = textureGrad(normal_arr, vec3(p / tile_m.z, 13.0), dx / tile_m.z, dy / tile_m.z).xy * 2.0 - 1.0;
		float fade = 1.0 - smoothstep(45.0, 70.0, dist);
		float crack = D.r * mix(0.05, 0.45, smoothstep(0.50, 0.60, n90)) * fade;
		L.a *= 1.0 - 0.62 * crack;
		L.a *= 1.0 - 0.13 * D.b * fade;
		L.r = mix(L.r, 0.6, D.b * 0.3 * fade);
		L.n += Dn * crack * 0.8;
		L.h = mix(L.h, 0.1, crack);
	}
	float pud = 0.0;
	if (wetness > 0.01) {
		float por = mix(0.38, 0.70, clamp(L.r * 1.3 - 0.25, 0.0, 1.0));
		float dry_at = 0.35 + 0.35 * (L.h - 0.5) + 0.5 * (n4 - 0.5) + 0.4 * (n21 - 0.5);
		float film = smoothstep(dry_at - 0.3, dry_at + 0.25, wetness * 1.15);
		L.a *= 1.0 - por * film;
		L.r = mix(L.r, 0.36, film);
		// Das Deck hat Gefälle und Abläufe: Pfützen stehen seltener als auf der Straße
		float lvl = (n21 - 0.5) * 1.3 + (n4 - 0.5) * 0.22 - 0.11 + (0.5 - L.h) * 0.035 - (1.0 - hn.y) * 9.0;
		float th = mix(0.60, 0.27, smoothstep(0.25, 1.0, wetness));
		float rim = smoothstep(th - 0.20, th + 0.01, lvl);
		pud = smoothstep(th - max(0.012, fwidth(lvl)), th + max(0.03, fwidth(lvl)), lvl);
		L.a *= 1.0 - 0.14 * rim;
		L.r = mix(L.r, 0.17, rim * rim * 0.85);
		L.n *= 1.0 - 0.65 * rim;
		L.a *= 1.0 - 0.10 * pud;
		L.r = mix(L.r, 0.02, pud);
		L.n *= 1.0 - pud;
		if (detail >= 1 && dist < 22.0 && wetness > 0.85) {
			L.n += ripples(p, TIME) * smoothstep(0.85, 1.0, wetness) * (1.0 - smoothstep(10.0, 22.0, dist)) * (0.05 + 0.20 * pud);
		}
	}
	ALBEDO = L.a;
	vec3 T = normalize(vec3(1.0, 0.0, 0.0) - hn * hn.x);
	vec3 B = cross(hn, T);
	vec2 nn = L.n * (1.0 - 0.6 * smoothstep(20.0, 120.0, dist));
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(T * nn.x + B * nn.y + hn * sqrt(max(0.05, 1.0 - dot(nn, nn)))), 0.0)).xyz);
	ROUGHNESS = clamp(L.r, 0.02, 1.0);
	SPECULAR = 0.27;
	AO = COLOR.r * mix(1.0, clamp(0.35 + L.h * 0.9, 0.0, 1.0), 0.55 * (1.0 - pud));
	AO_LIGHT_AFFECT = 0.25;
}
