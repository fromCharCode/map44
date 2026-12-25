shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Geländer mit waagerechten Stäben aus der Ferne: Deckung der Stäbe und Pfosten je Bildpunkt, über die Teilung
// integriert (Gegenstück zu bridge_bars für senkrechte Stäbe). UV.x längs in Metern, UV.y 0 bis 1 über die Höhe.

uniform vec3 paint : source_color = vec3(0.5);
uniform float bars = 9.0;
uniform float fill = 0.23;          // Stabhöhe / Teilung in der Ansicht
uniform float post_len = 2.5;
uniform float post_w = 0.07;
global uniform float night;
uniform float deck_glow = 0.0;      // nachts vom Licht im Handlauf beschienen
uniform vec3 deck_lamp : source_color = vec3(1.0, 0.80, 0.52);

float cover(float x, float period, float w, float px) {
	float a = (x - px * 0.5) / period;
	float b = (x + px * 0.5) / period;
	float k = w / period;
	float ia = floor(a) * k + min(fract(a), k);
	float ib = floor(b) * k + min(fract(b), k);
	return clamp((ib - ia) / max(b - a, 1e-5), 0.0, 1.0);
}

varying vec3 vv;

void vertex() {
	vv = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float py = max(length(vec2(dFdx(UV.y), dFdy(UV.y))), 1e-4);
	float ppx = max(length(vec2(dFdx(UV.x), dFdy(UV.x))), 1e-4);
	float c = max(abs(dot(normalize(-vv), NORMAL)), 0.12);
	float a = cover(UV.y * bars, 1.0, min(fill * mix(1.6, 1.0, c), 0.6), py * bars);
	float p = cover(UV.x, post_len, min(post_w / c, 0.5), ppx);
	ALBEDO = paint;
	ROUGHNESS = 0.5;
	SPECULAR = 0.4;
	EMISSION = ALBEDO * deck_lamp * deck_glow * night;
	ALPHA = clamp(a + p - a * p, 0.0, 1.0);
}
