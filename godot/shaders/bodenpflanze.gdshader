shader_type spatial;
// Bodenpflanzen aus einzelnen Blättern (tools/blender/veg_boden.py): Brennnessel, Ampfer, Efeu. Jedes Blatt ist ein eigenes
// Netz, deshalb gilt hier seine wahre Normale statt einer Kronennormale. Detailstufen wie in tree_near.gdshader.
render_mode cull_disabled;

#include "res://shaders/veg.gdshaderinc"

uniform sampler2D blatt_col : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D blatt_nrm : hint_normal, filter_linear_mipmap, repeat_disable;
// Einblenden von x bis y, Ausblenden von z bis w (Meter); y <= 0: immer da
uniform vec4 band = vec4(0.0, 0.0, 1e6, 1e6);

varying flat vec3 v_tint;
varying vec2 v_fade;
varying vec3 v_n;
varying vec3 v_ln;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	float d = distance(cam_pos, root);
	v_fade = vec2(band.y > 0.0 ? clamp((d - band.x) / (band.y - band.x), 0.0, 1.0) : 1.0, clamp((d - band.z) / (band.w - band.z), 0.0, 1.0));
	float a = veg_hash(floor(root.xz * 8.0));
	v_tint = mix(vec3(0.86, 0.95, 1.02), vec3(1.14, 1.04, 0.90), a) * mix(0.86, 1.12, fract(a * 7.13)) * mix(vec3(0.90, 0.95, 1.0), vec3(1.12, 1.05, 0.92), COLOR.g);
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wp += veg_wind(root, wp, max(wp.y - root.y, 0.0), COLOR.a, COLOR.b, TIME);
	// nicht zuständige Stufe: Dreiecke auf einen Punkt zusammenziehen
	VERTEX = v_fade.x <= 0.0 || v_fade.y >= 1.0 ? vec3(0.0) : (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
	v_n = normalize((VIEW_MATRIX * vec4(mat3(MODEL_MATRIX) * NORMAL, 0.0)).xyz);
}

void fragment() {
	float dit = veg_dither(FRAGCOORD.xy, fract(TIME * 41.7) * jitter);
	if (dit >= v_fade.x || dit < v_fade.y) {
		discard;
	}
	vec4 c = texture(blatt_col, UV);
	if (c.a < 0.5) {
		discard;
	}
	vec3 n = normalize(v_n);
	vec2 m = texture(blatt_nrm, UV).xy * 2.0 - 1.0;
	vec3 dx = dFdx(VERTEX);
	vec3 dy = dFdy(VERTEX);
	vec2 ux = dFdx(UV);
	vec2 uy = dFdy(UV);
	vec3 tx = dx * uy.y - dy * ux.y;
	vec3 ty = dy * ux.x - dx * uy.x;
	float s = 1.0 / max(sqrt(max(dot(tx, tx), dot(ty, ty))), 1e-9);
	n = normalize(n + (tx * m.x - ty * m.y) * s * sign(ux.x * uy.y - ux.y * uy.x) * 0.8);
	ALBEDO = c.rgb * v_tint * KRAUTFARBE * mix(1.0, 0.8, wetness);
	vec3 amb;
	float sicht;
	veg_sky(n, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, COLOR.r, 1.0, amb, sicht);
	NORMAL = amb;
	AO = sicht;
	AO_LIGHT_AFFECT = 0.4;
	ROUGHNESS = mix(0.58, 0.42, wetness);
	SPECULAR = mix(veg_glanz(amb, VIEW), 0.18, wetness) * COLOR.r;
	v_ln = n;
}

void light() {
	veg_leaf_light(v_ln, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION, mix(0.35, 0.6, wetness), 0.7 * veg_trans(LIGHT_IS_DIRECTIONAL), DIFFUSE_LIGHT, SPECULAR_LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		veg_scatter(LIGHT_COLOR, 0.5, 0.7, DIFFUSE_LIGHT);
	}
}
