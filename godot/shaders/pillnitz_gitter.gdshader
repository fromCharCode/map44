shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Schmiedeeiserne Geländer in Pillnitz: hellgrau gestrichene Schwünge mit vergoldeten Blüten. Das Muster (tools/blender/pillnitz/malerei.py)
// trägt R Vergoldung, G und B Neigung der gerundeten Stäbe, A Eisen. Als Körper gebaut wären es über 200 m mehrere hunderttausend Dreiecke.

uniform sampler2D muster_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 c_eisen = vec3(0.50, 0.53, 0.54);
uniform vec3 c_gold = vec3(0.72, 0.45, 0.12);
uniform float vergoldet = 1.0;

void fragment() {
	vec4 m = texture(muster_tex, UV);
	// Aus der Ferne sind die Stäbe schmaler als ein Bildpunkt. Eine feste Schwelle machte daraus ein Brett oder gar nichts,
	// deshalb entscheidet dort ein festes Punktraster nach der mittleren Deckung
	vec2 px = fwidth(UV) * vec2(textureSize(muster_tex, 0));
	float stufe = clamp(log2(max(max(px.x, px.y), 1.0)), 0.0, 4.0);
	float gold = smoothstep(0.4, 0.6, m.r) * vergoldet;
	ALBEDO = mix(c_eisen, c_gold, gold);
	METALLIC = 0.75 * gold;
	ROUGHNESS = mix(0.55, 0.36, gold);
	float raster = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
	ALPHA = m.a;
	ALPHA_SCISSOR_THRESHOLD = clamp(mix(0.5, raster, clamp(stufe * 0.6, 0.0, 1.0)), 0.02, 0.98);
	vec3 dx = dFdx(VERTEX);
	vec3 dy = dFdy(VERTEX);
	vec2 ux = dFdx(UV);
	vec2 uy = dFdy(UV);
	vec3 n = normalize(NORMAL);
	vec3 a = cross(dy, n);
	vec3 b = cross(n, dx);
	vec3 t = a * ux.x + b * uy.x;
	vec3 v = a * ux.y + b * uy.y;
	float im = inversesqrt(max(max(dot(t, t), dot(v, v)), 1e-20));
	vec2 h = (m.gb - 0.5) * 2.0 * (1.0 - stufe * 0.25);
	NORMAL = normalize(n + (t * h.x - v * h.y) * im * 1.4);
}
