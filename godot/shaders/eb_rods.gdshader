shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Füllstabgeländer aus der Ferne: Deckung von Stäben, Pfosten und den beiden Gurten je Bildpunkt, über die Teilung
// integriert. Echte Stäbe von 14 mm sind ab 40 m schmaler als ein halber Bildpunkt und zerfallen in Flecken.
// UV.x längs in Metern ab Pfostenmitte, UV.y zwischen den Gurten von panel.x bis panel.y, panel.z Meter je Einheit.

uniform vec3 paint : source_color = vec3(0.4);
uniform float bar_step = 0.125;
uniform vec2 bar = vec2(0.014, 0.014);      // Breite längs, Tiefe quer
uniform float post_len = 2.0;
uniform vec2 post = vec2(0.016, 0.07);
uniform vec3 panel = vec3(0.0, 1.0, 0.91);

varying vec3 vv;

float cover(float x, float period, float w, float px) {
	// gemittelte Rechteckfolge (Stab w breit, mittig auf den Vielfachen von period) über die Bildpunktbreite px
	float a = (x + (w - px) * 0.5) / period;
	float b = (x + (w + px) * 0.5) / period;
	float k = w / period;
	float ia = floor(a) * k + min(fract(a), k);
	float ib = floor(b) * k + min(fract(b), k);
	return clamp((ib - ia) / max(b - a, 1e-5), 0.0, 1.0);
}

void vertex() {
	vv = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float px = max(length(vec2(dFdx(UV.x), dFdy(UV.x))), 1e-4);
	float py = max(length(vec2(dFdx(UV.y), dFdy(UV.y))) * panel.z, 1e-4);
	// schräg gesehen verdeckt auch die Tiefe der Stäbe einen Teil der Lücke
	float c = max(abs(dot(normalize(-vv), NORMAL)), 0.08);
	float t = sqrt(1.0 - c * c) / c;
	float a = cover(UV.x, bar_step, min(bar.x + bar.y * t, bar_step * 0.96), px);
	float p = cover(UV.x, post_len, min(post.x + post.y * t, post_len * 0.8), px);
	float e = min(UV.y - panel.x, panel.y - UV.y) * panel.z;
	float g = min(0.012 / py, 1.0) * (1.0 - smoothstep(0.006, 0.012 + py, e));
	ALBEDO = paint;
	METALLIC = 0.4;
	ROUGHNESS = 0.5;
	SPECULAR = 0.4;
	ALPHA = 1.0 - (1.0 - a) * (1.0 - p) * (1.0 - g);
}
