shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Gitterrost: Tragstäbe 30 mm, Querstäbe 100 mm Teilung, dazwischen der dunkle Schacht. In der Ferne der Mittelwert.
global uniform float wetness;
uniform vec3 paint : source_color = vec3(0.5);
uniform bool framed = true;         // Randwinkel und Stöße der Gitterrostbahnen, aus für senkrechte Gitter
uniform vec2 pitch = vec2(0.033, 0.10);
uniform vec2 wire = vec2(0.0045, 0.006);

float line(float x, float period, float w, float px) {
	float a = (x - px * 0.5) / period;
	float b = (x + px * 0.5) / period;
	float k = w / period;
	float ia = floor(a) * k + min(fract(a), k);
	float ib = floor(b) * k + min(fract(b), k);
	return clamp((ib - ia) / max(b - a, 1e-5), 0.0, 1.0);
}

void fragment() {
	vec2 p = max(vec2(length(vec2(dFdx(UV.x), dFdy(UV.x))), length(vec2(dFdx(UV.y), dFdy(UV.y)))), vec2(1e-4));
	float a = max(line(UV.x, pitch.x, wire.x, p.x), line(UV.y, pitch.y, wire.y, p.y) * 0.8);
	float fr = max(line(UV.x, 1.25, 0.03, p.x), 1.0 - smoothstep(0.02, 0.03 + p.y, min(UV.y, 1.86 - UV.y)));
	if (framed) {
		a = max(a, fr);
	}
	ALBEDO = mix(vec3(0.012), paint, a);
	METALLIC = 0.6 * a;
	ROUGHNESS = mix(0.9, mix(0.5, 0.25, wetness), a);
	SPECULAR = 0.5 * a;
	AO = COLOR.r;
}
