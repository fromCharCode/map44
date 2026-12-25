shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;
// Funken: gestreckte Striche entlang der Flugrichtung, glühen von weißgelb nach dunkelrot aus
uniform float bright = 9.0;                 // Schlagfunken gleißen, Glutflocken über einem Brand glimmen nur
uniform float warm = 0.0;                   // 0 weißgelb, 1 rot von Anfang an
varying float age;
void vertex() {
	age = INSTANCE_CUSTOM.y;
}
void fragment() {
	float x = abs(UV.x * 2.0 - 1.0);
	float y = 1.0 - UV.y;
	float k = (1.0 - x * x) * smoothstep(0.0, 0.7, y) * smoothstep(1.0, 0.85, y);
	vec3 c = mix(vec3(1.0, 0.72, 0.38), vec3(1.0, 0.18, 0.02), clamp(smoothstep(0.1, 0.8, age) + warm, 0.0, 1.0));
	ALBEDO = c * k * mix(bright, min(bright, 0.6), smoothstep(0.0, 1.0, age));
	ALPHA = k * (1.0 - age * age);
}
