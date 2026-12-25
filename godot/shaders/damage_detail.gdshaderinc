// Letzter Schritt des Anbauteile-Shaders am beschädigten Wagen: Risse und Löcher in Kunststoff, Schrammen, Falten, Ruß.
{
	float d_px = length(VERTEX) * 0.0011;
	vec3 d_n = normalize(dmg_n);
	int d_part = dmg_id.x;
	float d_fold = clamp(dmg_f.x, 0.0, 1.0);
	bool d_plastic = d_part == 7 || d_part == 8 || (d_part >= 17 && d_part <= 21) || d_part == 13 || d_part == 14;
	if (d_plastic && dmg_torn(dmg_p, d_n, dmg_flag[d_part].y * smoothstep(0.05, 0.40, d_fold + dmg_flag[d_part].w), d_px)) {
		discard;
	}
	if (d_fold > 0.004 && dmg_wheel < 0.5) {
		float d_near = (1.0 - smoothstep(0.004, 0.016, d_px)) * smoothstep(0.02, 0.30, d_fold) * (dmg_id.z == 2 ? 0.8 : 0.4);
		vec4 d_fo = dmg_folds(dmg_p, dmg_f, d_near, max(log2(d_px * 45.0), 0.0));
		float d_h = max(dot(dmg_out(dmg_p), d_n), 0.25);
		NORMAL = dmg_bump(NORMAL, dFdx(VERTEX), dFdy(VERTEX), dot(d_fo.xyz, dFdx(dmg_p)) * d_h, dot(d_fo.xyz, dFdy(dmg_p)) * d_h);
	}
	vec4 d_m = dmg_wheel < 0.5 ? dmg_marks(dmg_p, d_n) : vec4(0.0);
	if (dmg_id.z == 0 && dot(d_m, vec4(1.0)) > 0.008) {
		vec2 d_q = dmg_plane(dmg_p, d_n);
		vec4 d_t = texture(dmg_tex, d_q * 1.9 + dmg_seed);
		vec4 d_u = texture(dmg_tex, d_q * 6.7 + dmg_seed * 3.0);
		float d_s = smoothstep(1.08 - 0.85 * d_m.r, 1.22 - 0.85 * d_m.r, 0.62 * d_t.r + 0.38 * d_u.r + 0.10);
		// Kunststoff wird in Schrammen heller und matt, Chrom verliert den Spiegel
		ALBEDO = mix(ALBEDO, METALLIC > 0.5 ? vec3(0.34) : ALBEDO + vec3(0.10), d_s * 0.8);
		ROUGHNESS = mix(ROUGHNESS, 0.62, d_s);
		METALLIC *= 1.0 - 0.6 * d_s;
		float d_w = d_m.g * smoothstep(0.7, 1.0, d_t.b + d_m.g * 0.5);
		ALBEDO = mix(ALBEDO, dmg_rub, d_w * 0.7);
	}
	// am Rad ist dmg_burn schon der Wert dieses Rades (CarDamage.set_burn)
	float d_so = dmg_burn;
	float d_ox = 0.0;
	if (dmg_wheel < 0.5) {
		vec3 d_ch = dmg_char(dmg_p, d_n);
		d_so = max(max(d_ch.x * 0.85, d_ch.y), d_m.b);
		d_ox = d_plastic ? 0.0 : d_ch.z;
	}
	if (d_so > 0.01) {
		vec4 d_u = texture(dmg_tex, dmg_plane(dmg_p, d_n) * 1.7 + dmg_seed);
		vec3 d_k = mix(vec3(0.022, 0.021, 0.020), mix(vec3(0.088, 0.036, 0.018), vec3(0.082, 0.076, 0.071), smoothstep(0.25, 0.80, d_u.b)), d_ox * smoothstep(0.30, 0.95, d_u.g) * 0.75);
		ALBEDO = mix(ALBEDO, d_k, clamp(d_so * 1.3, 0.0, 0.97));
		ROUGHNESS = mix(ROUGHNESS, 0.92, d_so);
		SPECULAR = mix(SPECULAR, 0.12, d_so);
		METALLIC *= 1.0 - d_so;
		EMISSION *= 1.0 - d_so;
		// Blanke Felgen (car_detail, vehicle_part mit rim = 1) schalten das Umgebungslicht über AO fast ab und bringen ihre Spiegelung
		// über EMISSION selbst mit. Unter Ruß fällt die Spiegelung weg, ohne Umgebungslicht bliebe ein schwarzes Loch im Radhaus
		if (dmg_wheel > 0.5) {
			AO = max(AO, 0.55 * d_so);
		}
	}
}
