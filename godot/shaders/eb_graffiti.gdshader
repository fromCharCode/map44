shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx, skip_vertex_transform;

// Sprühfarbe auf Pfeilern: einzelne Motive aus einem Bogen (assets/textures/bruecken/eb_motive.png, UV zeigt direkt hinein).
// Die Flächen liegen 12 mm vor dem Beton und werden zum Auge hin gezogen, damit sie auch aus 500 m Entfernung nicht mit ihm
// flimmern. UV2 trägt die Koordinaten der Oberfläche darunter: mit grooves = 1 die Nuten des Matrizenbetons, mit stones = 1
// bossiertes Mauerwerk, dessen Fugen heller bleiben und dessen Relief sich durchdrückt.

#include "res://shaders/eb_bossage.gdshaderinc"

global uniform float wetness;
global uniform float night;
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wear = 0.25;
uniform float stones = 0.0;
uniform float grooves = 0.0;                  // 1 auf genutetem Matrizenbeton: in den Nuten sitzt keine Farbe

varying vec2 lm;
varying vec3 wn;

void vertex() {
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX = v * 0.9988;
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	NORMAL = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	TANGENT = normalize((MODELVIEW_MATRIX * vec4(TANGENT, 0.0)).xyz);
	BINORMAL = normalize((MODELVIEW_MATRIX * vec4(BINORMAL, 0.0)).xyz);
	lm = COLOR.rg;
}

void fragment() {
	vec4 t = texture(paint, UV);
	// Nuten der Schalung scheinen durch: dort sitzt keine Farbe
	float y = UV2.y;
	float px = max(length(vec2(dFdx(y), dFdy(y))), 1e-4);
	float nut = (1.0 - smoothstep(0.008, 0.013 + px, abs((fract(y / 0.30) - 0.5) * 0.30))) * clamp(0.022 / px, 0.0, 1.0);
	ALBEDO = t.rgb * mix(1.0, 0.8, wetness * 0.6);
	ALPHA = t.a * (1.0 - 0.6 * nut * grooves) * (1.0 - wear * 0.3);
	ROUGHNESS = mix(0.62, 0.4, wetness * 0.6);
	if (stones > 0.5) {
		float ps = max(max(length(dFdx(UV2)), length(dFdy(UV2))), 1e-4);
		vec2 id;
		vec4 e = bs_stones(UV2, id);
		float ed = min(min(e.x, e.y), min(e.z, e.w));
		float joint = (1.0 - smoothstep(0.010, 0.012 + max(ps, 0.004), ed)) * clamp(0.029 / ps, 0.0, 1.0);
		float lip = (1.0 - smoothstep(0.0, 0.06, e.z - 0.012)) * clamp(0.05 / ps, 0.0, 1.0);
		// in den Fugen und an Abplatzungen sitzt weniger Farbe
		float chip = smoothstep(0.30, 0.42, bs_noise(UV2 * vec2(23.0, 31.0)) + bs_noise(UV2 * 3.1) * 0.35) * clamp(0.02 / ps, 0.0, 1.0);
		ALPHA *= (1.0 - 0.55 * joint) * (1.0 - 0.75 * chip);
		ALBEDO *= (1.0 - 0.30 * lip) * mix(0.88, 1.06, bs_hash(id + 63.1));
		vec2 g = bs_relief(UV2, e, id, ps, 1.0) * (1.0 - joint * 0.8);
		NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
	}
	SPECULAR = 0.4;
	// gleiche Verdeckung wie der Beton darunter, sonst leuchtet die Farbe im Schatten
	AO = lm.r;
	AO_LIGHT_AFFECT = 0.2;
	// Licht vom Boden wie in eb_concrete, sonst stehen graue Flächen unter der Brücke bläulich auf dem warmen Beton
	float wy = normalize(wn).y;
	float down = smoothstep(-0.5, -0.9, wy);
	float under = down + (1.0 - down) * (1.0 - smoothstep(0.3, 0.7, abs(wy))) * smoothstep(0.98, 0.62, AO) * 0.55;
	EMISSION = ALBEDO * vec3(1.0, 0.95, 0.85) * 0.18 * (1.0 - night) * under * AO;
}
