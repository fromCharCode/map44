shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;

// Bremsspur (scripts/skid_fx.gd): Gummi liegt auf den Kuppen des Asphalts, Profilrillen bleiben als helle Linien,
// die Schultern des Reifens zeichnen kräftiger. COLOR.a = Schlupfstärke, UV.x = quer zur Spur.

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float x = UV.x * 2.0 - 1.0;
	float w = max(fwidth(x), 0.02);
	float edge = 1.0 - smoothstep(1.0 - w - 0.10, 1.0, abs(x));
	float groove = 0.0;
	for (int i = -1; i <= 1; i++) {
		groove = max(groove, 1.0 - smoothstep(0.05, 0.05 + w + 0.03, abs(x - float(i) * 0.42)));
	}
	groove *= 1.0 - smoothstep(0.10, 0.45, w);
	float shoulder = mix(0.72, 1.0, smoothstep(0.45, 0.85, abs(x)));
	float n = texture(noise_tex, wpos.xz * 4.1).r;
	float n2 = texture(noise_tex, wpos.xz * 0.7).r;
	float grain = smoothstep(0.30, 0.62, n * 0.65 + n2 * 0.35 + COLOR.a * 0.22);
	ALBEDO = vec3(0.022, 0.021, 0.021);
	ROUGHNESS = mix(0.62, 0.25, smoothstep(0.1, 0.8, wetness));
	SPECULAR = 0.35;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALPHA = COLOR.a * edge * shoulder * (1.0 - 0.6 * groove) * mix(0.45, 1.0, grain) * (1.0 - 0.55 * smoothstep(0.1, 0.8, wetness));
}
