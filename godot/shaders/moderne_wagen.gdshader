shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Neuwagen hinter Glas (tools/blender/moderne/vwlib.py, wagen): einfache Formen, ein einziger Werkstoff für Hunderte von Wagen.
//   COLOR.g Teil in Fünfteln: Lack, Scheibe, Reifen, Scheinwerfer, Rücklicht, Felge; COLOR.b Lackfarbe in Achteln
//   COLOR.r gebackene Verdeckung, COLOR.a gebackenes Lampenlicht wie in moderne_innen.gdshader

uniform float raum_licht = 0.5;                       // setzt moderne.gd mit der Uhrzeit
uniform vec3 lampe = vec3(1.0, 0.95, 0.87);

void fragment() {
	const vec3 lack[8] = vec3[](vec3(0.74, 0.74, 0.73), vec3(0.44, 0.45, 0.46), vec3(0.17, 0.175, 0.18), vec3(0.050, 0.053, 0.058),
		vec3(0.014, 0.014, 0.015), vec3(0.020, 0.075, 0.300), vec3(0.030, 0.220, 0.300), vec3(0.360, 0.018, 0.016));
	int teil = int(floor(COLOR.g * 5.0 + 0.5));
	vec3 c = lack[clamp(int(COLOR.b * 8.0), 0, 7)];
	float r = 0.22;
	float s = 0.5;
	float m = 0.0;
	if (teil == 1) {
		c = vec3(0.012, 0.014, 0.015);
		r = 0.06;
		s = 0.65;
	} else if (teil == 2) {
		c = vec3(0.016);
		r = 0.85;
		s = 0.3;
	} else if (teil == 3) {
		c = vec3(0.46, 0.48, 0.50);
		r = 0.12;
	} else if (teil == 4) {
		c = vec3(0.26, 0.012, 0.010);
		r = 0.15;
	} else if (teil == 5) {
		c = vec3(0.46, 0.465, 0.47);
		r = 0.30;
		m = 0.6;
	}
	float ao = COLOR.r;
	ALBEDO = c;
	ROUGHNESS = r;
	SPECULAR = s;
	METALLIC = m;
	AO = ao;
	AO_LIGHT_AFFECT = 0.4;
	float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
	// Klarlack: ein Rest der Deckenleuchten spiegelt sich auch auf dunklen Wagen
	float glanz = teil <= 1 ? 0.035 * pow(abs(clamp(1.0 - dot(NORMAL, VIEW), 0.0, 1.0)), 2.0) + 0.010 : 0.0;
	EMISSION = (c + glanz) * lampe * (e * raum_licht * mix(0.75, 1.0, ao));
}
