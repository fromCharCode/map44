shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert, specular_schlick_ggx;

// Fontäne im Lustgarten: wie landmark_fontaene, aber als feiner Sprühstrahl, durch den man die Palais sieht

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float flut = 0.0;                             // nachts von Unterwasserlampen beleuchtet (Landmarks.set_night)

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float u = dot(wpos.xz, vec2(1.0, 0.63));
	float a = texture(noise_tex, vec2(u * 0.55, wpos.y * 0.09 + TIME * 0.42)).r;
	float b = texture(noise_tex, vec2(u * 1.9 + 0.3, wpos.y * 0.31 + TIME * 1.15)).r;
	float dicht = smoothstep(0.44, 0.86, a * 0.55 + b * 0.55);
	// am Umriss blickt man durch mehr Wasser
	float rand = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	ALPHA = clamp(dicht * (0.24 + 0.34 * rand), 0.0, 0.7);
	ALBEDO = vec3(0.80, 0.85, 0.88);
	ROUGHNESS = 0.25;
	SPECULAR = 0.5;
	BACKLIGHT = vec3(0.45, 0.48, 0.50);
	EMISSION = vec3(1.0, 0.93, 0.80) * flut * 0.010 * dicht;
}
