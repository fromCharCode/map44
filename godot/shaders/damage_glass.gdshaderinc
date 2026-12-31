// Letzter Schritt des Glas-Shaders am beschädigten Wagen. Verbundglas (Front) reißt als Spinnennetz und bleibt stehen,
// Einscheibenglas (Seiten, Heck) zerfällt in Krümel, Leuchtengläser brechen in Scherben.
{
	int d_pn = dmg_id.y;
	float d_edge = dmg_edge;
	if (dmg_ids < 0.5) {
		if (d_pn > 0 && d_pn < 8) {
			vec3 d_b = dmg_box[d_pn].xyz - abs(dmg_p - dmg_pane[d_pn].xyz);
			d_edge = min(d_b.x, min(d_b.y, d_b.z));
		} else if (distance(dmg_p, dmg_pane[0].xyz) < 1.6 && (dmg_box[0].w < 0.5 || abs(dmg_n.z) > 0.35)) {
			d_pn = 0;                                      // Bus, Bahn: ein Spinnennetz an der Einschlagstelle
		}
	}
	if (d_pn >= 0 && d_pn < DMG_PANES) {
		vec4 d_s = dmg_pane[d_pn];
		if (d_s.w > 0.01) {
			float d_px = length(VERTEX) * 0.0011;
			vec3 d_n = normalize(dmg_n);
			vec2 d_q = dmg_plane(dmg_p, d_n);
			vec2 d_d = d_q - dmg_plane(d_s.xyz, d_n);
			float d_line = 0.0;
			float d_core = 0.0;
			vec2 d_tilt = vec2(0.0);
			if (d_pn == 0) {
				vec4 d_w = dmg_web(d_d, d_s.w, d_px, fract(dmg_seed + 0.13));
				d_line = d_w.x;
				d_core = d_w.y;
				d_tilt = d_w.zw * smoothstep(0.02, 0.3, d_s.w) * (1.0 - smoothstep(0.12, 0.40, length(d_d)));
				if (d_s.w > 0.55) {
					vec4 d_w2 = dmg_web(d_q - dmg_plane(d_s.xyz + vec3(0.42 * (fract(dmg_seed * 3.1) - 0.5), 0.0, 0.0), d_n), d_s.w - 0.4, d_px, fract(dmg_seed * 2.7));
					d_line = max(d_line, d_w2.x);
					d_core = max(d_core, d_w2.y * 0.7);
				}
			} else if (d_pn >= 8 && d_pn != 13) {
				vec4 d_c = dmg_cells(d_q * 13.0 + float(d_pn) * 3.1 + dmg_seed * 7.0);
				if (d_c.y < smoothstep(0.35, 0.95, d_s.w) * 0.92) {
					discard;
				}
				d_line = 1.0 - smoothstep(0.003, 0.011 + d_px * 10.0, d_c.x);      // Sprünge gut 1 mm breit
				d_tilt = d_c.zw * 0.8;
			} else if (d_s.w > 0.5) {
				float d_hole = (d_s.w - 0.5) * 1.5;
				vec4 d_c = dmg_cells(d_q * 95.0);
				// in der Dichtung bleibt ein schmaler Kranz aus Krümeln stehen, stellenweise ein größeres Stück
				float d_rim = d_edge - 0.003 - 0.026 * pow(max(texture(dmg_tex, d_q * 2.6 + dmg_seed).b, 0.0), 4.0) - 0.006 * d_c.y;
				if (d_s.w >= 1.0 ? d_rim > 0.0 : length(d_d) < d_hole + 0.05 * (d_c.y - 0.5)) {
					discard;
				}
				float d_f = 1.0 - smoothstep(0.0025, 0.009, d_px);
				d_line = mix(0.45, 1.0 - smoothstep(0.05, 0.17, d_c.x), d_f);
				d_tilt = d_c.zw * 0.9 * d_f;
			}
			float d_wh = clamp(d_line * 0.85 + d_core * (0.42 + 0.40 * texture(dmg_tex, d_q * 17.0).g), 0.0, 1.0);
			ALBEDO = mix(ALBEDO, vec3(0.44, 0.47, 0.47), d_wh * 0.72);
			ALPHA = max(ALPHA, d_wh * 0.86);
			ROUGHNESS = mix(ROUGHNESS, 0.45, d_wh);
			NORMAL = normalize(NORMAL + vec3(d_tilt * 0.16, 0.0));
#ifdef DMG_SKY
			// jede Scherbe spiegelt ein anderes Stück Himmel
			vec4 d_sky = car_sky((INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz);
			float d_f0 = 0.16 * gloss * gloss;
			EMISSION = d_sky.rgb * d_sky.a * (d_f0 + (1.0 - d_f0) * pow(max(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 0.0), 5.0)) * (1.0 - 0.8 * d_wh);
#endif
		}
	}
	// Ruß schlägt sich vom Brandherd her auf dem Glas nieder und deckt es am Ende ganz zu
	vec3 d_ch = dmg_char(dmg_p, normalize(dmg_n));
	float d_so = max(d_ch.x * 0.75, d_ch.y);
	if (d_so > 0.005) {
		ALBEDO = mix(ALBEDO, vec3(0.018, 0.016, 0.014), d_so);
		ALPHA = max(ALPHA, d_so * 0.94);
		ROUGHNESS = mix(ROUGHNESS, 0.88, d_so);
		SPECULAR = mix(SPECULAR, 0.08, d_so);
#ifdef DMG_SKY
		EMISSION *= 1.0 - d_so;
		gloss *= 1.0 - d_so;
#endif
	}
}
