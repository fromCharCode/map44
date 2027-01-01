shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, diffuse_burley;
// Lichtdurchlässige Platten am inneren Dachrand: milchig, von unten scheint der Himmel durch. UV in Metern, Stöße alle 1,2 m.

global uniform float night;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

void fragment() {
	float f = max(fwidth(UV.x), 1e-4);
	float e = abs(fract(UV.x / 1.2 + 0.5) - 0.5) * 1.2;
	float stoss = (1.0 - smoothstep(0.025, 0.025 + f, e)) * clamp(0.05 / f, 0.0, 1.0);
	float staub = texture(noise_tex, UV * vec2(0.20, 0.03)).r;
	ALBEDO = vec3(0.55, 0.575, 0.58) * (0.82 + 0.28 * staub);
	BACKLIGHT = vec3(0.42);
	ROUGHNESS = 0.35;
	SPECULAR = 0.4;
	ALPHA = clamp(0.40 + 0.14 * staub + 0.35 * stoss, 0.0, 1.0);
}
