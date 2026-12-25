shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Verzinkter Stabgitterzaun: senkrechte Stäbe alle 5 cm, waagerechte Doppelstäbe alle 20 cm. Die Deckung wird je Bildpunkt aus den Maßen
// gerechnet, damit das Gitter aus der Ferne als gleichmäßiger Schleier steht und nicht flimmert.

global uniform float wetness;

uniform vec3 farbe = vec3(0.36, 0.38, 0.38);
uniform vec4 stab = vec4(0.05, 0.005, 0.20, 0.014);   // Abstand und Breite der senkrechten, dann der waagerechten Stäbe

float deckung(float x, float p, float b, float w) {
	float f = abs(fract(x / p + 0.5) - 0.5) * p;
	return w > p ? b / p : clamp((0.5 * b + 0.5 * w - f) / w, 0.0, min(1.0, b / w));
}

void fragment() {
	vec2 f = max(fwidth(UV), vec2(0.0003));
	float s = deckung(UV.x, stab.x, stab.y, f.x);
	float q = stab.z > 0.0 ? deckung(UV.y, stab.z, stab.w, f.y) : 0.0;
	// Schräg gesehen stehen die runden Stäbe dichter, der Schleier wird bis zur doppelten Deckung kräftiger
	float schraeg = 1.0 / max(abs(dot(NORMAL, VIEW)), 0.4);
	ALPHA = clamp(1.0 - (1.0 - min(s * schraeg, 1.0)) * (1.0 - q), 0.0, 1.0);
	ALBEDO = farbe;
	METALLIC = 0.45;
	ROUGHNESS = mix(0.5, 0.3, wetness);
}
