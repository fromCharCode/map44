shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Wasser in den Brunnen am Albertplatz: flaches, gelblich grünes Wasser über Granit. Wo Schleier und Strahlen auftreffen, steht
// weißer Schaum; die Halbmesser zählen ab der Brunnenmitte (Ursprung des Modells), sie gelten für alle drei Wasserspiegel.

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.032, 0.031, 0.018);
uniform float flut = 0.0;                             // nachts leuchten Strahler im Becken (Landmarks.set_night)

varying vec3 lage;

void vertex() {
	lage = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - NODE_POSITION_WORLD;
}

vec2 neigung(vec2 p) {
	const float e = 0.012;
	float m = texture(noise_tex, p).r;
	return vec2(texture(noise_tex, p + vec2(e, 0.0)).r - m, texture(noise_tex, p + vec2(0.0, e)).r - m) / e;
}

void fragment() {
	vec2 p = lage.xz;
	float r = length(p);
	// Aufprall: Mittelstrahl in der Schale, Schleier und Randstrahlen im Mittelbecken, Spritzer rund um dessen Rand
	float wucht = 1.0 - smoothstep(0.25, 0.85, r);
	wucht = max(wucht, smoothstep(2.30, 2.65, r) * (1.0 - 0.75 * smoothstep(2.85, 3.25, r)) * (1.0 - smoothstep(3.10, 3.75, r)));
	wucht = max(wucht, 0.42 * (1.0 - smoothstep(3.6, 5.2, r)) * step(3.30, r));
	float d = length(fwidth(p));
	float fern = smoothstep(0.05, 0.6, d);
	vec2 g = neigung(p * 0.21 + vec2(TIME * 0.031, TIME * 0.017)) + neigung(p * 0.47 - vec2(TIME * 0.043, -TIME * 0.029)) * 0.6;
	g *= (0.024 + 0.17 * wucht) * (1.0 - fern);
	float a = texture(noise_tex, p * 0.63 + vec2(TIME * 0.11, -TIME * 0.07)).r;
	float b = texture(noise_tex, p * 1.90 - vec2(TIME * 0.19, TIME * 0.23)).r;
	float schaum = smoothstep(0.62, 0.40, 0.95 - wucht * 0.62 - 0.42 * (a * 0.6 + b * 0.55 - 0.55));
	ALBEDO = mix(farbe, vec3(0.62, 0.65, 0.64), schaum * 0.85);
	ROUGHNESS = mix(0.05 + 0.20 * fern, 0.55, schaum);
	SPECULAR = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-g.x, 1.0, -g.y)), 0.0)).xyz);
	float schein = exp(-pow(abs((r - 5.3) / 1.5), 2.0)) + 0.6 * schaum;
	EMISSION = vec3(1.0, 0.84, 0.58) * flut * 0.010 * schein;
}
