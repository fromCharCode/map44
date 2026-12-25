shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Schienen (scripts/roads.gd _rail). UV = (quer, längs) in m, UV2 = (Breite, Art).
// Art 0/1: Rillenschiene bündig in der Fahrbahn, UV.x von innen nach außen (1 = gespiegelt),
// Art 2: Kopf der Vignolschiene, Art 3: Steg/Flanke.

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;

varying vec3 wpos;
varying vec3 side_n;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 to = CAMERA_POSITION_WORLD - wpos;
	if (UV2.y < 1.5) {
		VERTEX += to * clamp(0.003 + 0.015 / max(length(to), 1.0), 0.0, 0.025);
	}
}

// 1 innerhalb [a, b], Übergang ein Bildpunkt
float band(float x, float a, float b, float w) {
	return clamp((min(x - a, b - x)) / w + 0.5, 0.0, 1.0);
}

void fragment() {
	float n4 = texture(noise_tex, wpos.xz * 0.23 + 0.71).r;
	float nl = texture(noise_tex, vec2(UV.y * 0.9, UV.x * 3.0)).r;
	float w = max(fwidth(UV.x), 0.0015);
	vec3 rust = mix(vec3(0.055, 0.032, 0.020), vec3(0.115, 0.066, 0.038), nl);
	vec3 col = rust;
	float metal = 0.0;
	float rough = 0.88;
	float ao = 1.0;
	float tilt = 0.0;
	float film = smoothstep(0.1, 0.8, wetness);
	if (UV2.y < 1.5) {
		float x = UV2.y > 0.5 ? UV2.x - UV.x : UV.x;
		float s = UV2.y > 0.5 ? -1.0 : 1.0;
		float lip = band(x, 0.016, 0.030, w);
		float groove = band(x, 0.030, 0.0675, w);
		float head = band(x, 0.0675, 0.124, w);
		// Bitumenverguss beiderseits
		col = vec3(0.028, 0.027, 0.026) * mix(0.8, 1.5, n4);
		rough = 0.62;
		vec3 dirt = vec3(0.020, 0.017, 0.013) * mix(0.6, 1.4, nl);
		col = mix(col, dirt, groove);
		rough = mix(rough, 0.95, groove);
		ao = 1.0 - 0.75 * groove;
		// Fahrspiegel: blank, zu den Rändern matt
		float shine = smoothstep(0.0675, 0.078, x) * (1.0 - smoothstep(0.108, 0.122, x));
		shine *= mix(0.75, 1.0, nl);
		vec3 steel = mix(rust * 1.6, vec3(0.64, 0.63, 0.61), shine);
		col = mix(col, steel, head);
		metal = head * shine * 0.85;
		rough = mix(rough, mix(0.65, 0.30, shine), head);
		vec3 lipc = mix(rust * 1.3, vec3(0.33, 0.32, 0.31), 0.55);
		col = mix(col, lipc, lip);
		metal = mix(metal, 0.6, lip);
		rough = mix(rough, 0.48, lip);
		tilt = s * (0.35 * (smoothstep(0.110, 0.124, x) - (1.0 - smoothstep(0.0675, 0.076, x))) * head);
	} else if (UV2.y < 2.5) {
		float x = UV.x / UV2.x;
		float shine = smoothstep(0.06, 0.24, x) * (1.0 - smoothstep(0.76, 0.94, x)) * mix(0.8, 1.0, nl);
		col = mix(rust * 1.3, vec3(0.64, 0.63, 0.61), shine);
		metal = shine * 0.85;
		rough = mix(0.8, 0.26, shine);
	} else {
		col = rust * mix(1.0, 0.55, UV.x / UV2.x);
		ao = mix(1.0, 0.5, UV.x / UV2.x);
	}
	ALBEDO = col * (1.0 - 0.35 * film * (1.0 - metal));
	METALLIC = metal;
	ROUGHNESS = mix(rough, min(rough, 0.24), film);
	SPECULAR = 0.4;
	AO = ao;
	AO_LIGHT_AFFECT = 0.8;
	if (UV2.y < 2.5) {
		// quer zur Schiene: Richtung aus dem Bildgradienten von UV.x
		vec3 gx = dFdx(wpos) * dFdx(UV.x) + dFdy(wpos) * dFdy(UV.x);
		gx.y = 0.0;
		vec3 q = length(gx) > 1e-9 ? normalize(gx) : vec3(0.0);
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(0.0, 1.0, 0.0) + q * tilt), 0.0)).xyz);
	} else {
		vec3 nn = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
		NORMAL = nn * sign(dot(nn, -VERTEX) + 1e-6);
	}
}
