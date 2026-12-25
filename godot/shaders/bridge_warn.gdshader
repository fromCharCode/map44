shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back, shadows_disabled;

// Warnleuchte einer Baustellenabsperrung: Streulinse mit heller Mitte, Dauerlicht
global uniform float night;
uniform vec3 lamp : source_color = vec3(1.0, 0.05, 0.02);
uniform float power = 4.0;

void fragment() {
	ALBEDO = lamp * 0.35;
	ROUGHNESS = 0.22;
	float face = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	EMISSION = lamp * power * mix(0.35, 1.0, face * face) * mix(1.0, 0.5, night);
}
