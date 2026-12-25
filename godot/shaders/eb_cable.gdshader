shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Schrägseile im Kunststoffhüllrohr mit Wendel. In der Ferne wird das Rohr auf gut einen Bildpunkt aufgeweitet,
// sonst zerfällt es in flimmernde Punkte.

global uniform float wetness;
uniform vec3 paint : source_color = vec3(0.6, 0.18, 0.2);
uniform float min_px = 0.62;                                  // kleinster Halbmesser in Bildpunkten
uniform float radius = 0.08;
uniform float rib_part = 1.0;

varying float thin;

void vertex() {
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float r = radius;
	float px = length(v) * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float want = max(r, px * min_px);
	VERTEX += NORMAL * (want - r);
	thin = r / want;
}

void fragment() {
	// Wendel gegen Regen-Wind-Schwingung: 2 mm Steg, 60 cm Ganghöhe
	float w = fract(UV.x / 0.60 + UV.y / 0.50);
	float px = max(length(vec2(dFdx(UV.x), dFdy(UV.x))), 1e-4);
	float rib = (1.0 - smoothstep(0.012, 0.020 + px, abs(w - 0.5) * 0.6)) * clamp(0.02 / px, 0.0, 1.0) * rib_part;
	float fade = fract(sin(floor(UV.x * 0.11) * 12.9898) * 43758.5453);
	vec3 col = paint * mix(0.90, 1.06, fade);
	col = mix(col, vec3(0.42, 0.30, 0.28), 0.22 * rib_part);
	ALBEDO = col * (1.0 - 0.25 * rib) * mix(0.85, 1.0, thin);
	ROUGHNESS = mix(0.46, 0.22, wetness * 0.8);
	SPECULAR = 0.45;
	NORMAL = normalize(NORMAL + TANGENT * rib * 0.25);
}
