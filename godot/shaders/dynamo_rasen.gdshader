shader_type spatial;
render_mode cull_back;
// Spielfeld im Rudolf-Harbig-Stadion: dieselbe Wiesentextur wie im Gelände (Farbe wie rasenfeld.gdshader, davor stehen die Halme aus grass.gdshader),
// dazu Mähstreifen und Linien. UV in Metern von der Feldmitte, x längs. Streifenbreite 105 m / 18 nach dem Luftbild von 2025.

global uniform float wetness;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 v_w;
varying vec3 v_quer;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_quer = normalize((MODEL_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
}

// 12 cm breite Linie im Abstand e, unter Bildpunktbreite wird sie blasser
float linie(float e, float f) {
	return (1.0 - smoothstep(0.06 - 0.5 * f, 0.06 + 0.5 * f, abs(e))) * clamp(0.12 / f, 0.0, 1.0);
}

void fragment() {
	float d = distance(v_w, CAMERA_POSITION_WORLD);
	float n4 = texture(noise_tex, v_w.xz * 0.23 + 0.71).r;
	float n21 = texture(noise_tex, v_w.xz * 0.047 + 0.3).r;
	vec3 at = vec3(v_w.xz / 2.0, 6.0);
	vec3 a = texture(albedo_arr, at).rgb;
	float h = texture(rh_arr, at).g;
	a = mix(a, textureLod(albedo_arr, vec3(0.5, 0.5, 6.0), 12.0).rgb, smoothstep(10.0, 45.0, d));
	a *= mix(mix(0.42, 1.34, smoothstep(0.15, 0.85, h)), 0.92, smoothstep(8.0, 35.0, d));
	a *= mix(0.84, 1.0, n4) * mix(0.90, 1.02, n21);
	vec3 c = a * vec3(0.96, 0.98, 1.22);

	// Mähstreifen: Die Halme liegen abwechselnd hin und her, von der einen Seite gesehen glänzen sie, von der anderen blickt man hinein
	float f = max(length(fwidth(UV)), 0.004);
	float s = UV.x / 5.8333;
	float streif = 2.0 * smoothstep(-0.5, 0.5, sin(s * PI) * 1.9 / max(1.0, 6.0 * fwidth(s))) - 1.0;
	float karo = sin(UV.y * PI / 5.667);
	vec3 blick = normalize(CAMERA_POSITION_WORLD - v_w);
	c *= 1.0 + streif * (0.085 + 0.10 * dot(blick, v_quer)) + 0.018 * karo;

	// abgespielte Stellen vor den Toren und am Anstoß
	vec2 p = abs(UV);
	float ab = (1.0 - smoothstep(1.5, 6.5, length((p - vec2(50.5, 0.0)) * vec2(1.0, 0.55)))) * 0.8 + (1.0 - smoothstep(0.5, 3.5, length(p))) * 0.35;
	c = mix(c, c * vec3(1.32, 1.06, 0.95), clamp(ab, 0.0, 1.0) * smoothstep(0.35, 0.75, n4) * 0.7);

	// Linien nach Regelmaß, 105 x 68 m
	float l = linie(max(p.x - 52.44, p.y - 33.94), f);
	float drin = step(p.y, 34.0) * step(p.x, 52.5);
	l = max(l, linie(p.x, f) * drin);
	l = max(l, linie(length(p) - 9.15, f));
	vec2 q = vec2(52.5 - p.x, p.y);
	l = max(l, linie(max(q.x - 16.44, q.y - 20.10), f) * drin);
	l = max(l, linie(max(q.x - 5.44, q.y - 9.10), f) * drin);
	float e = length(q - vec2(11.0, 0.0));
	l = max(l, linie(e - 9.15, f) * step(16.5, q.x));
	l = max(l, 1.0 - smoothstep(0.11, 0.11 + f, min(e, length(p))));
	l = max(l, linie(length(p - vec2(52.5, 34.0)) - 1.0, f) * drin);
	c = mix(c, vec3(0.60, 0.62, 0.58) * (0.80 + 0.30 * h), l * (0.80 + 0.15 * n4));

	ALBEDO = c * mix(1.0, 0.75, wetness);
	ROUGHNESS = mix(0.92, 0.6, wetness);
	SPECULAR = 0.2;
}
