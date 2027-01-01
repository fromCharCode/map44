shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never;
// Netze und Zäune der Sportplätze, gerechnet statt als Bild: nah einzelne Fäden, fern ein gleichmäßiger Schleier ohne Flimmern.
// UV in Metern (x längs, y hoch), COLOR.rgb Farbe (sRGB), COLOR.a = Art / 7: 1 Ballfangnetz 12 cm, 2 Tornetz 11 cm, 3 Stabmatte 5 x 20 cm, 4 Maschendraht 5 cm
void fragment() {
	int art = int(COLOR.a * 7.0 + 0.5);
	vec2 p = UV;
	vec2 m = vec2(0.12);
	vec2 d = vec2(0.0018);
	if (art == 2) { m = vec2(0.11); d = vec2(0.0024); }
	else if (art == 3) { m = vec2(0.05, 0.20); d = vec2(0.0028, 0.0060); }
	else if (art == 4) { p = vec2(UV.x + UV.y, UV.x - UV.y) * 0.7071; m = vec2(0.05); d = vec2(0.0016); }
	vec2 fw = max(fwidth(p), vec2(1e-5));
	vec2 e = (0.5 - abs(fract(p / m) - 0.5)) * m;
	vec2 f = clamp((d - e) / fw + 0.5, vec2(0.0), vec2(1.0)) * min(vec2(1.0), 2.0 * d / fw);
	vec2 mittel = 2.0 * d / m;
	vec2 fern = smoothstep(vec2(0.35), vec2(0.9), fw / m);
	f = mix(f, mittel, fern);
	ALBEDO = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	ALPHA = clamp(1.0 - (1.0 - f.x) * (1.0 - f.y), 0.0, 1.0);
	ROUGHNESS = 0.7;
	SPECULAR = 0.3;
}
