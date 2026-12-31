shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled;

// Bankett neben der Autobahn: verdichteter Schotter, der nach außen in Rasen übergeht. UV = (0 an der Fahrbahn bis 1,5 m außen, längs)

global uniform float wetness;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 to = CAMERA_POSITION_WORLD - wpos;
	VERTEX += to * clamp(0.003 + 0.014 / max(length(to), 1.0), 0.0, 0.02);
}

void fragment() {
	vec2 p = wpos.xz;
	float n4 = texture(noise_tex, p * 0.23 + 0.71).r;
	float n1 = texture(noise_tex, p * 0.9 + 0.13).r;
	vec3 uvw = vec3(p / 1.9, 5.0);
	vec3 g = texture(albedo_arr, uvw).rgb;
	vec2 rh = texture(rh_arr, uvw).rg;
	vec2 n = texture(normal_arr, uvw).xy * 2.0 - 1.0;
	vec3 mi = textureLod(albedo_arr, uvw, 9.0).rgb;
	vec3 c = vec3(0.165, 0.150, 0.122) * mix(vec3(1.0), g / max(mi, vec3(0.02)), 0.7);
	// dicht am Asphalt fest gefahren, nach außen wächst Gras durch
	float gruen = smoothstep(0.25, 1.35, UV.x + (n4 - 0.5) * 1.1 + (n1 - 0.5) * 0.7);
	ALPHA = clamp((1.0 - gruen) * 1.25 - (1.0 - rh.y) * 0.25, 0.0, 1.0) * smoothstep(1.5, 1.2, UV.x) * (1.0 - smoothstep(190.0, 250.0, -VERTEX.z));
	float film = smoothstep(0.1, 0.8, wetness);
	ALBEDO = c * (1.0 - 0.35 * film);
	ROUGHNESS = mix(0.95, 0.6, film);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(n.x * 0.8, 1.0, -n.y * 0.8)), 0.0)).xyz);
}
