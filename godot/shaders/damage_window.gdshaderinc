// Letzter Schritt des Bahnfensters am beschädigten Wagen. Die Scheibe bleibt undurchsichtig (scheinbarer Innenraum),
// deshalb liegt das Spinnennetz als heller Bruch auf der Fläche. Verbundglas behält seine Form: feine Strahlen und Ringe um den
// Einschlag, sonst bleibt es klar. Gekippte Scherben spiegelten den Himmel verschieden und ergaben graue Fächer.
for (int d_i = 0; d_i < 4; d_i++) {
	vec4 d_s = dmg_pane[d_i];
	vec3 d_half = dmg_box[d_i].xyz + 0.03;
	if (dmg_box[0].w < 0.5 && d_s.w > 0.01 && dmg_box[d_i].y > 0.01 && all(lessThan(abs(dmg_p - dmg_box[d_i + 4].xyz), d_half))) {
		float d_px = length(VERTEX) * 0.0011;
		vec3 d_n = normalize(dmg_n);
		vec2 d_q = dmg_plane(dmg_p, d_n);
		vec2 d_d = d_q - dmg_plane(d_s.xyz, d_n);
		float d_r = length(d_d);
		vec4 d_w = dmg_web(d_d, d_s.w, d_px, fract(dmg_seed + 0.13 + 0.37 * float(d_i)));
		// feiner Bruchstaub in der Folie, höchstens 30 cm weit
		float d_veil = 0.10 * (1.0 - smoothstep(0.06, 0.30, d_r)) * (0.6 + 0.8 * texture(dmg_tex, d_q * 3.1 + dmg_seed).g);
		float d_wh = clamp(d_w.x * 0.85 + d_w.y * (0.55 + 0.35 * dmg_hash(floor(d_q * 260.0))) + d_veil, 0.0, 1.0);
		ALBEDO = mix(ALBEDO, vec3(0.50, 0.53, 0.53), d_wh * 0.72);
		EMISSION *= 1.0 - 0.6 * d_wh;
		ROUGHNESS = mix(ROUGHNESS, 0.45, d_wh);
		NORMAL = normalize(NORMAL + vec3(d_w.zw * 0.06 * (1.0 - smoothstep(0.05, 0.18, d_r)), 0.0));
	}
}
