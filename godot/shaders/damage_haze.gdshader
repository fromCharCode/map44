shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, fog_disabled, shadows_disabled;
// Hitzeflimmern über einem Brand: verschiebt das Bild dahinter leicht. Ein einzelnes aufrechtes Rechteck je Feuer.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float power = 0.0;

void vertex() {
	vec3 up = vec3(0.0, 1.0, 0.0);
	vec3 right = normalize(cross(up, normalize(INV_VIEW_MATRIX[3].xyz - MODEL_MATRIX[3].xyz)));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(right, 0.0), vec4(up, 0.0), vec4(cross(right, up), 0.0), MODEL_MATRIX[3]);
}

void fragment() {
	vec2 n = vec2(texture(noise_tex, UV * vec2(0.9, 0.5) + vec2(0.0, TIME * 0.42)).r, texture(noise_tex, UV * vec2(0.8, 0.45) + vec2(0.37, TIME * 0.35)).r) - 0.5;
	float m = smoothstep(1.0, 0.35, abs(UV.x * 2.0 - 1.0)) * smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.82, UV.y) * power;
	// Versatz in Metern denken: weiter weg wird er im Bild kleiner
	vec2 q = SCREEN_UV + n * m * 0.055 / max(-VERTEX.z, 1.5);
	float d = texture(depth_tex, q).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(q * 2.0 - 1.0, d, 1.0);
	// was vor der heißen Luft steht, darf nicht mitwandern
	if (v.z / v.w > VERTEX.z) {
		q = SCREEN_UV;
	}
	ALBEDO = textureLod(screen_tex, q, 0.0).rgb;
	ALPHA = smoothstep(0.0, 0.08, m);
}
