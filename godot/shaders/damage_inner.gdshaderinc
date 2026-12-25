// Letzter Schritt des Fahrgastraum-Shaders am beschädigten Bus. Verformt wird er wie das Blech davor (damage_core), sonst stünde die
// Innenwand nach einem Treffer durch die Außenwand. Kratzer und Fremdlack gehören nur auf die Außenseite, hier zählt allein der Brand.
{
	vec3 d_ch = dmg_char(dmg_p, normalize(dmg_n));
	float d_so = max(d_ch.x * 0.85, d_ch.y);
	if (d_so > 0.01) {
		ALBEDO = mix(ALBEDO, vec3(0.024, 0.022, 0.021), d_so * 0.96);
		ROUGHNESS = mix(ROUGHNESS, 0.90, d_so);
		SPECULAR = mix(SPECULAR, 0.12, d_so);
		METALLIC *= 1.0 - d_so;
		EMISSION *= 1.0 - d_so;
	}
}
