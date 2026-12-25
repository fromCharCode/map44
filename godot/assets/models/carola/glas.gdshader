shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Opalglaskugeln und Glühkörper der Gaslaternen: tags milchig, nachts leuchtend (globale Variable night)
global uniform float night;
uniform vec3 lamp : source_color = vec3(1.0, 0.80, 0.52);
uniform float power = 1.6;

void fragment() {
	float rand = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = vec3(0.72, 0.70, 0.64);
	ROUGHNESS = 0.14;
	SPECULAR = 0.5;
	// Hülle aus Milchglas: in der Mitte heller, weil dort der Glühkörper sitzt
	EMISSION = lamp * power * night * mix(1.0, 0.55, rand);
}
