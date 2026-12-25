shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Laternenglas der Elbbrücken: tags rauchiges Klarglas (Blaues Wunder) oder Opal (Augustusbrücke), nachts leuchtend mit
// hellem Kern. Die Helligkeit folgt der globalen Größe night, eigene Schaltung ist nicht nötig.

global uniform float night;
uniform vec3 glass : source_color = vec3(0.33, 0.29, 0.26);
uniform vec3 glow : source_color = vec3(1.0, 0.80, 0.52);
uniform float strength = 5.0;
uniform float day_glow = 0.10;                                // durchscheinendes Tageslicht

void fragment() {
	float facing = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	ALBEDO = glass * mix(1.0, 0.25, night);
	ROUGHNESS = 0.16;
	SPECULAR = 0.55;
	EMISSION = glow * strength * night * mix(0.22, 1.0, facing * facing) + glass * day_glow * (1.0 - night);
}
