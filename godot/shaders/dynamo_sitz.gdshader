shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Einzelne Schalensitze im Rudolf-Harbig-Stadion (MultiMesh). INSTANCE_CUSTOM: Farbe linear, a Zufall. COLOR.r läuft von der Vorderkante zur Lehne.

global uniform float night;
uniform float flutlicht = 1.0;
varying flat vec4 v_c;
varying float v_p;

void vertex() {
	v_c = INSTANCE_CUSTOM;
	v_p = COLOR.r;
}

void fragment() {
	// Mulde zwischen Sitz und Lehne liegt im Schatten, oben in der Lehne sitzt der Griff
	float mulde = 1.0 - 0.45 * smoothstep(0.26, 0.48, v_p) * (1.0 - smoothstep(0.50, 0.72, v_p));
	float griff = step(abs(UV.x - 0.5), 0.14) * step(0.86, v_p) * step(v_p, 0.94);
	vec3 c = v_c.rgb * (0.90 + 0.16 * v_c.a) * mulde * (1.0 - 0.8 * griff);
	if (!FRONT_FACING) { c *= 0.55; }
	ALBEDO = c;
	ROUGHNESS = 0.42;
	SPECULAR = 0.45;
	AO = 0.62 * mulde;
	EMISSION = c * vec3(0.94, 0.98, 1.0) * (flutlicht * night * (FRONT_FACING ? 0.62 : 0.25));
}
