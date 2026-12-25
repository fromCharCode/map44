shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;
// Ausgelaufenes auf der Straße: Kühlwasser trocknet nass-dunkel mit grünlichem Rand, Öl bleibt schwarz und spiegelnd.
// COLOR.r = Öl 0..1, COLOR.g = Zufall, COLOR.a = Deckung
global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
varying vec3 wpos;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float n = texture(noise_tex, wpos.xz * 1.9 + COLOR.g).r * 0.6 + texture(noise_tex, wpos.xz * 6.3).r * 0.4;
	float r = length(q) + (n - 0.5) * 0.75;
	float k = smoothstep(0.92, 0.74, r);
	float rim = smoothstep(0.55, 0.80, r) * k;
	ALBEDO = mix(vec3(0.030, 0.034, 0.030) + vec3(0.0, 0.016, 0.008) * rim, vec3(0.006, 0.0055, 0.005), COLOR.r);
	// Unter dem Wagen spiegelt sich kein Himmel, die Umgebungskarte weiß davon nichts: Kühlwasser deshalb nur seidig
	ROUGHNESS = mix(0.34, 0.16, COLOR.r) + 0.12 * n;
	SPECULAR = mix(0.22, 0.40, COLOR.r);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALPHA = k * COLOR.a * mix(0.62, 0.90, COLOR.r) * (1.0 - 0.55 * wetness * (1.0 - COLOR.r));
}
