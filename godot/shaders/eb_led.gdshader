shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled, shadows_disabled;

// Lichtleiste unter dem Handlauf: tagsüber matte Abdeckung, nachts warmweiß
global uniform float night;
uniform vec3 lamp : source_color = vec3(1.0, 0.86, 0.66);
uniform float power = 5.0;

void fragment() {
	ALBEDO = vec3(0.55);
	ROUGHNESS = 0.3;
	EMISSION = lamp * power * night;
}
