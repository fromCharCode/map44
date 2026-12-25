shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Wasserspiegel der Brunnenbecken: flaches, grünlich dunkles Wasser, das die Fontäne in Unruhe hält

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.026, 0.050, 0.043);

vec2 neigung(vec2 p) {
	const float e = 0.012;
	float m = texture(noise_tex, p).r;
	return vec2(texture(noise_tex, p + vec2(e, 0.0)).r - m, texture(noise_tex, p + vec2(0.0, e)).r - m) / e;
}

void fragment() {
	vec2 g = neigung(UV * 0.21 + vec2(TIME * 0.031, TIME * 0.017)) + neigung(UV * 0.47 - vec2(TIME * 0.043, -TIME * 0.029)) * 0.6;
	float d = length(fwidth(UV));
	g *= 0.030 * (1.0 - smoothstep(0.05, 0.6, d));
	ALBEDO = farbe;
	ROUGHNESS = 0.05 + 0.20 * smoothstep(0.05, 0.6, d);
	SPECULAR = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-g.x, 1.0, -g.y)), 0.0)).xyz);
}
