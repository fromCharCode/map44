shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Steinsatz am Böschungsfuß: Bruchsteine in Lagen, Gras und Moos in den Fugen, oben vom Bewuchs überwachsen.
// UV = (Meter längs, Meter hangauf), UV2 = (Höhe über dem Fuß, Höhe des Steinsatzes; -1 = nur bewachsener Boden).

global uniform float wetness;

uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;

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

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 q = UV;
	float px = max(length(fwidth(q)), 1e-4);
	float n1 = vnoise(wpos.xz * 0.45);
	float n2 = vnoise(q * 2.1 + 7.0);
	float n3 = vnoise(q * 9.0);
	bool soil = UV2.y < 0.0;
	// Bewuchs von oben: unregelmäßiger Saum, darunter einzelne Polster
	float rim = soil ? 1.0 : smoothstep(-0.42, 0.02, UV2.x - UV2.y + (n1 * 0.55 + n2 * 0.45 - 0.5) * 1.1);
	if (!soil && UV2.x > UV2.y + 0.30 * n2) {
		discard;
	}
	// Lagen von 19 bis 25 cm, Steine 30 bis 55 cm lang
	float row = floor(q.y / 0.22);
	float len = mix(0.30, 0.55, hash21(vec2(row, 3.0)));
	float u = q.x / len + hash21(vec2(row, 11.0));
	u += 0.22 * sin(floor(u) * 2.4 + row);
	vec2 id = vec2(floor(u), row);
	vec2 e = min(fract(vec2(u, q.y / 0.22)), 1.0 - fract(vec2(u, q.y / 0.22))) * vec2(len, 0.22);
	float rnd = hash21(id);
	float gap = 0.010 + 0.012 * hash21(id + 5.0);
	float joint = 1.0 - smoothstep(gap, gap + 0.016 + px, min(e.x, e.y) + (n3 - 0.5) * 0.016);
	joint = mix(joint, 0.20, smoothstep(0.05, 0.20, px));
	vec2 tq = q * 0.45 + vec2(rnd, hash21(id + 9.0));
	float g = dot(texture(face_albedo, tq).rgb, vec3(0.5, 0.9, 1.1));
	vec2 nt = texture(face_normal, tq).rg * 2.0 - 1.0;
	vec3 st = mix(vec3(0.125, 0.115, 0.100), vec3(0.265, 0.230, 0.180), rnd) * clamp(g, 0.45, 1.5);
	st = rnd > 0.93 ? st * vec3(1.15, 0.86, 0.74) : st;
	// Flechten und Regenfahnen auf den Köpfen
	st = mix(st, vec3(0.20, 0.205, 0.165), smoothstep(0.62, 0.85, n3 * 0.5 + n2 * 0.5) * 0.35);
	vec3 moss = mix(vec3(0.040, 0.052, 0.018), vec3(0.085, 0.110, 0.034), n3 * 0.6 + n2 * 0.4);
	vec3 col = mix(st, mix(vec3(0.045, 0.042, 0.030), moss, smoothstep(0.35, 0.65, n1)), joint * 0.9);
	float grown = max(rim, smoothstep(0.62, 0.74, n1 * 0.55 + n2 * 0.45) * 0.85);
	grown = clamp(grown + joint * grown, 0.0, 1.0);
	col = mix(col, moss, grown);
	// am Fuß Schlamm und Schatten der Stauden
	col *= soil ? 1.0 : mix(0.62, 1.0, smoothstep(-0.05, 0.40, UV2.x));
	float wet = wetness * 0.8;
	ALBEDO = col * mix(1.0, 0.55, wet);
	ROUGHNESS = mix(mix(0.86, 0.96, grown), 0.42, wet);
	SPECULAR = mix(0.35, 0.5, wet);
	AO = 1.0 - 0.5 * joint * (1.0 - grown);
	AO_LIGHT_AFFECT = 0.3;
	vec3 n = normalize(wn);
	vec3 along = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-5, 0.0, 0.0));
	vec3 rise = cross(n, along);
	vec2 dome = (fract(vec2(u, q.y / 0.22)) - 0.5) * 0.35 * (1.0 - joint);
	vec2 bend = mix(dome + nt * 0.6, vec2(n3 - 0.5, n2 - 0.5) * 0.7, grown) * clamp(0.06 / px, 0.12, 1.0);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + along * bend.x + rise * bend.y), 0.0)).xyz);
}
