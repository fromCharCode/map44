shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Gestrichener Maschendraht (Aufstiege am Blauen Wunder). UV = Meter waagerecht / Höhe in Metern. Nah einzelne Drähte, in der
// Ferne deckt das Geflecht nur noch anteilig (Punktmuster, TAA glättet), wie garden.gdshader.

global uniform float wetness;
uniform vec3 paint : source_color = vec3(0.4);
uniform vec2 cell = vec2(0.07, 0.10);                         // Masche: Breite, Höhe
uniform float wire = 0.0070;                                  // Drahtstärke

void fragment() {
	vec2 q = UV / cell;
	vec2 d = vec2(q.x + q.y, q.x - q.y);
	vec2 w = max(fwidth(d), vec2(1e-4));
	float hw = 0.5 * wire * length(cell) / (cell.x * cell.y);
	vec2 dist = 0.5 - abs(fract(d) - 0.5);
	// Draht über die Pixelbreite gemittelt: höchstens so viel Deckung, wie der Draht vom Pixel einnimmt
	vec2 c = clamp((hw + 0.5 * w - dist) / w, vec2(0.0), min(vec2(1.0), 2.0 * hw / w));
	c = mix(c, min(vec2(2.0 * hw), vec2(1.0)), smoothstep(0.6, 1.0, w));
	float cover = 1.0 - (1.0 - c.x) * (1.0 - c.y);
	float n = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))) + (IN_SHADOW_PASS ? 0.0 : fract(TIME * 41.7)));
	if (cover <= n) {
		discard;
	}
	ALBEDO = paint * mix(1.0, 0.75, wetness);
	METALLIC = 0.0;
	ROUGHNESS = mix(0.55, 0.3, wetness);
}
