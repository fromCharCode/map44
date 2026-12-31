shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_schlick_ggx;

// Markierung der Autobahn: aufgelegte Agglomeratmarkierung mit Glasperlen, frischer als in der Stadt. UV = (quer, längs) in m, UV2.x = Breite.
// Glasperlen werfen das Licht zur Quelle zurück: Im eigenen Scheinwerfer ist die Linie nachts hell, am Tag ändert sich nichts.

global uniform float wetness;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 to = CAMERA_POSITION_WORLD - wpos;
	VERTEX += to * clamp(0.004 + 0.02 / max(length(to), 1.0), 0.0, 0.03);
}

void fragment() {
	vec2 p = wpos.xz;
	float px = max(length(dFdx(p)), length(dFdy(p)));
	float n4 = texture(noise_tex, p * 0.23 + 0.71).r;
	float n21 = texture(noise_tex, p * 0.047 + 0.3).r;
	vec3 uvw = vec3(p / 1.6, 1.0);
	vec2 rh = texture(rh_arr, uvw).rg;
	vec2 n = texture(normal_arr, uvw).xy * 2.0 - 1.0;
	float fine = 1.0 - smoothstep(0.006, 0.04, px);
	float wear = clamp(0.10 + (n21 - 0.5) * 0.5 + (n4 - 0.5) * 0.4, 0.0, 0.6);
	float keep = 1.0 - 0.75 * smoothstep(0.0, 0.3, wear - mix(0.5, rh.y, fine) * 0.55 - 0.12) * fine;
	float e = min(UV.x, UV2.x - UV.x);
	float w = fwidth(UV.x);
	keep *= smoothstep(-0.5 * w, 0.5 * w + 0.002, e - 0.004 * (1.0 - rh.y) * fine);
	vec3 c = mix(vec3(0.66, 0.655, 0.63), vec3(0.48, 0.465, 0.43), clamp(wear * 1.2 + (n4 - 0.5) * 0.3, 0.0, 1.0));
	c *= mix(1.0, 0.86 + 0.24 * rh.y, fine);
	float film = smoothstep(0.1, 0.8, wetness);
	ALBEDO = c * (1.0 - 0.2 * film);
	ROUGHNESS = mix(0.7, 0.25, film);
	SPECULAR = 0.35;
	vec3 nw = normalize(vec3(n.x * 0.4, 1.0, -n.y * 0.4));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ALPHA = keep * 0.97;
}

void light() {
	float nl = max(dot(NORMAL, LIGHT), 0.0);
	DIFFUSE_LIGHT += nl * ATTENUATION * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float g = mix(180.0, 12.0, ROUGHNESS);
	SPECULAR_LIGHT += pow(max(dot(NORMAL, h), 0.0), g) * nl * ATTENUATION * LIGHT_COLOR * SPECULAR_AMOUNT * 0.06 * (1.0 - ROUGHNESS);
	if (!LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += smoothstep(0.93, 0.999, dot(LIGHT, VIEW)) * 0.30 * ATTENUATION * LIGHT_COLOR / PI;
	}
}
