shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Verwittertes, geöltes Hartholz der Parkbänke (scripts/street_life.gd): Maserung längs der Latten (x-Achse des Modells),
// Oberseiten ausgegraut, Kanten dunkler. Ersetzt die orangefarbene, quer laufende Textur des Modells.

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap_anisotropic, repeat_enable;

varying vec3 op;
varying vec3 on;
varying flat vec2 seed;

void vertex() {
	op = VERTEX;
	on = NORMAL;
	seed = MODEL_MATRIX[3].xz * 0.137;
}

void fragment() {
	float side = abs(on.y) > 0.6 ? op.z : op.y;
	float plank = floor((op.y * 0.83 + op.z) / 0.115);
	vec2 q = vec2(op.x * 0.16 + fract(plank * 0.37 + seed.x) * 7.0, side * 1.9 + seed.y);
	float g = texture(noise_tex, q).r;                                // Jahresringe, lang gezogen
	float f = texture(noise_tex, q * vec2(3.0, 9.0) + 0.37).r;         // Fasern
	float grey = smoothstep(0.35, 0.75, texture(noise_tex, vec2(op.x * 0.3, plank * 0.21) + seed).r + 0.25 * max(on.y, 0.0));
	vec3 wood = mix(vec3(0.105, 0.052, 0.026), vec3(0.205, 0.112, 0.058), smoothstep(0.30, 0.70, g));
	wood = mix(wood, vec3(0.185, 0.165, 0.142) * mix(0.7, 1.15, g), grey * 0.62);
	float crack = smoothstep(0.70, 0.76, f) * smoothstep(0.45, 0.65, g);
	wood *= mix(0.80, 1.12, f) * (1.0 - 0.55 * crack);
	float film = smoothstep(0.1, 0.8, wetness);
	ALBEDO = wood * (1.0 - 0.45 * film);
	ROUGHNESS = mix(mix(0.62, 0.86, grey), 0.28, film);
	SPECULAR = 0.35;
}
