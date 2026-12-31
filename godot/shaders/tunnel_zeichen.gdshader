shader_type spatial;
render_mode specular_disabled;
// Schilder, Fahrstreifensignale und Leuchten der Straßentunnel: Bild aus dem Sammelblatt, COLOR.rgb = Tönung, COLOR.a = Stärke des Eigenlichts / 8
global uniform float night;
uniform sampler2D blatt : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

void fragment() {
	vec4 t = texture(blatt, UV);
	ALBEDO = t.rgb * COLOR.rgb;
	ROUGHNESS = 0.5;
	EMISSION = t.rgb * COLOR.rgb * COLOR.a * 8.0 * mix(1.0, 0.45, night);
	if (t.a < 0.5) {
		discard;
	}
}
