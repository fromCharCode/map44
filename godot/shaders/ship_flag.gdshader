shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Flaggen: Tuch weht nach achtern aus, UV.x = Anteil ab Stock. art 0 Bund, 1 Sachsen, 2 Reederei, 3 Dresden, 4 rot

uniform int art = 0;
uniform float wind = 1.0;
global uniform float wetness;

varying float welle;

void vertex() {
	float x = UV.x;
	float t = TIME * 5.2;
	float a = x * (0.16 + 0.05 * sin(TIME * 0.7));
	float w = sin(x * 7.5 - t + UV.y * 1.3) + 0.5 * sin(x * 13.0 - t * 1.63 + UV.y * 2.1);
	VERTEX.x += w * a * 0.8;
	VERTEX.y -= x * x * (0.34 - 0.18 * wind) - sin(x * 5.0 - t * 0.8) * 0.05 * x;
	welle = cos(x * 7.5 - t + UV.y * 1.3) * a * 5.0;
}

void fragment() {
	vec3 c;
	float y = UV.y;
	if (art == 0) {
		c = y < 0.333 ? vec3(0.012) : (y < 0.667 ? vec3(0.50, 0.012, 0.012) : vec3(0.75, 0.42, 0.01));
	} else if (art == 1) {
		c = y < 0.5 ? vec3(0.62) : vec3(0.01, 0.17, 0.045);
	} else if (art == 2) {
		c = vec3(0.62);
		float b = abs(y - 0.5 - 0.10 * sin(UV.x * 7.0));
		c = mix(vec3(0.02, 0.08, 0.36), c, smoothstep(0.07, 0.085, b));
	} else if (art == 3) {
		c = y < 0.5 ? vec3(0.012) : vec3(0.70, 0.42, 0.01);
	} else {
		c = vec3(0.45, 0.012, 0.015);
	}
	ALBEDO = c * mix(1.0, 0.7, wetness);
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
	BACKLIGHT = c * 0.6;
	NORMAL = normalize(NORMAL + vec3(welle * 0.35, 0.0, 0.0) * (FRONT_FACING ? 1.0 : -1.0));
}
