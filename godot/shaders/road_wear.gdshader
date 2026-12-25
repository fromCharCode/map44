shader_type spatial;
render_mode blend_mul, unshaded, depth_draw_never, fog_disabled, cull_disabled;

// Fahrspuren: Gummiabrieb in den Rollspuren und Ölstreifen dazwischen, multipliziert auf den fertigen Asphalt.
// UV.x = quer (0 bis 2,7 m, Mitte des Fahrstreifens bei 1,35), UV2.y = Stärke nach Straßenklasse.

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 to = CAMERA_POSITION_WORLD - wpos;
	VERTEX += to * clamp(0.0025 + 0.012 / max(length(to), 1.0), 0.0, 0.02);
}

void fragment() {
	float n21 = texture(noise_tex, wpos.xz * 0.047 + 0.3).r;
	float n4 = texture(noise_tex, wpos.xz * 0.23 + 0.71).r;
	float nl = texture(noise_tex, vec2(UV.y * 0.045, UV.x * 0.35)).r;      // in Fahrtrichtung gezogen
	float x = UV.x - UV2.x * 0.5 + (n21 - 0.5) * 0.5;
	float a = (abs(x) - 0.76) / 0.24;
	float roll = exp(-a * a) * mix(0.55, 1.2, nl);
	float o = x / 0.20;
	float oil = exp(-o * o) * smoothstep(0.35, 0.75, nl * 0.6 + n4 * 0.4);
	float f = 1.0 - smoothstep(80.0, 128.0, -VERTEX.z);
	float k = UV2.y * f * (1.0 - 0.6 * smoothstep(0.1, 0.8, wetness));
	ALBEDO = vec3(1.0) - k * (roll * vec3(0.15, 0.15, 0.145) + oil * vec3(0.24, 0.245, 0.25));
}
