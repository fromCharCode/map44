shader_type spatial;
render_mode cull_disabled;
// Durchgehender Baumstreifen ohne Belag (scripts/loebtau_burgk.gd): festgetretene Erde mit Laub, Moos und Grasresten.
// UV = (längs, quer) in Metern, UV2 = Abstand vom Bord und von der Gehwegseite in Metern. Zum Gehweg hin läuft die Erde unregelmäßig
// aus, am Bord endet sie gerade. Bodenschichten und Farbwerte wie in baumscheibe.gdshader, damit beide nebeneinander gleich aussehen.

global uniform float wetness;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_m[16];

varying vec3 wpos;

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// entlang des Sehstrahls zum Auge rücken, sonst flimmert die Fläche in der Ferne gegen den Gehweg
	vec3 to = CAMERA_POSITION_WORLD - wp;
	wp += to * clamp(0.0012 + 0.004 / max(length(to), 1.0), 0.0, 0.006);
	wpos = wp;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
}

void fragment() {
	vec2 w = wpos.xz;
	vec2 dx = dFdx(w);
	vec2 dy = dFdy(w);
	float n0 = texture(noise_tex, w * 0.045 + 0.53).r;
	float n1 = texture(noise_tex, w * 0.23).r;
	float n2 = texture(noise_tex, w * 0.9 + 0.37).r;
	float n3 = texture(noise_tex, w * 3.7 + 0.11).r;
	float px = max(length(dx), length(dy));
	// Rand zum Gehweg: 0 bis 14 cm unregelmäßig, am Bord 1 cm
	float rand = min(UV2.x - 0.01, UV2.y - 0.14 * smoothstep(0.30, 0.75, n2 * 0.6 + n3 * 0.4));
	if (rand < 0.0) {
		discard;
	}
	vec3 wb = vec3(w / tile_m[8], 8.0);
	vec3 er = vec3(w / tile_m[9] + 0.3, 9.0);
	vec3 a8 = textureGrad(albedo_arr, wb, dx / tile_m[8], dy / tile_m[8]).rgb;
	vec3 a9 = textureGrad(albedo_arr, er, dx / tile_m[9], dy / tile_m[9]).rgb;
	vec2 h8 = textureGrad(rh_arr, wb, dx / tile_m[8], dy / tile_m[8]).rg;
	vec2 h9 = textureGrad(rh_arr, er, dx / tile_m[9], dy / tile_m[9]).rg;
	vec2 k8 = textureGrad(normal_arr, wb, dx / tile_m[8], dy / tile_m[8]).xy * 2.0 - 1.0;
	vec2 k9 = textureGrad(normal_arr, er, dx / tile_m[9], dy / tile_m[9]).xy * 2.0 - 1.0;
	float laub = clamp((n1 - 0.5) * 3.0 + (n0 - 0.45) * 2.2 + (h8.y - h9.y) * 0.9 + 0.35, 0.0, 1.0);
	// die Mitte ist festgetreten und heller, an den Kanten sammelt sich Feuchtes
	float tritt = smoothstep(0.12, 0.55, min(UV2.x, UV2.y)) * smoothstep(0.35, 0.65, n0 * 0.6 + n1 * 0.4);
	vec3 c = mix(a9 * vec3(0.46, 0.42, 0.37), a8 * vec3(0.80, 0.74, 0.66), laub);
	c = mix(c, a9 * vec3(0.72, 0.65, 0.56), tritt * 0.7);
	vec2 nw = mix(k9, k8, laub) * mix(1.0, 0.55, tritt);
	// Gras und Moos in Inseln, vor allem an den Kanten
	float gruen = smoothstep(0.52, 0.70, n2 * 0.40 + n1 * 0.35 + 0.25 * (1.0 - smoothstep(0.0, 0.35, rand))) * (1.0 - 0.6 * tritt);
	vec3 ra = textureGrad(albedo_arr, vec3(w / tile_m[6], 6.0), dx / tile_m[6], dy / tile_m[6]).rgb;
	c = mix(c, mix(vec3(0.050, 0.064, 0.022) * (0.6 + 0.9 * n3), ra * vec3(0.90, 0.86, 0.72), smoothstep(0.4, 0.6, n0)), gruen * 0.8);
	vec3 n = normalize(vec3(nw.x * 0.8, 1.0, -nw.y * 0.8));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = c * mix(1.0, 0.62, wetness);
	ROUGHNESS = mix(0.95, 0.45, wetness * 0.8);
	SPECULAR = 0.35;
	AO = mix(0.60, 1.0, smoothstep(0.0, 0.10 + px, rand));
	AO_LIGHT_AFFECT = 0.4;
}
