shader_type spatial;
render_mode blend_mix, depth_draw_never, diffuse_burley, specular_schlick_ggx;

// Müll, Laub und Flecken auf dem Boden (scripts/street_life.gd): eine Zelle des Atlas je Instanz (INSTANCE_CUSTOM.x),
// y = Helligkeitsstreuung. Durchscheinend statt ausgestanzt: Nass- und Ölflecken haben weiche Ränder.

global uniform float wetness;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;

varying flat vec2 cd;

void vertex() {
	cd = INSTANCE_CUSTOM.xy;
	// leicht zur Kamera gezogen, damit die Fläche auch auf geneigtem Boden vor dem Gelände liegt
	vec3 to = INV_VIEW_MATRIX[3].xyz - (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX = (inverse(MODEL_MATRIX) * vec4((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz + to * clamp(0.002 + 0.006 / max(length(to), 1.0), 0.0, 0.01), 1.0)).xyz;
}

void fragment() {
	float c = floor(cd.x + 0.5);
	vec2 cell = vec2(mod(c, 4.0), floor(c / 4.0));
	vec4 t = texture(atlas, (clamp(UV, vec2(0.004), vec2(0.996)) + cell) * 0.25);
	bool stain = c == 4.0 || c == 8.0 || c == 9.0;
	if (c == 5.0 || c == 6.0) { t.rgb = mix(vec3(dot(t.rgb, vec3(0.3, 0.6, 0.1))), t.rgb, 0.62) * 0.62; }     // welkes Laub
	if (c == 10.0) { t = vec4(t.rgb * 0.55, t.a * 0.6); }                                                  // Splittreste
	float film = smoothstep(0.1, 0.8, wetness);
	ALBEDO = t.rgb * mix(0.72, 0.95, cd.y) * (1.0 - 0.45 * film);
	ROUGHNESS = mix(c == 9.0 ? 0.42 : 0.9, 0.42, film);
	SPECULAR = 0.3;
	ALPHA = t.a * (stain ? 0.6 * (1.0 - film) : 1.0);
}
