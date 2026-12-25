// Letzter Schritt des Leuchten-Shaders am beschädigten Wagen: jede Leuchte fällt für sich aus, kurz davor flackert sie.
{
	int d_pn = dmg_id.y;
	float d_w = d_pn >= 0 && d_pn < DMG_PANES ? dmg_pane[d_pn].w : 0.0;
	if (dmg_ids < 0.5) {
		d_w = smoothstep(0.25, 0.6, dmg_f.x);              // Bahn: Leuchte liegt im eingedrückten Bereich
		if (dmg_box[0].w > 0.5 && dmg_p.y < 1.4) {
			// Bus: vier Leuchtengruppen nach ihrer Ecke, derselbe Wert schaltet den Lichtkegel
			int d_li = (dmg_p.z > dmg_lo.z + 0.5 * dmg_size.z ? 2 : 0) + (dmg_p.x > 0.0 ? 1 : 0);
			EMISSION *= dmg_lamp[d_li];
			d_w = dmg_lamp[d_li] < 0.01 ? 1.0 : 0.0;
		}
	}
	vec3 d_ch = dmg_char(dmg_p, normalize(dmg_n));
	float d_so = max(d_ch.x * 0.8, d_ch.y);
	d_w = max(d_w, d_ch.y);
	if (d_w > 0.25) {
		// der Lichtkegel des Wagens folgt demselben Wert (CarDamage.lamp_light)
		EMISSION *= d_w > 0.6 ? 0.0 : (d_pn >= 8 && d_pn <= 11 ? dmg_lamp[d_pn - 8] : 1.0);
		ALBEDO *= mix(1.0, 0.35, smoothstep(0.5, 0.9, d_w));
		ROUGHNESS = mix(ROUGHNESS, 0.5, smoothstep(0.5, 0.9, d_w));
	}
	if (d_so > 0.01) {
		ALBEDO = mix(ALBEDO, vec3(0.022, 0.020, 0.019), d_so * 0.96);
		ROUGHNESS = mix(ROUGHNESS, 0.88, d_so);
		SPECULAR = mix(SPECULAR, 0.10, d_so);
		EMISSION *= 1.0 - d_so;
	}
}
