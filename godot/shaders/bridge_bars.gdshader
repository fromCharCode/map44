shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Geländerfüllung aus der Ferne: Anteil der Stabfläche je Bildpunkt als Deckkraft (über die Stabteilung
// integriert). Ausgestanzte Stäbe flimmern jenseits von 60 m, weil sie schmaler als ein Bildpunkt sind.

uniform vec3 paint : source_color = vec3(0.4);
// Teilstück mit neuem Anstrich (Blaues Wunder, Mittelteil 2022 bis 2025): Mitte x/z, Achsrichtung, halbe Länge (0 = keins)
uniform vec4 zone = vec4(0.0, 0.0, 1.0, 0.0);
uniform float zone_half = 0.0;
uniform vec3 zone_paint : source_color = vec3(0.4);
uniform bool ornate = false;
uniform float bar_step = 0.12;
uniform float bar = 0.014;
uniform float flat_depth = 0.0;                               // > 0: Flachstahl dieser Dicke statt Rundstab

varying vec3 vv;
varying float renewed;

float cover(float x, float period, float w, float px) {
	// gemittelte Rechteckfolge (Stab w breit je period) über die Bildpunktbreite px
	float a = (x - px * 0.5) / period;
	float b = (x + px * 0.5) / period;
	float k = w / period;
	float ia = floor(a) * k + min(fract(a), k);
	float ib = floor(b) * k + min(fract(b), k);
	return clamp((ib - ia) / max(b - a, 1e-5), 0.0, 1.0);
}

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	renewed = zone_half > 0.0 ? step(abs(dot(wp.xz - zone.xy, zone.zw)), zone_half) : 0.0;
	vv = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float px = max(length(vec2(dFdx(UV.x), dFdy(UV.x))), 1e-4);
	// schräg gesehen decken runde Stäbe mehr von der Lücke zu
	float c = max(abs(dot(normalize(-vv), NORMAL)), 0.12);
	float w = flat_depth > 0.0 ? bar + flat_depth * sqrt(1.0 - c * c) / c : bar / c;
	float a = cover(UV.x, bar_step, min(w, bar_step * 0.92), px);
	if (ornate) {
		a = max(a, smoothstep(0.0, 0.02, UV.y - 0.80) * 0.42);
	}
	ALBEDO = mix(paint, zone_paint, renewed);
	ROUGHNESS = 0.55;
	SPECULAR = 0.4;
	ALPHA = a;
}
