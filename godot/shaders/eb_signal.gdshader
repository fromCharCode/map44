shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Fahrstreifensignale der Waldschlößchenbrücke: LED-Punkte bilden grünen Pfeil (0), rotes Kreuz (1) oder die Anzeige
// „50“ im roten Ring (2) auf schwarzem Feld
uniform int sign_kind = 0;
uniform vec3 lamp : source_color = vec3(0.1, 1.0, 0.45);
uniform float power = 5.0;
global uniform float night;

float seg(vec2 p, vec2 a, vec2 b) {
	vec2 q = b - a;
	return length(p - a - q * clamp(dot(p - a, q) / dot(q, q), 0.0, 1.0));
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float n = 26.0;
	vec2 c = (floor(UV * n) + 0.5) / n * 2.0 - 1.0;
	float px = max(length(dFdx(UV)), length(dFdy(UV))) * n;
	float soft = clamp(px * 0.8, 0.0, 1.0);
	vec2 q = mix(c, p, soft);
	float d;
	vec3 tone = lamp;
	if (sign_kind == 2) {
		vec2 a = q - vec2(-0.24, 0.0);
		float five = min(min(seg(a, vec2(0.14, -0.30), vec2(-0.14, -0.30)), seg(a, vec2(-0.14, -0.30), vec2(-0.14, -0.04))),
			min(seg(a, vec2(-0.14, -0.04), vec2(0.10, -0.04)), min(seg(a, vec2(0.15, 0.03), vec2(0.15, 0.24)), seg(a, vec2(0.10, 0.30), vec2(-0.14, 0.30)))));
		vec2 z = q - vec2(0.24, 0.0);
		float zero = abs(length(z * vec2(1.0, 0.52)) - 0.16);
		float ring = abs(length(q) - 0.80);
		d = min(min(five, zero) + 0.045, ring);
		tone = ring < 0.16 ? vec3(1.0, 0.05, 0.03) : vec3(1.0, 0.95, 0.85);
	} else if (sign_kind == 1) {
		d = min(seg(q, vec2(-0.62), vec2(0.62)), seg(q, vec2(-0.62, 0.62), vec2(0.62, -0.62)));
	} else {
		d = min(seg(q, vec2(0.0, -0.66), vec2(0.0, 0.62)), min(seg(q, vec2(0.0, 0.66), vec2(-0.48, 0.14)), seg(q, vec2(0.0, 0.66), vec2(0.48, 0.14))));
	}
	float on = 1.0 - smoothstep(0.10, 0.13 + px * 0.08, d);
	float dot_m = 1.0 - smoothstep(0.30, 0.42, length(fract(UV * n) - 0.5));
	on *= mix(dot_m, 0.42, soft);
	ALBEDO = vec3(0.012);
	ROUGHNESS = 0.45;
	EMISSION = tone * on * power * mix(1.0, 0.45, night);
}
