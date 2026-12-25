shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Fontänenbecken im Lustgarten: dunkles, fast ruhiges Wasser. Auf den Fotos spiegeln sich die Palais darin, nur um den Strahl laufen Ringe

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.010, 0.014, 0.009);

vec2 neigung(vec2 p) {
	const float e = 0.012;
	float m = texture(noise_tex, p).r;
	return vec2(texture(noise_tex, p + vec2(e, 0.0)).r - m, texture(noise_tex, p + vec2(0.0, e)).r - m) / e;
}

void fragment() {
	// UV sind Meter ab der Beckenmitte, dort steht der Strahl
	float r = length(UV);
	vec2 g = neigung(UV * 0.31 + vec2(TIME * 0.021, TIME * 0.013)) + neigung(UV * 0.83 - vec2(TIME * 0.037, -TIME * 0.025)) * 0.5;
	float d = length(fwidth(UV));
	float nah = 1.0 - smoothstep(0.05, 0.6, d);
	g *= 0.0075 * (1.0 + 2.5 * exp(-r * 0.45)) * nah;
	g += UV / max(r, 0.3) * sin(r * 9.0 - TIME * 5.0) * 0.045 * exp(-r * 0.40) * nah;
	ALBEDO = farbe;
	ROUGHNESS = 0.04 + 0.12 * smoothstep(0.05, 0.6, d);
	SPECULAR = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-g.x, 1.0, -g.y)), 0.0)).xyz);
}
