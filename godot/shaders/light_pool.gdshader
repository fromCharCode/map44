shader_type spatial;
// Lichtkegel einer Straßenlaterne auf dem Boden: additiv, weich, nur nachts (globale Variable "night").
render_mode blend_add, unshaded, depth_draw_never, cull_disabled, shadows_disabled;
global uniform float night;
global uniform float wetness;
uniform vec3 color : source_color = vec3(1.0, 0.72, 0.42);
uniform float strength = 0.16;
uniform vec2 begin = vec2(80.0, 125.0);     // ab hier einblenden, näher leuchtet eine echte Lichtquelle

void fragment() {
	vec2 d = UV * 2.0 - 1.0;
	float r = length(d);
	float f = pow(clamp(1.0 - r, 0.0, 1.0), 1.8);
	// In der Nähe leuchtet eine echte Lichtquelle (street_lights.gd), der Fleck übernimmt erst in der Ferne
	float far_k = smoothstep(begin.x, begin.y, length(VERTEX));
	ALBEDO = color * f * strength * night * far_k * (1.0 + wetness * 0.35);
	ALPHA = 1.0;
}
