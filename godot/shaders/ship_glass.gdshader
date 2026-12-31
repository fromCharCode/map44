shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx;

// Fensterscheiben der Schiffe. Nah (fern = 0) klar mit Spiegelung, dahinter liegt der echte Innenraum; in den
// Fernstufen (fern = 1) deckend mit angedeutetem Raum und Vorhang, abends warm erleuchtet.

global uniform float wetness;
global uniform float night;
instance uniform float fern = 0.0;
uniform float salonlicht = 1.0;

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

varying float laengs;

void vertex() {
	laengs = VERTEX.z;
}

void fragment() {
	float c = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float fr = 0.04 + 0.96 * pow(max(1.0 - c, 0.0), 5.0);
	// leicht verspannte Scheibe: Spiegelbild wellt sich
	NORMAL = normalize(NORMAL + (dFdx(VERTEX) * 0.0 + vec3(sin(UV.y * 5.0 + UV.x * 3.0), cos(UV.x * 6.0), 0.0) * 0.006));
	vec3 raum = mix(vec3(0.030, 0.026, 0.022), vec3(0.10, 0.085, 0.06), smoothstep(0.42, 0.5, abs(UV.x - 0.5)));
	raum *= mix(1.3, 0.6, clamp(UV.y, 0.0, 1.0));
	ALBEDO = mix(vec3(0.02, 0.026, 0.024), raum, fern);
	METALLIC = 0.0;
	ROUGHNESS = 0.045;
	SPECULAR = 0.55;
	float tag = 1.0 - smoothstep(0.25, 0.75, night);                    // tags wirken die Scheiben von außen dunkel, abends klar
	ALPHA = mix(clamp(mix(0.16, 0.48, tag) + fr * 0.8, 0.0, 1.0), 1.0, fern);
	// Mittelwert des nah sichtbaren Raums: oben die Leuchten, unten dunkle Tische und Stühle, von Tisch zu Tisch verschieden
	float raumlicht = (0.30 + 0.70 * smoothstep(0.1, 0.9, UV.y)) * (0.88 + 0.22 * sin(laengs * 1.7) * sin(laengs * 0.61));
	EMISSION = vec3(1.0, 0.62, 0.30) * smoothstep(0.25, 0.75, night) * salonlicht * fern * raumlicht * 0.045;
}
