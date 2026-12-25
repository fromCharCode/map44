shader_type canvas_item;
// Zurückhaltende Nachbearbeitung wie bei einer Kamera: leichte Vignette, feines Filmkorn in den Mitteltönen,
// begrenztes Nachschärfen gegen die Weichheit von TAA/FSR. Keine Farbsäume, keine Farbverfälschung.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear, repeat_disable;
uniform float vignette : hint_range(0.0, 1.0) = 0.10;
uniform float grain : hint_range(0.0, 0.2) = 0.010;
uniform float sharpen : hint_range(0.0, 1.5) = 0.32;

float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - 0.5;
	float r2 = dot(c, c);
	vec3 col = texture(screen_tex, uv).rgb;
	// Nachschärfen (Kreuz aus 4 Nachbarn), auf den Wertebereich der Nachbarn begrenzt: keine hellen Säume an Kanten
	vec2 px = SCREEN_PIXEL_SIZE;
	vec3 a = texture(screen_tex, uv + vec2(px.x, 0.0)).rgb;
	vec3 b = texture(screen_tex, uv - vec2(px.x, 0.0)).rgb;
	vec3 d = texture(screen_tex, uv + vec2(0.0, px.y)).rgb;
	vec3 e = texture(screen_tex, uv - vec2(0.0, px.y)).rgb;
	vec3 lo = min(min(min(a, b), min(d, e)), col);
	vec3 hi = max(max(max(a, b), max(d, e)), col);
	vec3 sh = col + (col - (a + b + d + e) * 0.25) * sharpen;
	col = clamp(sh, lo - 0.012, hi + 0.012);
	col *= 1.0 - vignette * smoothstep(0.10, 0.62, r2 * 1.7);
	float g = hash(floor(FRAGCOORD.xy) + fract(TIME) * 61.0) - 0.5;
	float l = dot(col, vec3(0.299, 0.587, 0.114));
	col += g * grain * (0.35 + 0.65 * smoothstep(0.0, 0.3, l)) * (1.0 - 0.7 * l);
	COLOR = vec4(col, 1.0);
}
