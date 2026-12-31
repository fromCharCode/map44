shader_type canvas_item;
// Zurückhaltende Nachbearbeitung wie bei einer Kamera: leichte Vignette, feines Filmkorn in den Mitteltönen,
// begrenztes Nachschärfen gegen die Weichheit von TAA/FSR. Danach die Tonwerte wie bei der Entwicklung eines Fotos: örtlicher Kontrast,
// eine sanfte S-Kurve, Lichter etwas wärmer als Tiefen. AgX allein ließ Straßen, Laub und Schatten in einem engen Band aus Mitteltönen.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable;
global uniform float night;
uniform float ton : hint_range(0.0, 1.5) = 1.0;           // 0 = ohne Entwicklung
uniform float vignette : hint_range(0.0, 1.0) = 0.10;
uniform float grain : hint_range(0.0, 0.2) = 0.010;
uniform float sharpen : hint_range(0.0, 1.5) = 0.32;

const float DREH = 0.46;            // Drehpunkt der S-Kurve, etwa die Helligkeit besonnter Straßen
const float KONTRAST = 0.20;
const float KLARHEIT = 0.24;

float hell(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

vec3 entwickeln(vec3 col, vec2 uv, vec2 punkt, float k) {
	float l = hell(col);
	// Umgebungshelligkeit über rund 60 Bildpunkte aus den verkleinerten Stufen, vier Proben glätten deren Raster
	vec2 q = punkt * 26.0;
	float um = 0.25 * (hell(textureLod(screen_tex, uv + q, 5.0).rgb) + hell(textureLod(screen_tex, uv - q, 5.0).rgb)
		+ hell(textureLod(screen_tex, uv + vec2(q.x, -q.y), 5.0).rgb) + hell(textureLod(screen_tex, uv + vec2(-q.x, q.y), 5.0).rgb));
	float s = clamp(l + clamp(l - um, -0.25, 0.25) * KLARHEIT * k * (1.0 - smoothstep(0.75, 1.0, l)) * smoothstep(0.0, 0.12, l), 0.0, 1.0);
	// Nachts hebt derselbe Bogen die Tiefen an, sonst verschwinden Straßen ohne Laterne im Schwarz
	s = s < DREH ? DREH * pow(max(s / DREH, 0.0), mix(1.0 + KONTRAST * k, 0.80, night)) : 1.0 - (1.0 - DREH) * pow(max((1.0 - s) / (1.0 - DREH), 0.0), 1.0 + KONTRAST * 0.9 * k);
	col *= min(s / max(l, 0.001), 2.5);
	// matte Farben gewinnen mehr als kräftige
	float h = hell(col);
	float mx = max(col.r, max(col.g, col.b));
	float satt = (mx - min(col.r, min(col.g, col.b))) / max(mx, 0.001);
	col = h + (col - h) * (1.0 + 0.16 * k * (1.0 - satt));
	col *= 1.0 + k * (smoothstep(0.35, 0.95, h) * vec3(0.035, 0.009, -0.038) + (1.0 - smoothstep(0.0, 0.45, h)) * vec3(-0.020, 0.0, 0.026));
	return clamp(col, 0.0, 1.0);
}

float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - 0.5;
	float r2 = dot(c, c);
	vec3 col = textureLod(screen_tex, uv, 0.0).rgb;
	// Nachschärfen (Kreuz aus 4 Nachbarn), auf den Wertebereich der Nachbarn begrenzt: keine hellen Säume an Kanten
	vec2 px = SCREEN_PIXEL_SIZE;
	vec3 a = textureLod(screen_tex, uv + vec2(px.x, 0.0), 0.0).rgb;
	vec3 b = textureLod(screen_tex, uv - vec2(px.x, 0.0), 0.0).rgb;
	vec3 d = textureLod(screen_tex, uv + vec2(0.0, px.y), 0.0).rgb;
	vec3 e = textureLod(screen_tex, uv - vec2(0.0, px.y), 0.0).rgb;
	vec3 lo = min(min(min(a, b), min(d, e)), col);
	vec3 hi = max(max(max(a, b), max(d, e)), col);
	vec3 sh = col + (col - (a + b + d + e) * 0.25) * sharpen;
	col = clamp(sh, lo - 0.012, hi + 0.012);
	if (ton > 0.0) {
		col = entwickeln(col, uv, px, ton * mix(1.0, 0.45, night));      // nachts trägt schon die Dunkelheit den Kontrast
	}
	col *= 1.0 - vignette * smoothstep(0.10, 0.62, r2 * 1.7);
	float g = hash(floor(FRAGCOORD.xy) + fract(TIME) * 61.0) - 0.5;
	float l = dot(col, vec3(0.299, 0.587, 0.114));
	col += g * grain * (0.35 + 0.65 * smoothstep(0.0, 0.3, l)) * (1.0 - 0.7 * l);
	COLOR = vec4(col, 1.0);
}
