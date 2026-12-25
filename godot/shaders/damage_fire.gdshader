shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_disabled, unshaded, fog_disabled, shadows_disabled;
// Flammen eines brennenden Motorraums (scripts/damage_fx.gd). Jedes Teilchen steht an einem Spalt und spielt ein
// gerechnetes Feuer ab (tools/damage/fire.py), mehrere überlagern sich zu einem Brand. Die Flamme deckt, statt sich
// aufzuaddieren: Auch viele Lagen hintereinander werden nicht heller als eine dicke Flamme, sonst brennt alles weiß aus.
#include "res://shaders/damage_flame.gdshaderinc"

global uniform float night;
uniform sampler2D flip_tex : filter_linear_mipmap, repeat_disable;       // R Leuchten, G Deckung, BA Bewegung je Bild
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float power = 1.0;                 // 0..1, steuert Höhe und Glut
uniform float play = 2.0;                  // Lebensdauer eines Teilchens (s)
uniform vec3 wind = vec3(0.4, 0.0, 0.15);  // Luftbewegung am Wagen (m/s): Seitenwind und Fahrtwind

const float MV_MAX = 0.10;                 // wie in fire.py
varying float age;
varying flat float rnd;
varying flat float frame;

void vertex() {
	age = INSTANCE_CUSTOM.y;
	rnd = fract(INSTANCE_CUSTOM.x * 0.7331 + float(INSTANCE_ID) * 0.377);
	float s = length(MODEL_MATRIX[1].xyz);
	vec3 o = MODEL_MATRIX[3].xyz;
	vec3 to = CAMERA_POSITION_WORLD - o;
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), vec3(to.x, 0.0, to.z) + vec3(1e-4, 0.0, 0.0)));
	right *= rnd > 0.5 ? 1.0 : -1.0;
	// kleine Flammen laufen schneller ab als große
	frame = rnd * 64.0 + age * play * 30.0 / sqrt(max(s, 0.3));
	// züngelt hoch und fällt wieder in sich zusammen
	float grow = mix(0.40, 1.0, smoothstep(0.0, 0.30, age)) * mix(1.0, 0.45, smoothstep(0.68, 1.0, age));
	float h = VERTEX.y * s * grow;
	float sp = length(wind);
	vec3 lean = wind / max(sp, 0.01) * h * min(0.22 * sp, 2.2) * smoothstep(0.0, 1.0, VERTEX.y);
	h /= 1.0 + 0.05 * sp;                  // der Fahrtwind drückt die Flamme flach nach hinten
	vec3 w = o + right * VERTEX.x * s + vec3(0.0, h, 0.0) + lean;
	MODELVIEW_MATRIX = VIEW_MATRIX;
	VERTEX = w;
}

vec4 cell(vec2 uv, float f) {
	f = mod(f, 64.0);
	return texture(flip_tex, (vec2(mod(f, 8.0), floor(f / 8.0)) + clamp(uv, vec2(0.01), vec2(0.99))) / 8.0);
}

void fragment() {
	float up = 1.0 - UV.y;
	// feine Verwirbelung, die in den kleinen Bildern fehlt
	vec2 q = vec2(UV.x * 1.5 + rnd * 7.0, UV.y * 1.7 + TIME * 0.95);
	vec2 n = vec2(texture(noise_tex, q).r, texture(noise_tex, q * 2.1 + 0.37).r) - 0.5;
	vec2 uv = UV + n * vec2(0.060, 0.045) * smoothstep(0.02, 0.35, up);
	float k = fract(frame);
	float f = floor(frame);
	vec2 ma = (cell(uv, f).ba - 0.5) * 2.0 * MV_MAX;
	vec2 mb = (cell(uv, f + 1.0).ba - 0.5) * 2.0 * MV_MAX;
	vec2 m = mix(cell(uv - ma * k, f).rg, cell(uv + mb * (1.0 - k), f + 1.0).rg, k);
	// Kern orange, Ränder dunkel: die Spanne wird gespreizt, sonst wirkt der Brand von nah wie eine leuchtende Wand
	float glow = clamp(m.r / max(m.g, 0.03), 0.0, 1.0);
	glow = smoothstep(0.10, 1.05, glow * (0.84 + 0.20 * power) + n.y * 0.42 + n.x * 0.16);
	float cover = clamp(m.g * 1.12 + (n.x + n.y) * 0.45 * m.g, 0.0, 1.0);
	// unten schmal und rund: die Flamme tritt aus einem Spalt, der gerechnete Brandherd ist breiter als er
	float x = abs(UV.x * 2.0 - 1.0) + n.x * 0.30;
	float wide = mix(0.26, 1.10, smoothstep(0.0, 0.42, up));
	cover *= smoothstep(wide, wide * 0.45, x) * smoothstep(0.0, 0.17, up - 0.10 * x + n.y * 0.08);
	cover *= smoothstep(0.0, 0.14, age) * smoothstep(1.0, 0.74, age);
	// weich auslaufen, wo die Flamme im Blech steckt
	float d = texture(depth_tex, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	cover *= smoothstep(0.0, 0.10, VERTEX.z - v.z / v.w) * smoothstep(0.15, 0.7, -VERTEX.z);
	ALBEDO = damage_flame(glow) * cover * mix(2.5, 0.62, night) * (0.40 + 0.70 * glow);
	ALPHA = cover;
	PREMUL_ALPHA_FACTOR = 1.0;
}
