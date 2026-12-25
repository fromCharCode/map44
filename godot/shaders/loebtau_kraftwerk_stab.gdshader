shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Stahlprofile der Hochspannungsmasten und Leiterseile. UV2.x ist der Halbmesser: Aus der Ferne wird der Stab auf gut einen Bildpunkt
// aufgeweitet und im selben Maß durchsichtig, sonst zerfiele das Fachwerk in flimmernde Punkte.

global uniform float wetness;

uniform vec3 farbe = vec3(0.115, 0.125, 0.120);
uniform float min_px = 0.55;                          // kleinster Halbmesser in Bildpunkten

varying float duenn;

void vertex() {
	float r = UV2.x;
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float px = length(v) * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float will = max(r, px * min_px);
	VERTEX += NORMAL * (will - r);
	duenn = r / will;
}

void fragment() {
	ALBEDO = farbe * COLOR.rgb;
	ROUGHNESS = mix(0.55, 0.30, wetness);
	METALLIC = 0.25;
	ALPHA = duenn;
}
