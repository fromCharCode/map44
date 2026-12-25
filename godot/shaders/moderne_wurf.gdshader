shader_type spatial;
render_mode unshaded, cull_disabled;

// Fläche, die nur Schatten wirft: Durchscheinende Lamellen stehen nicht in der Schattenkarte, ihr Schatten soll trotzdem auf den Platz fallen

void fragment() {
	if (!IN_SHADOW_PASS) {
		discard;
	}
}
