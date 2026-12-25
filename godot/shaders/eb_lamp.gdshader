shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Lichtaustritt der LED-Mastleuchten: tags milchige Scheibe mit Linsenraster, nachts leuchtend (globale Variable night)
global uniform float night;
uniform vec3 lamp : source_color = vec3(1.0, 0.90, 0.74);
uniform float power = 9.0;

void fragment() {
	vec2 q = fract(UV * vec2(4.0, 8.0)) - 0.5;
	float px = max(length(dFdx(UV)) * 4.0, 1e-3);
	float led = mix(1.0 - smoothstep(0.18, 0.30, length(q)), 0.35, clamp(px, 0.0, 1.0));
	ALBEDO = mix(vec3(0.42), vec3(0.62), led);
	ROUGHNESS = 0.25;
	EMISSION = lamp * power * night * (0.25 + led);
}
