shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;

// Fahrbahnmarkierung als abgenutzter Farb- bzw. Plastikauftrag auf dem Asphalt (scripts/roads.gd).
// UV = (quer, längs) in m, UV2.x = Breite. Abrieb folgt den Körnern des Asphalts: auf den Kuppen fehlt die Farbe zuerst.

global uniform float wetness;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// entlang des Sehstrahls etwas zum Auge: Lage im Bild bleibt gleich, nur die Tiefe gewinnt gegen das Gelände
	vec3 to = CAMERA_POSITION_WORLD - wpos;
	VERTEX += to * clamp(0.004 + 0.02 / max(length(to), 1.0), 0.0, 0.03);
}

void fragment() {
	vec2 p = wpos.xz;
	float px = max(length(dFdx(p)), length(dFdy(p)));
	float n4 = texture(noise_tex, p * 0.23 + 0.71).r;
	float n1 = texture(noise_tex, p * 0.9 + 0.13).r;
	float n21 = texture(noise_tex, p * 0.047 + 0.3).r;
	vec3 uvw = vec3(p / 2.2, 0.0);
	vec2 rh = texture(rh_arr, uvw).rg;
	vec2 n = texture(normal_arr, uvw).xy * 2.0 - 1.0;
	float fine = 1.0 - smoothstep(0.006, 0.04, px);
	// Abnutzung: großräumig je Straßenstück, darin Flecken; Risse und fehlende Schollen
	float wear = clamp(0.26 + (n21 - 0.5) * 1.1 + (n4 - 0.5) * 0.9 + (n1 - 0.5) * 0.7, 0.0, 0.9);
	float grain = mix(0.5, rh.y, fine);
	float keep = 1.0 - smoothstep(0.0, 0.35, wear - (1.0 - grain) * 0.75 - 0.18);
	vec3 crk = texture(albedo_arr, vec3(p / 8.0 * 2.3, 13.0)).rgb;
	keep *= 1.0 - 0.7 * crk.r * fine;
	// Kanten: Auftrag endet auf den Körnern leicht ausgefranst, in der Ferne genau ein Bildpunkt weich
	float e = min(UV.x, UV2.x - UV.x);
	float w = fwidth(UV.x);
	keep *= smoothstep(-0.5 * w, 0.5 * w + 0.002, e - 0.005 * (1.0 - grain) * fine);
	vec3 c = mix(vec3(0.60, 0.59, 0.55), vec3(0.36, 0.345, 0.315), clamp(wear * 0.9 + (n4 - 0.5) * 0.5, 0.0, 1.0));
	c *= mix(1.0, 0.82 + 0.3 * rh.y, fine);
	float film = smoothstep(0.1, 0.8, wetness);
	ALBEDO = c * (1.0 - 0.22 * film);
	ROUGHNESS = mix(0.72, 0.22, film);
	SPECULAR = 0.35;
	vec3 nw = normalize(vec3(n.x * 0.55, 1.0, -n.y * 0.55) * vec3(1.0 - film * 0.6, 1.0, 1.0 - film * 0.6));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ALPHA = keep * 0.94;
}
