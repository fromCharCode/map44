shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Haarkarten und Wimpern der Fußgänger aus tools/peds/build.py: Strähnen als Graustufe (0,5 = Mittel), Deckung im Alpha.
#include "res://shaders/ped_light.gdshaderinc"

global uniform float wetness;
uniform sampler2D hair_tex : filter_linear_mipmap_anisotropic, repeat_disable;
instance uniform vec3 c_skin = vec3(0.6, 0.34, 0.23);
instance uniform vec3 c_hair = vec3(0.05, 0.04, 0.03);
instance uniform vec3 c_top = vec3(0.1, 0.1, 0.15);
instance uniform vec3 c_bottom = vec3(0.05, 0.05, 0.08);
instance uniform vec3 c_shoes = vec3(0.02, 0.02, 0.02);
instance uniform vec3 c_acc = vec3(0.1, 0.06, 0.04);
instance uniform vec3 c_top2 = vec3(0.7, 0.7, 0.7);
instance uniform vec4 c_look = vec4(1.75, 0.5, 1.0, 1.0);

void fragment() {
	vec4 t = texture(hair_tex, UV);
	bool lash = UV.y > 0.877 && UV.x < 0.5;                          // unten links liegen die Wimpern, unten rechts die Strähnen des Haaransatzes
	// Mipmaps verdünnen feine Strähnen. Deckung mit der Stufe anheben, sonst wird das Haar mit der Entfernung licht
	vec2 q = UV * vec2(textureSize(hair_tex, 0));
	float lod = max(0.5 * log2(max(dot(dFdx(q), dFdx(q)), dot(dFdy(q), dFdy(q)))), 0.0);
	float dist = length(VERTEX);
	ALPHA = clamp(t.a * (1.0 + 0.25 * lod), 0.0, 1.0);
	// Schwelle je Texturpunkt leicht streuen: Der Rand franst weich aus. Das Muster hängt am Haar, nicht am Bildschirm, und
	// verschwindet, sobald ein Bildpunkt mehrere Texturpunkte fasst. So flimmert es in Bewegung nicht
	float grain = fract(sin(dot(floor(q), vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
	ALPHA_SCISSOR_THRESHOLD = 0.42 + 0.30 * grain * (1.0 - smoothstep(0.0, 1.0, lod));
	if (lash) {
		ALPHA *= 0.9 * (1.0 - smoothstep(2.2, 3.0, dist));           // Wimpern sind ab 3 m nur noch dunkle Striche
	}
	vec3 c = lash ? c_hair * 0.35 + vec3(0.010) : c_hair * pow(max(t.r * 2.0, 0.0), 1.6);
	float wt = lash ? 0.0 : (1.0 - innen) * wetness * 0.6;
	ALBEDO = min(c * (1.0 - 0.45 * wt) * 0.92, vec3(0.60));
	// Im Wagen spiegelte das Haar den freien Himmel, den das Dach verdeckt
	ROUGHNESS = mix(0.48, 0.32, wt) + 0.20 * innen;
	SPECULAR = 0.4 - 0.28 * innen;
	gloss = 0.4 - 0.22 * innen;
	flesh = 0.5;                                                     // Haar lässt Licht durch
	EMISSION = lampen(ALBEDO, NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, UV2.y);
	AO = mix(0.30, 1.0, UV2.y) * mix(1.0, 0.45, innen);
	AO_LIGHT_AFFECT = 0.35 * (1.0 - innen);
}
