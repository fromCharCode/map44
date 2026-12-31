shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Wirbelschleppen an Pfeilern und Kielwasser der Dampfer: Schaumfäden und Schlieren über dem Wasser.
// UV = (Meter ab Bug bzw. Vorlage, Meter quer), UV2 = (Länge des Körpers, halbe Breite),
// COLOR = (Fließrichtung r g, Anteil der Länge b, Stärke a).

uniform sampler2D ripple_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float speed = 0.9;
uniform float strength = 1.0;

void fragment() {
	float x = UV.x;
	float y = abs(UV.y);
	float body = UV2.x;
	float hw = UV2.y;
	vec2 q = vec2(x - TIME * speed, UV.y + 0.25 * sin(x * 0.9 - TIME * 1.4) * COLOR.b);
	// lange, schmale Fäden in Fließrichtung: Mit fast gleich breiten wie langen Flecken sah der Schaum wie Konfetti aus
	float a = texture(ripple_tex, q * vec2(0.040, 0.34)).b;
	float b = texture(ripple_tex, q * vec2(0.110, 0.93) + 0.4).b;
	float patches = texture(ripple_tex, q * vec2(0.013, 0.05) + 0.7).b;
	float tex = a * 0.50 + b * 0.35 + patches * 0.15;
	// Scherlinie: läuft an der Körperseite entlang und fächert dahinter auf
	float after = max(x - body, 0.0);
	float edge = hw * 0.92 + after * 0.055;
	float shear = exp(-pow(abs((y - edge) / (0.16 + after * 0.05)), 2.0));
	float core = (1.0 - smoothstep(edge * 0.55, edge + 0.4, y)) * smoothstep(0.0, 1.0, after);
	float front = exp(-pow(abs((x - 1.0) / 0.45), 2.0)) * (1.0 - smoothstep(hw * 0.6, hw * 1.25, y));
	float fade = 1.0 - smoothstep(0.35, 1.0, COLOR.b);
	float f = (shear * 0.75 + core * 0.55) * fade + front * 0.8;
	float foam = f * smoothstep(0.50, 0.80, tex + f * 0.08);
	ALBEDO = vec3(0.42, 0.42, 0.37);
	ROUGHNESS = 0.75;
	SPECULAR = 0.2;
	ALPHA = clamp(foam * 0.50 * strength * COLOR.a, 0.0, 0.8);
}
