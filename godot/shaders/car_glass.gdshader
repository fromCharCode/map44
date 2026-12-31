shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx;
// Autoglas: Spiegelung in voller Stärke über einer leicht getönten Durchsicht (vormultipliziertes Alpha; mit normalem
// Mischen würde die Tönung auch die Spiegelung abschwächen und die Scheiben sähen aus wie dunkle Folie).
// Glasart in UV.x: 0 Scheibe, 1 Klarglas der Scheinwerfer, 2 rotes Rückleuchtenglas, 3 stark getönt, 4 Heckscheibe
// mit Heizdrähten. UV.y an der Frontscheibe: 1 an der Oberkante, je Meter nach unten um 1 weniger (Blendstreifen).
#include "res://shaders/car_common.gdshaderinc"
#include "res://shaders/car_sky.gdshaderinc"

global uniform float wetness;
global uniform float night;
uniform float tint = 0.34;
uniform float pane = 0.0;                  // Rauheit: nur bei 0 bleiben gespiegelte Kanten scharf (siehe coat in car_paint)
uniform float kinds = 1.0;                 // 0: UV.x trägt keine Glasart (Busse, Bahnen)
instance uniform float car_seed : instance_index(0) = 0.0;

varying vec3 mpos;
varying vec3 mnrm;
varying flat float seed;
varying float gloss;                       // Spiegelgrad der Scheibe für light(), SPECULAR trägt nur noch den Rest der Umgebung

void vertex() {
	mpos = VERTEX;
	mnrm = NORMAL;
	seed = car_seed + INSTANCE_CUSTOM.x;
}

void fragment() {
	int kind = kinds > 0.5 ? int(floor(UV.x + 0.01)) : 0;
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float fr = pow(max(1.0 - ndv, 0.0), 5.0);
	float px = length(VERTEX) * 0.0011;
	// Frontscheibe: gesetzlich fast klar und vom Wischer sauber gehalten
	float front = kind == 0 ? smoothstep(0.15, 0.35, -mnrm.z) : 0.0;
	float a = tint * (1.0 - 0.35 * front);
	vec3 col = vec3(0.0);
	if (kinds < 0.5) {
		// Bus: Tageslicht geht zweimal durch das Glas, hinein und wieder heraus. Das Licht der Innenleuchten nachts nur einmal
		a = 1.0 - pow(max(1.0 - a, 0.0), mix(1.0, 0.5, night));
		col = vec3(0.007, 0.012, 0.011);                         // graugrüner Eigenton
	}
	float rough = pane;
	if (kind == 1) {
		a = 0.05;
	} else if (kind == 2) {
		a = 0.62;
		col = vec3(0.22, 0.004, 0.004);
	} else if (kind == 3) {
		a = 0.80;
	} else if (kind == 4) {
		float l = abs(fract(mpos.y * 33.0) - 0.5) * 2.0;
		float ln = smoothstep(1.0 - 0.035 - px * 60.0, 1.0, l) * (1.0 - smoothstep(0.0025, 0.006, px));
		a = mix(a, 0.62, ln);
		col = vec3(0.040, 0.024, 0.018) * ln;
	} else if (front > 0.0 && kinds > 0.5) {
		// Blendstreifen: oben dicht, läuft nach gut einer Handbreit aus
		float band = front * smoothstep(0.855, 0.965, UV.y);
		a = mix(a, 0.74, band);
		col = vec3(0.003, 0.007, 0.009) * band;
	}
	// Staubschleier, unten und in den Ecken dichter
	float dust = (0.012 + 0.035 * cc_noise(mpos * 6.0 + seed * 31.0)) * (0.4 + fract(seed * 7.31)) * (1.0 - wetness) * (1.0 - 0.65 * front);
	if (kind != 2) {
		col += vec3(0.30, 0.28, 0.25) * dust;
		a = clamp(a + dust, 0.0, 1.0);
	}
	vec3 n = NORMAL;
	if (wetness > 0.02) {
		vec3 an = abs(normalize(mnrm));
		vec2 q = an.x > an.z ? mpos.zy : mpos.xy;
		vec3 ta = an.x > an.z ? vec3(0, 0, 1) : vec3(1, 0, 0);
		vec3 d = cc_drops(q * vec2(1.0, 0.7), px, wetness * 0.8, TIME);
		n = normalize(n + mat3(VIEW_MATRIX) * (MODEL_NORMAL_MATRIX * (ta * d.x + vec3(0, 1, 0) * d.y)) * 0.8);
		a = clamp(a + d.z * 0.12, 0.0, 1.0);
	}
	NORMAL = n;
	ALBEDO = col;
	ROUGHNESS = rough;
	// Eine Scheibe spiegelt an Vorder- und Rückseite, senkrecht zusammen rund 8 % des Lichts
	gloss = 0.70;
	// Himmel mit Wolken und die Häuserzeile darunter selbst gerechnet, den Rest (Straße) liefern die Sonden
	vec4 sky = car_sky((INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz);
	float f0 = 0.16 * gloss * gloss;
	EMISSION = sky.rgb * sky.a * (f0 + (1.0 - f0) * pow(max(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 0.0), 5.0));
	SPECULAR = gloss * (1.0 - sky.a);
	METALLIC = 0.0;
	ALPHA = clamp(mix(a, 1.0, fr), 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
}

void light() {
	// Glanzlicht der Lichtquellen, unabhängig von SPECULAR; Staub und getönte Gläser streuen
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float nv = max(dot(NORMAL, VIEW), 1e-3);
	vec3 h = normalize(LIGHT + VIEW);
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float f0 = 0.16 * gloss * gloss;
	float f = f0 + (1.0 - f0) * pow(max(1.0 - clamp(dot(LIGHT, h), 0.0, 1.0), 0.0), 5.0);
	float a2 = 0.0035 * 0.0035;
	float d = nh * nh * (a2 - 1.0) + 1.0;
	vec3 rad = LIGHT_COLOR * ATTENUATION * nl;
	SPECULAR_LIGHT += rad * min(a2 / (PI * d * d) * 0.25 / max(nl * nv, 1e-3) * f, 60.0) * SPECULAR_AMOUNT;
	DIFFUSE_LIGHT += rad / PI * (1.0 - f);
}
