shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Fahrgäste an Deck (scripts/boats.gd, tools/blender/flotte/gaeste.py). COLOR.r = Körperteil / 8, COLOR.g = Verdeckung,
// INSTANCE_CUSTOM = vier Zufallszahlen für Haut, Haar und Kleidung.

global uniform float wetness;
global uniform float night;
// 1 = Fahrgast in Bahn, Bus oder Bergbahn (scripts/mitfahrt.gd): Dach und Wände halten den Himmel ab, dafür leuchten die Deckenlampen.
// Echte Lichter je Wagen wären zu teuer, der Fahrgastraum rechnet sie auf dieselbe Weise (tram_inner.gdshader)
uniform float innen = 0.0;

varying flat vec4 los;
varying flat int teil;
varying float ao;

const vec3 HAUT[4] = vec3[](vec3(0.56, 0.34, 0.24), vec3(0.62, 0.40, 0.29), vec3(0.47, 0.27, 0.18), vec3(0.21, 0.11, 0.065));
const vec3 HAAR[6] = vec3[](vec3(0.028, 0.019, 0.014), vec3(0.065, 0.036, 0.020), vec3(0.17, 0.10, 0.045), vec3(0.32, 0.30, 0.28), vec3(0.42, 0.41, 0.39), vec3(0.10, 0.045, 0.02));
const vec3 OBEN[12] = vec3[](vec3(0.52, 0.52, 0.50), vec3(0.030, 0.045, 0.095), vec3(0.24, 0.028, 0.030), vec3(0.060, 0.13, 0.10), vec3(0.42, 0.36, 0.25), vec3(0.020, 0.021, 0.024),
	vec3(0.12, 0.23, 0.38), vec3(0.46, 0.30, 0.055), vec3(0.17, 0.17, 0.18), vec3(0.36, 0.17, 0.18), vec3(0.45, 0.50, 0.55), vec3(0.085, 0.055, 0.10));
const vec3 HOSE[6] = vec3[](vec3(0.035, 0.050, 0.095), vec3(0.018, 0.019, 0.022), vec3(0.26, 0.21, 0.14), vec3(0.075, 0.095, 0.14), vec3(0.11, 0.10, 0.085), vec3(0.36, 0.35, 0.32));

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

varying vec3 op;
varying float oben;

void vertex() {
	los = INSTANCE_CUSTOM;
	teil = int(COLOR.r * 8.0 + 0.5);
	ao = COLOR.g;
	op = VERTEX;
	oben = NORMAL.y * 0.5 + 0.5;
}

void fragment() {
	vec3 c = HAUT[int(los.x * 3.99)];
	float r = 0.55;
	if (teil == 1) {
		c = HAAR[int(los.y * 5.99)];
		r = 0.5;
	} else if (teil == 2) {
		c = OBEN[int(los.z * 11.99)] * mix(0.85, 1.12, los.x);
		r = 0.9;
	} else if (teil == 3) {
		c = HOSE[int(los.w * 5.99)] * mix(0.85, 1.12, los.y);
		r = 0.88;
	} else if (teil == 4) {
		c = mix(vec3(0.03), vec3(0.35, 0.33, 0.30), step(0.7, los.y));
		r = 0.6;
	} else if (teil == 5) {
		c = mix(vec3(0.06, 0.035, 0.02), vec3(0.03, 0.045, 0.06), step(0.5, los.w));
		r = 0.7;
	}
	if (teil == 2 || teil == 3) {
		// grobe Falten, damit der Stoff im Streiflicht nicht glatt wirkt
		vec3 q = floor(op * vec3(16.0, 9.0, 16.0));
		c *= mix(0.90, 1.06, hash31(q + floor(los.z * 50.0)));
	}
	ALBEDO = c * mix(1.0, 0.7, wetness * 0.6 * (1.0 - innen));
	ROUGHNESS = mix(r, 0.4, wetness * 0.5 * (1.0 - innen));
	EMISSION = c * vec3(1.0, 0.95, 0.86) * (innen * mix(0.16, 0.46, smoothstep(0.25, 0.8, night)) * (0.35 + 0.65 * oben) * (0.4 + 0.6 * ao));
	SPECULAR = 0.3;
	AO = ao * mix(1.0, 0.45, innen);
	AO_LIGHT_AFFECT = 0.35 * (1.0 - innen);
}
