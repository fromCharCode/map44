shader_type spatial;

// Ladenschilder, Ausleger, Markisen und Praxisschilder (scripts/facade_signs.gd): Farbe je Vertex, Alpha = Leuchtkraft bei Nacht,
// UV = Rauheit, Metall. Markisen sind dünne Tücher, deshalb beidseitig.
render_mode cull_disabled;

global uniform float night;

varying vec3 tone;
varying vec3 wp;

void vertex() {
	tone = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	wp = VERTEX;
}

void fragment() {
	// Staub und Regenspuren: leichte senkrechte Wolken, damit große Tafeln nicht wie frisch lackiert wirken
	vec3 h = floor(wp * vec3(9.0, 2.0, 9.0));
	float n = fract(sin(dot(h, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
	ALBEDO = tone * mix(0.94, 1.0, n);
	ROUGHNESS = clamp(UV.x + (n - 0.5) * 0.06, 0.21, 1.0);
	METALLIC = UV.y;
	SPECULAR = 0.45;
	EMISSION = tone * (COLOR.a * 0.55 * smoothstep(0.15, 0.6, night));
}
