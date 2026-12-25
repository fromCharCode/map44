shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Asphalt auf Brückendecks: dieselbe Textur und derselbe Rückwurf wie die Straße davor, dazu Nässe. Das gemeinsame
// Texturmaterial kennt keinen Regen, die Brücken blieben zwischen zwei nassen Straßen trocken. Werte der Nässe wie in
// terrain.gdshader, damit am Übergang keine Kante steht.

global uniform float wetness;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float tile = 2.0;

varying vec3 wpos;
varying vec3 wn;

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

// Ringe der Regentropfen, zwei Lagen
vec2 ripples(vec2 p, float t) {
	vec2 g = vec2(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 q = p * (k == 0 ? 3.1 : 4.7) + float(k) * 17.3;
		vec2 c = floor(q);
		float r0 = hash21(c + float(k) * 7.0);
		float ph = t * (1.1 + 0.5 * r0) + r0 * 7.0;
		vec2 d = fract(q) - (0.3 + 0.4 * vec2(hash21(c + floor(ph)), hash21(c.yx + floor(ph) + 3.0)));
		float l = length(d);
		float a = fract(ph);
		float w = l - a * 0.42;
		g += d / max(l, 0.01) * sin(w * 62.0) * exp(-w * w * 320.0) * (1.0 - a) * step(l, 0.5);
	}
	return g;
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(wn);
	vec3 an = abs(n);
	bool top = an.y > max(an.x, an.z);
	vec2 p = top ? wpos.xz : (an.x > an.z ? wpos.zy : wpos.xy);
	vec2 dx = dFdx(p) / tile;
	vec2 dy = dFdy(p) / tile;
	// zwei Ausschnitte, damit sich Risse und Flecken auf dem langen Deck nicht wiederholen
	float m = smoothstep(0.44, 0.56, vnoise(p * 0.13 + 4.0) * 0.75 + vnoise(p * 0.9) * 0.25);
	vec2 ua = p / tile;
	vec2 ub = ua * 0.93 + vec2(0.37, 0.61);
	vec3 col = mix(textureGrad(albedo_tex, ua, dx, dy).rgb, textureGrad(albedo_tex, ub, dx, dy).rgb, m) * tint;
	vec2 nt = mix(textureGrad(normal_tex, ua, dx, dy).rg, textureGrad(normal_tex, ub, dx, dy).rg, m) * 2.0 - 1.0;
	float rough = mix(textureGrad(rough_tex, ua, dx, dy).r, textureGrad(rough_tex, ub, dx, dy).r, m);
	float dist = length(VERTEX);
	if (wetness > 0.01) {
		float n21 = vnoise(p * 0.21);
		float n4 = vnoise(p * 1.7 + 11.0);
		float dry_at = 0.35 + 0.5 * (n4 - 0.5) + 0.4 * (n21 - 0.5);
		float film = smoothstep(dry_at - 0.3, dry_at + 0.25, wetness * 1.15);
		col *= 1.0 - mix(0.38, 0.70, clamp(rough * 1.3 - 0.25, 0.0, 1.0)) * film;
		rough = mix(rough, 0.36, film);
		float lvl = (n21 - 0.5) * 1.3 + (n4 - 0.5) * 0.22 - (1.0 - an.y) * 9.0;
		float th = mix(0.60, 0.27, smoothstep(0.25, 1.0, wetness));
		float rim = smoothstep(th - 0.20, th + 0.01, lvl);
		float pud = smoothstep(th - max(0.012, fwidth(lvl)), th + max(0.03, fwidth(lvl)), lvl);
		col *= (1.0 - 0.14 * rim) * (1.0 - 0.10 * pud);
		rough = mix(mix(rough, 0.17, rim * rim * 0.85), 0.02, pud);
		nt *= (1.0 - 0.65 * rim) * (1.0 - pud);
		if (top && dist < 22.0 && wetness > 0.85) {
			nt += ripples(p, TIME) * smoothstep(0.85, 1.0, wetness) * (1.0 - smoothstep(10.0, 22.0, dist)) * (0.05 + 0.20 * pud);
		}
	}
	nt *= 1.0 - 0.6 * smoothstep(20.0, 120.0, dist);
	vec3 t = top ? vec3(1.0, 0.0, 0.0) : (an.x > an.z ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0));
	t = normalize(t - n * dot(n, t));
	vec3 b = top ? cross(t, n) : vec3(0.0, 1.0, 0.0);
	ALBEDO = col;
	ROUGHNESS = clamp(rough, 0.02, 1.0);
	SPECULAR = 0.27;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + t * nt.x + b * nt.y), 0.0)).xyz);
}
