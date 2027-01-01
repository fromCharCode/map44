shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Sitzreihen aus der Ferne: je Reihe ein Streifen aus Sitzfläche und Lehne. Farbe je Platz aus dem Sitzplan, Lücken und runde Lehnen werden gerechnet.
//   UV.x Platznummer, UV.y Reihe; COLOR.r 0 Vorderkante, 0,45 Knick, 1 Oberkante der Lehne

global uniform float night;
uniform sampler2D plan_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 plan_gr = vec2(1813.0, 38.0);
uniform float flutlicht = 1.0;

void fragment() {
	vec2 uv = UV + vec2(0.0, 0.5);
	float f = max(fwidth(UV.x), 1e-4);
	// nah die volle Farbe des Platzes, erst unter zwei Bildpunkten je Sitz darf die Tafel mitteln
	vec2 platz = vec2(floor(uv.x) + 0.5, uv.y);
	vec2 dx = dFdx(UV) / plan_gr, dy = dFdy(UV) / plan_gr;
	vec3 c = textureGrad(plan_tex, mix(platz, uv, smoothstep(0.5, 1.0, f)) / plan_gr, dx, dy).rgb;
	float x = abs(fract(UV.x) - 0.5);
	float p = COLOR.r;
	float rand = 0.43 - 0.09 * smoothstep(0.82, 1.0, p);
	if (f < 0.22 && x > rand) { discard; }
	float luecke = smoothstep(0.10, 0.30, f);
	c *= mix(1.0, 0.76, luecke);       // Lücken und Schatten zwischen den Sitzen, gemittelt
	float mulde = 1.0 - 0.42 * smoothstep(0.20, 0.44, p) * (1.0 - smoothstep(0.46, 0.66, p));
	c *= mulde;
	if (!FRONT_FACING) { c *= 0.55; }
	ALBEDO = c;
	ROUGHNESS = 0.5;
	SPECULAR = 0.4;
	AO = 0.62 * mulde;
	EMISSION = c * vec3(0.94, 0.98, 1.0) * (flutlicht * night * (FRONT_FACING ? 0.62 : 0.25));
}
