shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Scheiben der Schutzwände: leicht blaugrün, feine waagerechte Linien als Vogelschutz, unten Spritzschmutz.
// UV in Metern (x längs, y über der Kappe). wired: Drahtglas mit quadratischem Netz statt der Linien.

global uniform float wetness;
uniform vec3 tint : source_color = vec3(0.50, 0.66, 0.70);
uniform float body = 0.13;
uniform float dirt = 0.5;
uniform bool wired = false;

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

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float px = max(length(vec2(dFdx(UV.y), dFdy(UV.y))), 1e-4);
	// Linien 2 mm alle 28 mm, in der Ferne ihr Mittelwert
	float y = (fract(UV.y / 0.028) - 0.5) * 0.028;
	float ln = mix(1.0 - smoothstep(0.0008, 0.0012 + px * 0.5, abs(y)), 0.07, clamp(px / 0.014, 0.0, 1.0));
	if (wired) {
		// Draht 0,8 mm im Raster von 50 mm in beiden Richtungen
		float pxx = max(length(vec2(dFdx(UV.x), dFdy(UV.x))), 1e-4);
		vec2 q = abs((fract(UV / 0.05) - 0.5) * 0.05);
		vec2 l = vec2(1.0 - smoothstep(0.0004, 0.0008 + pxx * 0.5, q.x), 1.0 - smoothstep(0.0004, 0.0008 + px * 0.5, q.y));
		l = mix(l, vec2(0.022), clamp(vec2(pxx, px) / 0.025, 0.0, 1.0)) * clamp(0.0016 / vec2(pxx, px) + 0.25, 0.0, 1.0);
		ln = max(l.x, l.y);
	}
	float nv = clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
	float fr = pow(max(1.0 - nv, 0.0), 4.0);
	float n = vnoise(vec2(wpos.x + wpos.z, UV.y) * vec2(2.3, 1.4));
	float run = vnoise(vec2((wpos.x + wpos.z) * 9.0, UV.y * 0.7));
	float d = dirt * (exp(-(UV.y - 0.12) * 3.2) * 0.55 + smoothstep(0.55, 0.9, run) * 0.16 + n * 0.06);
	ALBEDO = mix(mix(tint * 0.55, vec3(0.34, 0.37, 0.38), ln), vec3(0.24, 0.225, 0.19), clamp(d * 1.5, 0.0, 1.0));
	ALPHA = clamp(body + ln * 0.42 + d * 0.55 + fr * 0.45, 0.0, 0.92);
	ROUGHNESS = mix(0.05, 0.6, clamp(d * 1.4, 0.0, 1.0)) * mix(1.0, 0.7, wetness);
	SPECULAR = 0.6;
	METALLIC = 0.0;
}
