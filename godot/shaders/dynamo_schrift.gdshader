shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;
// Beschriftungen aus der Zeichentafel (tools/blender/dynamo, ring.text). COLOR.rgb Farbe (sRGB), COLOR.a Leuchtkraft, 1 = Anzeigetafel, auch am Tag hell

global uniform float night;
uniform sampler2D zeichen_tex : filter_linear_mipmap_anisotropic, repeat_disable;

void fragment() {
	float a = texture(zeichen_tex, UV).r;
	float w = max(fwidth(a), 0.02);
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	ALPHA = clamp(mix(a, smoothstep(0.5 - w, 0.5 + w, a), 0.6), 0.0, 1.0);
	ALBEDO = c;
	ROUGHNESS = 0.5;
	EMISSION = c * (COLOR.a > 0.95 ? 1.1 : COLOR.a * 1.6 * night);
}
